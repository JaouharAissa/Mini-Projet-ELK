#!/usr/bin/env python3
"""Kafka Producer - Extract metadata from Elasticsearch and send to Kafka."""
import json
import time
import signal
import sys
from datetime import datetime, timedelta
from kafka import KafkaProducer
from kafka.errors import KafkaError
from elasticsearch import Elasticsearch

import config

# Force unbuffered output
import os
os.environ['PYTHONUNBUFFERED'] = '1'

# Global flag for graceful shutdown
running = True


def signal_handler(sig, frame):
    """Handle shutdown signals."""
    global running
    print("\n⚠️  Shutting down Kafka producer...")
    running = False


def create_kafka_producer():
    """Create and return Kafka producer."""
    return KafkaProducer(
        bootstrap_servers=config.KAFKA_BOOTSTRAP_SERVERS,
        value_serializer=lambda v: json.dumps(v).encode('utf-8'),
        acks='all',
        retries=3,
        max_in_flight_requests_per_connection=1
    )


def create_es_client():
    """Create and return Elasticsearch client."""
    return Elasticsearch([config.ELASTICSEARCH_URL])


def extract_metadata(hit):
    """Extract relevant metadata from ES document."""
    source = hit['_source']
    
    metadata = {
        'log_id': hit['_id'],
        'index': hit['_index'],
        'timestamp': source.get('@timestamp'),
        'level': source.get('level'),
        'service': source.get('service'),
        'event_type': source.get('event_type'),
        'username': source.get('username'),
        'src_ip': source.get('src_ip'),
        'geo': source.get('geoip', {}).get('country_name') if source.get('geoip') else None,
        'uploaded_file': source.get('uploaded_file'),
        'has_error': source.get('level') in ['ERROR', 'CRITICAL'],
        'extracted_at': datetime.utcnow().isoformat()
    }
    
    # Add message length
    if source.get('message'):
        metadata['message_length'] = len(source.get('message'))
    
    return metadata


def get_recent_logs(es_client, minutes=1):
    """Get logs from last N minutes."""
    query = {
        "range": {
            "@timestamp": {
                "gte": f"now-{minutes}m"
            }
        }
    }
    
    try:
        result = es_client.search(
            index=config.ES_INDEX,
            query=query,
            size=config.BATCH_SIZE,
            sort=[{"@timestamp": "desc"}]
        )
        return result['hits']['hits']
    except Exception as e:
        print(f"❌ Error querying Elasticsearch: {e}")
        return []


def send_to_kafka(producer, metadata):
    """Send metadata to Kafka topic."""
    try:
        future = producer.send(config.KAFKA_TOPIC, value=metadata)
        # Wait for send to complete
        record_metadata = future.get(timeout=10)
        return True
    except KafkaError as e:
        print(f"❌ Failed to send to Kafka: {e}")
        return False


def main():
    """Main producer loop."""
    print("🚀 Starting Kafka Metadata Producer")
    print(f"📋 Kafka: {config.KAFKA_BOOTSTRAP_SERVERS}")
    print(f"📋 Topic: {config.KAFKA_TOPIC}")
    print(f"📋 Elasticsearch: {config.ELASTICSEARCH_URL}")
    print(f"📋 Check interval: {config.CHECK_INTERVAL}s")
    print("=" * 60)
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Initialize clients
    producer = create_kafka_producer()
    es_client = create_es_client()
    
    # Test connections
    try:
        info = es_client.info()
        print(f"✅ Connected to Elasticsearch {info['version']['number']}")
    except Exception as e:
        print(f"❌ Failed to connect to Elasticsearch: {e}")
        return
    
    try:
        # Test Kafka connection
        producer.bootstrap_connected()
        print(f"✅ Connected to Kafka at {config.KAFKA_BOOTSTRAP_SERVERS}")
    except Exception as e:
        print(f"❌ Failed to connect to Kafka: {e}")
        return
    
    print()
    
    check_count = 0
    total_sent = 0
    last_check_time = datetime.utcnow()
    
    try:
        while running:
            check_count += 1
            timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] Check #{check_count}")
            print("-" * 60)
            
            # Get recent logs
            hits = get_recent_logs(es_client, minutes=1)
            
            if not hits:
                print("ℹ️  No new logs found")
            else:
                sent_count = 0
                for hit in hits:
                    metadata = extract_metadata(hit)
                    if send_to_kafka(producer, metadata):
                        sent_count += 1
                
                total_sent += sent_count
                print(f"📤 Sent {sent_count} metadata records to Kafka")
                print(f"📊 Total sent: {total_sent}")
            
            print(f"💤 Sleeping for {config.CHECK_INTERVAL}s...")
            print()
            
            time.sleep(config.CHECK_INTERVAL)
    
    except KeyboardInterrupt:
        print("\n⚠️  Received interrupt signal")
    finally:
        print("🛑 Closing connections...")
        producer.flush()
        producer.close()
        es_client.close()
        print("✅ Kafka producer stopped")


if __name__ == "__main__":
    main()
