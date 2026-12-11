"""Configuration for Alert Worker."""
import os
from dotenv import load_dotenv

load_dotenv()

# Elasticsearch
ES_HOST = os.getenv('ELASTICSEARCH_URL', 'http://elasticsearch:9200')
ES_INDEX = 'logs-security-*'

# MongoDB
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://mongodb:27017/')
MONGO_DB = os.getenv('MONGO_DB', 'elk_monitoring')
MONGO_ALERTS_COLLECTION = 'alerts'

# Redis
REDIS_HOST = os.getenv('REDIS_HOST', 'redis')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_DB = int(os.getenv('REDIS_DB', 0))
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)

# SMTP Email Configuration
SMTP_ENABLED = os.getenv('SMTP_ENABLED', 'false').lower() == 'true'
SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SMTP_USER = os.getenv('SMTP_USER', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
SMTP_FROM = os.getenv('SMTP_FROM', SMTP_USER)
SMTP_TO = os.getenv('SMTP_TO', '').split(',')

# Webhook Configuration
WEBHOOK_ENABLED = os.getenv('WEBHOOK_ENABLED', 'false').lower() == 'true'
WEBHOOK_URL = os.getenv('WEBHOOK_URL', '')  # Discord or Slack webhook URL
WEBHOOK_TYPE = os.getenv('WEBHOOK_TYPE', 'discord')  # discord or slack

# Alert Rules Configuration
CHECK_INTERVAL = int(os.getenv('ALERT_CHECK_INTERVAL', 60))  # seconds
COOLDOWN_PERIOD = int(os.getenv('ALERT_COOLDOWN', 300))  # 5 minutes

# Alert Rules
RULES = {
    'blocked_ip': {
        'enabled': True,
        'name': 'IP Address Blocked',
        'description': 'Alert when an IP is blocked after 5 failed login attempts',
        'severity': 'high',
        'cooldown': 300  # 5 minutes
    },
    'too_many_errors': {
        'enabled': True,
        'name': 'Too Many Errors',
        'description': 'Alert when error count exceeds threshold',
        'threshold': 100,  # errors
        'window': 300,  # 5 minutes
        'severity': 'medium',
        'cooldown': 600  # 10 minutes
    },
    'unauthorized_country': {
        'enabled': True,
        'name': 'Connection from Unauthorized Country',
        'description': 'Alert when connection from non-whitelisted country',
        'allowed_countries': ['FR', 'TN', 'US', 'GB', 'DE'],  # ISO country codes
        'severity': 'high',
        'cooldown': 300  # 5 minutes
    }
}
