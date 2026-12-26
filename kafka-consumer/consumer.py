#!/usr/bin/env python3
"""Kafka Consumer - Read metadata from Kafka and store in MongoDB."""
import json
import signal
import sys
from datetime import datetime
from kafka import KafkaConsumer
from kafka.errors import KafkaError
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import BulkWriteError

import config

# Force unbuffered output
import os
os.environ['PYTHONUNBUFFERED'] = '1'

# Global flag for graceful shutdown
running = True


def signal_handler(sig, frame):
    """Handle shutdown signals."""
    global running
    print("\n⚠️  Shutting down Kafka consumer...")
    running = False


def create_kafka_consumer():
    """Create and return Kafka consumer."""
    return KafkaConsumer(
        config.KAFKA_TOPIC,
        bootstrap_servers=config.KAFKA_BOOTSTRAP_SERVERS,
        group_id=config.KAFKA_GROUP_ID,
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        auto_offset_reset='earliest',
        enable_auto_commit=False,
        max_poll_records=config.BATCH_SIZE
    )


def create_mongo_client():
    """Create and return MongoDB client."""
    client = MongoClient(config.MONGO_URI)
    db = client[config.MONGO_DB]
    collection = db[config.MONGO_METADATA_COLLECTION]
    
    # Create indexes for better query performance
    collection.create_index([('log_id', ASCENDING)], unique=True)
    collection.create_index([('timestamp', DESCENDING)])
    collection.create_index([('level', ASCENDING)])
    collection.create_index([('service', ASCENDING)])
    collection.create_index([('event_type', ASCENDING)])
    collection.create_index([('username', ASCENDING)])
    collection.create_index([('src_ip', ASCENDING)])
    collection.create_index([('has_error', ASCENDING)])
    collection.create_index([('extracted_at', DESCENDING)])
    
    return collection


def process_metadata(metadata):
    """Process and enrich metadata before storing."""
    # Add processing timestamp
    metadata['processed_at'] = datetime.utcnow().isoformat()
    
    # Convert timestamp to datetime if string
    if isinstance(metadata.get('timestamp'), str):
        try:
            metadata['timestamp'] = datetime.fromisoformat(metadata['timestamp'].replace('Z', '+00:00'))
        except:
            pass
    
    return metadata


def store_batch(collection, batch):
    """Store a batch of metadata in MongoDB."""
    if not batch:
        return 0
    
    processed_batch = [process_metadata(metadata) for metadata in batch]
    
    try:
        # Use upsert to avoid duplicates
        operations = [
            {
                'replaceOne': {
                    'filter': {'log_id': metadata['log_id']},
                    'replacement': metadata,
                    'upsert': True
                }
            }
            for metadata in processed_batch
        ]
        
        result = collection.bulk_write(operations, ordered=False)
        return result.upserted_count + result.modified_count
    except BulkWriteError as e:
        # Some writes succeeded, some failed (likely duplicates)
        return e.details.get('nInserted', 0) + e.details.get('nModified', 0)
    except Exception as e:
        print(f"❌ Error storing batch: {e}")
        return 0


def main():
    """Main consumer loop."""
    print("🚀 Starting Kafka Metadata Consumer")
    print(f"📋 Kafka: {config.KAFKA_BOOTSTRAP_SERVERS}")
    print(f"📋 Topic: {config.KAFKA_TOPIC}")
    print(f"📋 Consumer Group: {config.KAFKA_GROUP_ID}")
    print(f"📋 MongoDB: {config.MONGO_URI}")
    print(f"📋 Database: {config.MONGO_DB}")
    print(f"📋 Collection: {config.MONGO_METADATA_COLLECTION}")
    print("=" * 60)
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Initialize clients
    consumer = create_kafka_consumer()
    collection = create_mongo_client()
    
    print("✅ Connected to Kafka")
    print("✅ Connected to MongoDB")
    print(f"✅ Indexes created on {config.MONGO_METADATA_COLLECTION}")
    print()
    print("👂 Listening for messages...")
    print()
    
    batch = []
    total_stored = 0
    message_count = 0
    
    try:
        while running:
            # Poll for messages
            messages = consumer.poll(timeout_ms=1000)
            
            for topic_partition, records in messages.items():
                for record in records:
                    message_count += 1
                    batch.append(record.value)
                    
                    # Process batch when full
                    if len(batch) >= config.BATCH_SIZE:
                        stored = store_batch(collection, batch)
                        total_stored += stored
                        
                        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
                        print(f"[{timestamp}] 📥 Stored {stored} metadata records")
                        print(f"📊 Total stored: {total_stored}")
                        print(f"📨 Total messages: {message_count}")
                        print()
                        
                        batch = []
                        
                        # Commit offsets
                        consumer.commit()
            
            # Store remaining batch if any (periodic commit)
            if batch and len(batch) > 0:
                stored = store_batch(collection, batch)
                total_stored += stored
                
                timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] 📥 Stored {stored} metadata records (partial batch)")
                print(f"📊 Total stored: {total_stored}")
                print(f"📨 Total messages: {message_count}")
                print()
                
                batch = []
                consumer.commit()
    
    except KeyboardInterrupt:
        print("\n⚠️  Received interrupt signal")
    finally:
        # Store any remaining messages
        if batch:
            stored = store_batch(collection, batch)
            total_stored += stored
            print(f"📥 Stored final batch: {stored} records")
        
        print("🛑 Closing connections...")
        consumer.close()
        print(f"✅ Kafka consumer stopped. Total stored: {total_stored}")


if __name__ == "__main__":
    main()
