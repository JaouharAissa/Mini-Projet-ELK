"""Configuration for ML Worker."""
import os
from dotenv import load_dotenv

load_dotenv()

# Elasticsearch
ELASTICSEARCH_URL = os.getenv('ELASTICSEARCH_URL', 'http://elasticsearch:9200')
ES_INDEX = os.getenv('INDEX_PATTERN', 'logs-security-*')

# MongoDB
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://mongodb:27017/')
MONGO_DB = os.getenv('MONGO_DB', 'elk_monitoring')
ANOMALIES_COLLECTION = 'ml_anomalies'
MODELS_COLLECTION = 'ml_models'

# ML Configuration
CHECK_INTERVAL = int(os.getenv('ML_CHECK_INTERVAL', 300))  # 5 minutes
TRAINING_INTERVAL = int(os.getenv('ML_TRAINING_INTERVAL', 3600))  # 1 hour
ANOMALY_THRESHOLD = float(os.getenv('ML_ANOMALY_THRESHOLD', 0.7))  # Score > 0.7 = anomalie

# Feature extraction window
WINDOW_HOURS = int(os.getenv('ML_WINDOW_HOURS', 1))  # Analyser dernière heure

# Isolation Forest parameters
CONTAMINATION = float(os.getenv('ML_CONTAMINATION', 0.1))  # 10% attendus anormaux
N_ESTIMATORS = int(os.getenv('ML_N_ESTIMATORS', 100))
MAX_SAMPLES = int(os.getenv('ML_MAX_SAMPLES', 256))
