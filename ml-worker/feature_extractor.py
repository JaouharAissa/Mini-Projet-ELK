"""Feature extraction from Elasticsearch logs."""
from datetime import datetime, timedelta
from collections import defaultdict
import pandas as pd
import numpy as np


class FeatureExtractor:
    """Extract features from logs for anomaly detection."""
    
    def __init__(self, es_client, window_hours=1):
        self.es = es_client
        self.window_hours = window_hours
    
    def extract_features(self, index_pattern):
        """
        Extract features for each user/IP combination.
        
        Returns:
            pandas.DataFrame with features
        """
        # Get logs from last window
        query = {
            "query": {
                "range": {
                    "@timestamp": {
                        "gte": f"now-{self.window_hours}h"
                    }
                }
            },
            "size": 10000  # Max logs to analyze
        }
        
        try:
            result = self.es.search(index=index_pattern, body=query)
            hits = result['hits']['hits']
            
            if not hits:
                print(f"⚠️  No logs found in last {self.window_hours}h")
                return pd.DataFrame()
            
            print(f"📊 Analyzing {len(hits)} logs")
            
            # Group by user and IP
            user_stats = defaultdict(lambda: {
                'request_count': 0,
                'error_count': 0,
                'unique_ips': set(),
                'countries': set(),
                'services': set(),
                'event_types': set(),
                'timestamps': [],
                'failed_logins': 0,
                'night_activity': 0,
                'critical_errors': 0
            })
            
            ip_stats = defaultdict(lambda: {
                'request_count': 0,
                'error_count': 0,
                'unique_users': set(),
                'countries': set(),
                'services': set(),
                'timestamps': []
            })
            
            # Aggregate statistics
            for hit in hits:
                source = hit['_source']
                
                username = source.get('username', 'unknown')
                src_ip = source.get('src_ip', 'unknown')
                level = source.get('level', 'INFO')
                service = source.get('service', 'unknown')
                event_type = source.get('event_type', 'unknown')
                timestamp = source.get('@timestamp')
                country = source.get('geoip', {}).get('country_name') if source.get('geoip') else None
                
                # User statistics
                user_stats[username]['request_count'] += 1
                user_stats[username]['unique_ips'].add(src_ip)
                user_stats[username]['services'].add(service)
                user_stats[username]['event_types'].add(event_type)
                user_stats[username]['timestamps'].append(timestamp)
                
                if country:
                    user_stats[username]['countries'].add(country)
                
                if level in ['ERROR', 'CRITICAL']:
                    user_stats[username]['error_count'] += 1
                
                if level == 'CRITICAL':
                    user_stats[username]['critical_errors'] += 1
                
                if event_type == 'failed_login':
                    user_stats[username]['failed_logins'] += 1
                
                # Check if night activity (00:00 - 06:00)
                if timestamp:
                    try:
                        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        if 0 <= dt.hour < 6:
                            user_stats[username]['night_activity'] += 1
                    except:
                        pass
                
                # IP statistics
                ip_stats[src_ip]['request_count'] += 1
                ip_stats[src_ip]['unique_users'].add(username)
                ip_stats[src_ip]['services'].add(service)
                ip_stats[src_ip]['timestamps'].append(timestamp)
                
                if level in ['ERROR', 'CRITICAL']:
                    ip_stats[src_ip]['error_count'] += 1
                
                if country:
                    ip_stats[src_ip]['countries'].add(country)
            
            # Convert to features DataFrame
            features = []
            
            # User-based features
            for username, stats in user_stats.items():
                if username == 'unknown' or stats['request_count'] < 2:
                    continue
                
                # Calculate time-based features
                timestamps = stats['timestamps']
                if len(timestamps) >= 2:
                    # Sort timestamps
                    times = sorted([datetime.fromisoformat(t.replace('Z', '+00:00')) for t in timestamps if t])
                    if times:
                        time_diffs = [(times[i+1] - times[i]).total_seconds() for i in range(len(times)-1)]
                        avg_time_between = np.mean(time_diffs) if time_diffs else 0
                        std_time_between = np.std(time_diffs) if len(time_diffs) > 1 else 0
                    else:
                        avg_time_between = 0
                        std_time_between = 0
                else:
                    avg_time_between = 0
                    std_time_between = 0
                
                error_rate = stats['error_count'] / stats['request_count'] if stats['request_count'] > 0 else 0
                
                features.append({
                    'entity_type': 'user',
                    'entity_id': username,
                    'request_count': stats['request_count'],
                    'error_rate': error_rate,
                    'unique_ips_count': len(stats['unique_ips']),
                    'countries_count': len(stats['countries']),
                    'services_count': len(stats['services']),
                    'event_types_count': len(stats['event_types']),
                    'failed_logins': stats['failed_logins'],
                    'night_activity_rate': stats['night_activity'] / stats['request_count'] if stats['request_count'] > 0 else 0,
                    'critical_errors': stats['critical_errors'],
                    'avg_time_between_requests': avg_time_between,
                    'std_time_between_requests': std_time_between,
                    'timestamp': datetime.utcnow()
                })
            
            # IP-based features
            for ip, stats in ip_stats.items():
                if ip == 'unknown' or stats['request_count'] < 2:
                    continue
                
                error_rate = stats['error_count'] / stats['request_count'] if stats['request_count'] > 0 else 0
                request_rate = stats['request_count'] / (self.window_hours * 3600)  # requests per second
                
                features.append({
                    'entity_type': 'ip',
                    'entity_id': ip,
                    'request_count': stats['request_count'],
                    'error_rate': error_rate,
                    'unique_users_count': len(stats['unique_users']),
                    'countries_count': len(stats['countries']),
                    'services_count': len(stats['services']),
                    'event_types_count': 0,
                    'failed_logins': 0,
                    'night_activity_rate': 0,
                    'critical_errors': 0,
                    'request_rate': request_rate,
                    'avg_time_between_requests': 0,
                    'std_time_between_requests': 0,
                    'timestamp': datetime.utcnow()
                })
            
            df = pd.DataFrame(features)
            print(f"✅ Extracted {len(df)} feature vectors ({len(user_stats)} users, {len(ip_stats)} IPs)")
            
            return df
        
        except Exception as e:
            print(f"❌ Error extracting features: {e}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
    
    def get_feature_columns(self):
        """Get list of feature columns for ML model."""
        return [
            'request_count',
            'error_rate',
            'unique_ips_count',
            'countries_count',
            'services_count',
            'event_types_count',
            'failed_logins',
            'night_activity_rate',
            'critical_errors',
            'avg_time_between_requests',
            'std_time_between_requests'
        ]
