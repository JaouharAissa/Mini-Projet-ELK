#!/usr/bin/env python3
"""Test Elasticsearch connection."""
from elasticsearch import Elasticsearch

try:
    es = Elasticsearch(["http://elasticsearch:9200"])
    info = es.info()
    print(f"✅ Connected: {info['version']['number']}")
    
    # Try a search
    result = es.search(index="logs-security-*", body={"size": 1, "query": {"match_all": {}}})
    print(f"✅ Search successful: {result['hits']['total']['value']} documents")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
