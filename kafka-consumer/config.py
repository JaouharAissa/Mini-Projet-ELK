"""Configuration for Kafka Consumer."""
import os
from dotenv import load_dotenv

load_dotenv()

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'kafka:9092')
KAFKA_TOPIC = os.getenv('KAFKA_METADATA_TOPIC', 'log-metadata')
KAFKA_GROUP_ID = os.getenv('KAFKA_CONSUMER_GROUP', 'metadata-consumer-group')

# MongoDB Configuration
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://mongodb:27017/')
MONGO_DB = os.getenv('MONGO_DB', 'elk_monitoring')
MONGO_METADATA_COLLECTION = 'log_metadata'

# Consumer Configuration
BATCH_SIZE = int(os.getenv('CONSUMER_BATCH_SIZE', 100))
COMMIT_INTERVAL = int(os.getenv('CONSUMER_COMMIT_INTERVAL', 5))  # seconds
