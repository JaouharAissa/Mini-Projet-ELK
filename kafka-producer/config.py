"""Configuration for Kafka Producer."""
import os
from dotenv import load_dotenv

load_dotenv()

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'kafka:9092')
KAFKA_TOPIC = os.getenv('KAFKA_METADATA_TOPIC', 'log-metadata')

# Elasticsearch Configuration
ELASTICSEARCH_URL = os.getenv('ELASTICSEARCH_URL', 'http://elasticsearch:9200')
ES_INDEX = os.getenv('INDEX_PATTERN', 'logs-security-*')

# Producer Configuration
CHECK_INTERVAL = int(os.getenv('METADATA_CHECK_INTERVAL', 10))  # seconds
BATCH_SIZE = int(os.getenv('METADATA_BATCH_SIZE', 100))
