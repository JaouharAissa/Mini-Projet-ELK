#!/usr/bin/env python3
"""ML Worker - Anomaly detection in logs."""
import time
import signal
import sys
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch
from pymongo import MongoClient
import os

import config
from feature_extractor import FeatureExtractor
from anomaly_detector import AnomalyDetector

# Force unbuffered output
os.environ['PYTHONUNBUFFERED'] = '1'

# Global flag for graceful shutdown
running = True


def signal_handler(sig, frame):
    """Handle shutdown signals."""
    global running
    print("\n⚠️  Shutting down ML worker...")
    running = False


def save_anomalies_to_db(anomalies_df, mongo_collection):
    """Save detected anomalies to MongoDB."""
    if anomalies_df.empty:
        return 0
    
    # Convert DataFrame to list of dicts
    anomalies = anomalies_df.to_dict('records')
    
    # Clean up data types for MongoDB
    for anomaly in anomalies:
        # Convert sets to lists
        for key, value in anomaly.items():
            if isinstance(value, set):
                anomaly[key] = list(value)
        
        # Add severity based on score
        score = anomaly['anomaly_score']
        if score >= 0.9:
            anomaly['severity'] = 'critical'
        elif score >= 0.8:
            anomaly['severity'] = 'high'
        elif score >= 0.7:
            anomaly['severity'] = 'medium'
        else:
            anomaly['severity'] = 'low'
    
    # Insert into MongoDB
    try:
        result = mongo_collection.insert_many(anomalies)
        return len(result.inserted_ids)
    except Exception as e:
        print(f"❌ Error saving anomalies: {e}")
        return 0


def save_model_metadata(detector, mongo_collection):
    """Save model training metadata to MongoDB."""
    if detector.model is None:
        return
    
    metadata = {
        'trained_at': detector.trained_at,
        'n_samples': detector.n_samples_trained,
        'contamination': config.CONTAMINATION,
        'n_estimators': config.N_ESTIMATORS,
        'threshold': config.ANOMALY_THRESHOLD,
        'feature_columns': detector.feature_columns
    }
    
    try:
        # Upsert (replace existing or insert new)
        mongo_collection.replace_one(
            {'type': 'isolation_forest'},
            {'type': 'isolation_forest', **metadata},
            upsert=True
        )
    except Exception as e:
        print(f"❌ Error saving model metadata: {e}")


def main():
    """Main ML worker loop."""
    print("🤖 Starting ML Anomaly Detection Worker")
    print(f"📋 Check interval: {config.CHECK_INTERVAL}s")
    print(f"📋 Training interval: {config.TRAINING_INTERVAL}s")
    print(f"📋 Anomaly threshold: {config.ANOMALY_THRESHOLD}")
    print(f"📋 Window: {config.WINDOW_HOURS}h")
    print("=" * 60)
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Initialize clients
    es_client = Elasticsearch([config.ELASTICSEARCH_URL])
    mongo_client = MongoClient(config.MONGO_URI)
    db = mongo_client[config.MONGO_DB]
    anomalies_collection = db[config.ANOMALIES_COLLECTION]
    models_collection = db[config.MODELS_COLLECTION]
    
    # Create indexes
    anomalies_collection.create_index([('detected_at', -1)])
    anomalies_collection.create_index([('anomaly_score', -1)])
    anomalies_collection.create_index([('entity_id', 1)])
    anomalies_collection.create_index([('entity_type', 1)])
    
    # Test connections
    try:
        info = es_client.info()
        print(f"✅ Connected to Elasticsearch {info['version']['number']}")
    except Exception as e:
        print(f"❌ Failed to connect to Elasticsearch: {e}")
        return
    
    try:
        mongo_client.admin.command('ping')
        print(f"✅ Connected to MongoDB")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        return
    
    print()
    
    # Initialize ML components
    feature_extractor = FeatureExtractor(es_client, window_hours=config.WINDOW_HOURS)
    detector = AnomalyDetector()
    
    # Try to load existing model
    model_path = '/tmp/anomaly_model.pkl'
    detector.load_model(model_path)
    
    check_count = 0
    last_training = datetime.utcnow() - timedelta(seconds=config.TRAINING_INTERVAL + 1)
    total_anomalies_detected = 0
    
    try:
        while running:
            check_count += 1
            timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[{timestamp}] Check #{check_count}")
            print("-" * 60)
            
            # Extract features
            features_df = feature_extractor.extract_features(config.ES_INDEX)
            
            if not features_df.empty:
                # Check if we need to retrain
                time_since_training = (datetime.utcnow() - last_training).total_seconds()
                
                if detector.model is None or time_since_training >= config.TRAINING_INTERVAL:
                    print(f"\n🎓 Training model (last trained: {int(time_since_training/60)} min ago)...")
                    
                    if detector.train(features_df):
                        last_training = datetime.utcnow()
                        
                        # Save model
                        detector.save_model(model_path)
                        
                        # Save metadata to MongoDB
                        save_model_metadata(detector, models_collection)
                        
                        # Show feature importance
                        importance = detector.get_feature_importance(features_df)
                        print("\n📊 Top 5 Important Features:")
                        for feat, imp in list(importance.items())[:5]:
                            print(f"   {feat}: {imp:.3f}")
                
                # Detect anomalies
                if detector.model is not None:
                    print(f"\n🔍 Detecting anomalies...")
                    anomalies = detector.predict(features_df)
                    
                    if not anomalies.empty:
                        # Save to MongoDB
                        saved = save_anomalies_to_db(anomalies, anomalies_collection)
                        total_anomalies_detected += saved
                        print(f"💾 Saved {saved} anomalies to database")
                        
                        # Show summary
                        print(f"\n📈 Summary:")
                        print(f"   Total analyzed: {len(features_df)}")
                        print(f"   Anomalies: {len(anomalies)}")
                        print(f"   Anomaly rate: {len(anomalies)/len(features_df)*100:.1f}%")
                        
                        # By severity
                        for severity in ['critical', 'high', 'medium', 'low']:
                            count = len(anomalies[anomalies['anomaly_score'] >= 
                                                  {'critical': 0.9, 'high': 0.8, 'medium': 0.7, 'low': 0}[severity]])
                            if count > 0:
                                print(f"   {severity.capitalize()}: {count}")
            else:
                print("⚠️  No features extracted, skipping detection")
            
            print(f"\n📊 Total anomalies detected: {total_anomalies_detected}")
            print(f"💤 Sleeping for {config.CHECK_INTERVAL}s...")
            
            time.sleep(config.CHECK_INTERVAL)
    
    except KeyboardInterrupt:
        print("\n⚠️  Received interrupt signal")
    finally:
        print("🛑 Closing connections...")
        es_client.close()
        mongo_client.close()
        print("✅ ML worker stopped")


if __name__ == "__main__":
    main()
