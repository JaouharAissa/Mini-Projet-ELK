"""Alert rules implementation."""
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch
from pymongo import MongoClient
import redis
import config


class AlertRule:
    """Base class for alert rules."""
    
    def __init__(self, es_client, mongo_client, redis_client):
        self.es = es_client
        self.mongo = mongo_client
        self.redis = redis_client
        self.alerts_collection = mongo_client[config.MONGO_DB][config.MONGO_ALERTS_COLLECTION]
    
    def check_cooldown(self, rule_id):
        """Check if rule is in cooldown period."""
        key = f"alert:cooldown:{rule_id}"
        return self.redis.exists(key)
    
    def set_cooldown(self, rule_id, seconds):
        """Set cooldown period for a rule."""
        key = f"alert:cooldown:{rule_id}"
        self.redis.setex(key, seconds, '1')
    
    def save_alert(self, alert_data):
        """Save alert to MongoDB."""
        alert_data['created_at'] = datetime.utcnow()
        alert_data['status'] = 'active'
        alert_data['acknowledged'] = False
        result = self.alerts_collection.insert_one(alert_data)
        return str(result.inserted_id)
    
    def check(self):
        """Check if alert should be triggered. Must be implemented by subclasses."""
        raise NotImplementedError


class BlockedIPRule(AlertRule):
    """Alert when an IP is blocked after failed login attempts."""
    
    def __init__(self, es_client, mongo_client, redis_client):
        super().__init__(es_client, mongo_client, redis_client)
        self.rule_config = config.RULES['blocked_ip']
    
    def check(self):
        """Check for newly blocked IPs."""
        if not self.rule_config['enabled']:
            return None
        
        rule_id = 'blocked_ip'
        
        # Check cooldown
        if self.check_cooldown(rule_id):
            return None
        
        # Get all blocked IPs from Redis
        blocked_ips = []
        for key in self.redis.scan_iter(match="blocklist:*"):
            # Key is already decoded because decode_responses=True
            ip = key.replace('blocklist:', '')
            ttl = self.redis.ttl(key)
            if ttl > 0:
                blocked_ips.append({
                    'ip': ip,
                    'ttl': ttl
                })
        
        if not blocked_ips:
            return None
        
        # Check if we already alerted for these IPs recently
        recent_alerts = self.alerts_collection.find({
            'rule_id': rule_id,
            'created_at': {'$gte': datetime.utcnow() - timedelta(minutes=10)}
        })
        
        alerted_ips = set()
        for alert in recent_alerts:
            if 'ip_address' in alert:
                alerted_ips.add(alert['ip_address'])
        
        # Find new blocked IPs
        new_blocked = [ip_data for ip_data in blocked_ips if ip_data['ip'] not in alerted_ips]
        
        if not new_blocked:
            return None
        
        # Create alert for first new blocked IP
        ip_data = new_blocked[0]
        alert = {
            'rule_id': rule_id,
            'rule_name': self.rule_config['name'],
            'severity': self.rule_config['severity'],
            'message': f"IP address {ip_data['ip']} has been blocked after 5 failed login attempts",
            'details': f"IP: {ip_data['ip']}\nBlocked for: {ip_data['ttl']} seconds\nTotal blocked IPs: {len(blocked_ips)}",
            'ip_address': ip_data['ip'],
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Save alert
        alert['_id'] = self.save_alert(alert.copy())
        
        # Set cooldown
        self.set_cooldown(rule_id, self.rule_config['cooldown'])
        
        return alert


class TooManyErrorsRule(AlertRule):
    """Alert when error count exceeds threshold in a time window."""
    
    def __init__(self, es_client, mongo_client, redis_client):
        super().__init__(es_client, mongo_client, redis_client)
        self.rule_config = config.RULES['too_many_errors']
    
    def check(self):
        """Check for too many errors in time window."""
        if not self.rule_config['enabled']:
            return None
        
        rule_id = 'too_many_errors'
        
        # Check cooldown
        if self.check_cooldown(rule_id):
            return None
        
        # Query Elasticsearch for error count in time window
        window_minutes = self.rule_config['window'] // 60
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"term": {"level.keyword": "ERROR"}},
                        {"range": {
                            "@timestamp": {
                                "gte": f"now-{window_minutes}m"
                            }
                        }}
                    ]
                }
            }
        }
        
        try:
            result = self.es.count(index=config.ES_INDEX, body=query)
            error_count = result['count']
            
            threshold = self.rule_config['threshold']
            
            if error_count > threshold:
                alert = {
                    'rule_id': rule_id,
                    'rule_name': self.rule_config['name'],
                    'severity': self.rule_config['severity'],
                    'message': f"Error count ({error_count}) exceeded threshold ({threshold}) in last {window_minutes} minutes",
                    'details': f"Errors: {error_count}\nThreshold: {threshold}\nWindow: {window_minutes} minutes",
                    'error_count': error_count,
                    'threshold': threshold,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                # Save alert
                alert['_id'] = self.save_alert(alert.copy())
                
                # Set cooldown
                self.set_cooldown(rule_id, self.rule_config['cooldown'])
                
                return alert
        
        except Exception as e:
            print(f"❌ Error checking too_many_errors rule: {e}")
        
        return None


class UnauthorizedCountryRule(AlertRule):
    """Alert when connection from unauthorized country."""
    
    def __init__(self, es_client, mongo_client, redis_client):
        super().__init__(es_client, mongo_client, redis_client)
        self.rule_config = config.RULES['unauthorized_country']
    
    def check(self):
        """Check for connections from unauthorized countries."""
        if not self.rule_config['enabled']:
            return None
        
        rule_id = 'unauthorized_country'
        
        # Check cooldown
        if self.check_cooldown(rule_id):
            return None
        
        # Query Elasticsearch for logs with geoip data from unauthorized countries
        allowed_countries = self.rule_config['allowed_countries']
        
        query = {
            "size": 1,
            "sort": [{"@timestamp": "desc"}],
            "query": {
                "bool": {
                    "must": [
                        {"exists": {"field": "geoip.country_code2"}},
                        {"range": {"@timestamp": {"gte": "now-5m"}}}
                    ],
                    "must_not": [
                        {"terms": {"geoip.country_code2.keyword": allowed_countries}}
                    ]
                }
            }
        }
        
        try:
            result = self.es.search(index=config.ES_INDEX, body=query)
            
            if result['hits']['total']['value'] > 0:
                hit = result['hits']['hits'][0]['_source']
                country = hit.get('geoip', {}).get('country_name', 'Unknown')
                country_code = hit.get('geoip', {}).get('country_code2', 'XX')
                src_ip = hit.get('src_ip', 'unknown')
                
                # Check if we already alerted for this country recently
                recent_alert = self.alerts_collection.find_one({
                    'rule_id': rule_id,
                    'country_code': country_code,
                    'created_at': {'$gte': datetime.utcnow() - timedelta(hours=1)}
                })
                
                if recent_alert:
                    return None
                
                alert = {
                    'rule_id': rule_id,
                    'rule_name': self.rule_config['name'],
                    'severity': self.rule_config['severity'],
                    'message': f"Connection detected from unauthorized country: {country} ({country_code})",
                    'details': f"Country: {country} ({country_code})\nSource IP: {src_ip}\nAllowed countries: {', '.join(allowed_countries)}",
                    'country': country,
                    'country_code': country_code,
                    'src_ip': src_ip,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                # Save alert
                alert['_id'] = self.save_alert(alert.copy())
                
                # Set cooldown
                self.set_cooldown(rule_id, self.rule_config['cooldown'])
                
                return alert
        
        except Exception as e:
            print(f"❌ Error checking unauthorized_country rule: {e}")
        
        return None


class RuleEngine:
    """Manage and execute all alert rules."""
    
    def __init__(self):
        # Initialize clients - Elasticsearch 7.x client (no auth required)
        self.es = Elasticsearch([config.ES_HOST])
        self.mongo = MongoClient(config.MONGO_URI)
        self.redis = redis.Redis(
            host=config.REDIS_HOST,
            port=config.REDIS_PORT,
            db=config.REDIS_DB,
            password=config.REDIS_PASSWORD,
            decode_responses=True
        )
        
        # Test ES connection
        try:
            info = self.es.info()
            print(f"✅ Connected to Elasticsearch {info['version']['number']}", flush=True)
        except Exception as e:
            print(f"⚠️  Elasticsearch connection warning: {e}", flush=True)
        
        # Initialize rules
        self.rules = [
            BlockedIPRule(self.es, self.mongo, self.redis),
            TooManyErrorsRule(self.es, self.mongo, self.redis),
            UnauthorizedCountryRule(self.es, self.mongo, self.redis)
        ]
    
    def check_all_rules(self):
        """Check all rules and return triggered alerts."""
        alerts = []
        
        for rule in self.rules:
            try:
                alert = rule.check()
                if alert:
                    alerts.append(alert)
                    print(f"🚨 Alert triggered: {alert['rule_name']}")
            except Exception as e:
                print(f"❌ Error checking rule {rule.__class__.__name__}: {e}")
                import traceback
                traceback.print_exc()
        
        return alerts
    
    def close(self):
        """Close all connections."""
        self.es.close()
        self.mongo.close()
        self.redis.close()
