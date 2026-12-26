# ✅ Testing Checklist - ML Module & Final Integration

**Prerequisites**: Docker Desktop must be running

---

## 🔄 Step 1: Check Service Status

```bash
# Check all services
docker compose ps

# Expected: 12 services running/healthy
# - elasticsearch, logstash, kibana
# - mongodb, redis
# - webapp, alert-worker
# - kafka, zookeeper, kafka-producer, kafka-consumer
# - ml-worker
```

**Status**: 
- [ ] All 12 services are "Up"
- [ ] No services in "Exit" or "Restarting" state

---

## 🤖 Step 2: Verify ML Worker

```bash
# Check ML worker status
docker compose ps ml-worker

# Check logs (should see training messages)
docker logs ml-worker --tail 50

# Expected log patterns:
# - "Starting ML anomaly detection worker..."
# - "Training model on X samples..."
# - "Model trained successfully"
# - "Checking for anomalies..."
# - "Found X anomalies"
```

**Status**:
- [ ] ml-worker is running (not exited)
- [ ] No Python errors in logs
- [ ] Training completed at least once
- [ ] Detection cycle running every 5 minutes

**Troubleshooting**:
If build failed or still running:
```bash
docker compose logs ml-worker --tail 100
docker compose up -d ml-worker --build --force-recreate
```

---

## 📡 Step 3: Verify Kafka Services

```bash
# Check Kafka cluster
docker compose ps kafka zookeeper kafka-producer kafka-consumer

# Check Kafka logs
docker logs kafka --tail 30
docker logs kafka-producer --tail 30
docker logs kafka-consumer --tail 30

# Verify topic exists
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --list
# Expected: log-metadata

# Check consumer group
docker exec kafka kafka-consumer-groups --bootstrap-server localhost:9092 --list
# Expected: log-consumer-group
```

**Status**:
- [ ] kafka and zookeeper are running
- [ ] kafka-producer is running (streaming metadata)
- [ ] kafka-consumer is running (storing to MongoDB)
- [ ] Topic "log-metadata" exists
- [ ] No connection errors in logs

**Troubleshooting**:
If Kafka not ready:
```bash
# Wait for Kafka to be fully ready (~30s)
docker logs kafka | grep "started (kafka.server.KafkaServer)"

# Restart consumers/producers after Kafka is ready
docker compose restart kafka-producer kafka-consumer
```

---

## 🌐 Step 4: Rebuild Webapp

```bash
# Rebuild webapp to include new ML route
docker compose up -d webapp --build

# Wait for rebuild (~30s)
docker compose ps webapp

# Check logs
docker logs webapp --tail 20

# Expected: "Booting worker with pid: X"
```

**Status**:
- [ ] Webapp rebuilt successfully
- [ ] Webapp is running (healthy)
- [ ] No Flask errors in logs

---

## 🗄️ Step 5: Verify MongoDB Collections

```bash
# Check all collections
docker exec mongodb mongosh elk_monitoring --eval '
  db.getCollectionNames()
'
# Expected: files, searches, log_metadata, ml_anomalies, ml_models, alerts

# Check metadata count
docker exec mongodb mongosh elk_monitoring --eval '
  db.log_metadata.countDocuments({})
'
# Expected: 20+ (test records + any new from Kafka)

# Check ML anomalies (may be 0 if model hasn't detected any yet)
docker exec mongodb mongosh elk_monitoring --eval '
  db.ml_anomalies.countDocuments({})
'

# Check ML model metadata
docker exec mongodb mongosh elk_monitoring --eval '
  db.ml_models.find().pretty()
'
# Expected: At least 1 document with trained_at, n_samples, etc.
```

**Status**:
- [ ] All 6 collections exist
- [ ] log_metadata has records
- [ ] ml_models has at least 1 entry (after training)
- [ ] ml_anomalies may have records (depends on data)

---

## 🔐 Step 6: Login to Web Interface

```bash
# Test health first
curl http://localhost:8000/health | python3 -m json.tool

# Login via browser
# URL: http://localhost:8000/login
# Credentials: (use your test admin/analyst account)
```

**Status**:
- [ ] Health endpoint returns 200
- [ ] Login page loads
- [ ] Can login successfully
- [ ] Navbar shows all 7 links (Dashboard, Upload, Recherche, Kibana, Métadonnées, ML Anomalies, Alerts)

---

## 📊 Step 7: Test ML Anomalies API

After logging in, get your session token from browser DevTools (Application → Cookies → session_id)

```bash
# Replace <YOUR_SESSION_ID> with actual value
SESSION_ID="<YOUR_SESSION_ID>"

# Test ML stats endpoint
curl -H "Cookie: session_id=$SESSION_ID" \
  http://localhost:8000/api/v1/ml/anomalies/stats | python3 -m json.tool

# Expected response:
{
  "total_anomalies": N,
  "by_severity": {"high": X, "medium": Y, "low": Z},
  "by_entity_type": {"user": A, "ip": B},
  "last_check": "2024-12-03T...",
  "model_info": {
    "last_trained": "2024-12-03T...",
    "n_samples": 1234,
    "contamination": 0.1
  }
}

# Test ML list endpoint
curl -H "Cookie: session_id=$SESSION_ID" \
  "http://localhost:8000/api/v1/ml/anomalies?page=1&size=10" | python3 -m json.tool

# Expected: Array of anomalies with entity, score, severity, features
```

**Status**:
- [ ] Stats endpoint returns 200
- [ ] Response includes model_info
- [ ] last_check is recent (< 5 minutes ago)
- [ ] List endpoint returns array of anomalies

**Note**: If `total_anomalies: 0`, wait 5-10 minutes for ML worker to:
1. Train model (runs every hour, or on first start)
2. Detect anomalies (runs every 5 minutes)

---

## 🎨 Step 8: Test ML Anomalies Web UI

```
URL: http://localhost:8000/ml-anomalies
```

**Visual Checks**:
- [ ] Page loads without errors
- [ ] Dashboard header shows "Détection d'Anomalies par ML"
- [ ] 4 KPI cards displayed (Total, High, Medium, Low severity)
- [ ] Chart.js donut chart shows severity distribution
- [ ] Table shows anomalies with columns: ID, Entity, Type, Score, Severity, Detected At
- [ ] Filters work: Severity dropdown, Entity Type dropdown
- [ ] Pagination controls present
- [ ] "Dernière vérification" timestamp is recent
- [ ] "Modèle entraîné le" timestamp is present
- [ ] Click on "Voir Détails" opens modal with all features

**Interactions**:
- [ ] Filter by severity (high) - table updates
- [ ] Filter by entity_type (user/ip) - table updates
- [ ] Click pagination - loads next page
- [ ] Click "Voir Détails" - modal shows all 11 features
- [ ] Close modal - returns to table

**Status**:
- [ ] UI renders correctly
- [ ] All interactive elements work
- [ ] Data loads from API
- [ ] No console errors (F12 → Console)

---

## 📂 Step 9: Test Metadata API & UI

```bash
# Test metadata stats
curl -H "Cookie: session_id=$SESSION_ID" \
  http://localhost:8000/api/v1/metadata/stats | python3 -m json.tool

# Expected:
{
  "total_metadata": 20+,
  "by_source": {...},
  "latest_timestamp": "..."
}

# Test metadata list
curl -H "Cookie: session_id=$SESSION_ID" \
  "http://localhost:8000/api/v1/metadata?page=1&size=10" | python3 -m json.tool
```

**Web UI**:
```
URL: http://localhost:8000/metadata-ui
```

**Visual Checks**:
- [ ] Page loads
- [ ] KPI cards show statistics
- [ ] Table shows metadata records
- [ ] Filters work (source, service, date)
- [ ] Pagination works

**Status**:
- [ ] API returns data
- [ ] UI displays correctly
- [ ] Previously identified 20 test records still present

---

## 🔍 Step 10: Test Fuzzy Search

```
URL: http://localhost:8000/search-ui
```

**Test Cases**:
1. Search: "login" → Should find login-related logs
2. Search: "lgoin" (typo) → Should STILL find login-related logs (fuzzy)
3. Search: "eror" → Should find "error" logs
4. Search: "authentification" → Should find "authentication" logs

**Status**:
- [ ] Exact search works
- [ ] Fuzzy search with 1-2 character typos works
- [ ] Results are relevant despite typos

---

## 🚨 Step 11: Verify Alert System

```bash
# Check alert worker
docker compose ps alert-worker
docker logs alert-worker --tail 30

# Check alerts in MongoDB
docker exec mongodb mongosh elk_monitoring --eval '
  db.alerts.countDocuments({})
'

# Test alerts API
curl -H "Cookie: session_id=$SESSION_ID" \
  http://localhost:8000/api/v1/alerts/stats | python3 -m json.tool
```

**Web UI**:
```
URL: http://localhost:8000/alerts
```

**Status**:
- [ ] Alert worker running
- [ ] Alerts exist in MongoDB
- [ ] Alerts page loads
- [ ] Can acknowledge/resolve alerts

---

## 📈 Step 12: Final Integration Test

### Scenario: Upload logs → ML detects anomaly

1. **Upload a log file with unusual patterns**
   ```
   URL: http://localhost:8000/upload-ui
   ```
   - Upload a CSV with many failed logins for one user
   - Or upload logs with unusual night activity

2. **Wait for processing**
   - Logs ingested to Elasticsearch (~10s)
   - Metadata streamed to Kafka → MongoDB
   - ML worker next check (up to 5 min)
   - ML worker detects anomaly

3. **Verify in ML UI**
   - Refresh http://localhost:8000/ml-anomalies
   - Should see new anomaly with high score
   - Check features show the unusual pattern

**Status**:
- [ ] Upload succeeds
- [ ] Logs appear in Elasticsearch
- [ ] Metadata appears in MongoDB
- [ ] ML detects anomaly (may take 5-10 min)
- [ ] Anomaly visible in UI

---

## 🎯 Success Criteria Summary

| Component | Status | Notes |
|-----------|--------|-------|
| Docker Services | ☐ | 12/12 running |
| ML Worker | ☐ | Building/Running, training complete |
| Kafka Pipeline | ☐ | Producer and consumer active |
| MongoDB Collections | ☐ | 6 collections with data |
| Webapp | ☐ | Rebuilt, all routes accessible |
| ML API | ☐ | Stats and list endpoints working |
| ML UI | ☐ | Dashboard loads, interactions work |
| Metadata API/UI | ☐ | 20+ records, UI functional |
| Fuzzy Search | ☐ | Typo tolerance working |
| Alerts | ☐ | Worker active, UI accessible |
| Integration | ☐ | End-to-end flow works |

---

## 🐛 Common Issues & Solutions

### Issue 1: ML Worker Exited
```bash
# Check logs for error
docker logs ml-worker --tail 100

# Common causes:
# - Elasticsearch not ready → restart: docker compose restart ml-worker
# - MongoDB connection error → check network
# - Python dependency error → rebuild: docker compose up -d ml-worker --build
```

### Issue 2: Kafka Services Not Starting
```bash
# Kafka needs time to initialize
docker logs kafka | grep "started"

# If stuck, restart in order:
docker compose restart zookeeper
sleep 10
docker compose restart kafka
sleep 20
docker compose restart kafka-producer kafka-consumer
```

### Issue 3: ML Anomalies Stats Returns 0
```
This is NORMAL for first 5-10 minutes:
1. ML worker trains on startup (needs data)
2. First detection cycle runs after training
3. Anomalies only stored if detected

Check:
- Model training completed: db.ml_models.find()
- Worker is checking: docker logs ml-worker --tail 20
- Wait for next 5-min cycle
```

### Issue 4: Webapp 503 After Rebuild
```bash
# Wait for all backend services to be healthy
docker compose ps

# Check health endpoint
curl http://localhost:8000/health

# If still 503, restart:
docker compose restart webapp
```

### Issue 5: ML UI Shows Old Data
```bash
# Hard refresh in browser: Ctrl+Shift+R (Windows/Linux) or Cmd+Shift+R (Mac)
# Or clear browser cache
```

---

## 📸 Screenshots to Capture

For documentation/demo:

1. [ ] ML Anomalies Dashboard (full page with KPIs and chart)
2. [ ] ML Anomaly Detail Modal (showing all 11 features)
3. [ ] Metadata Dashboard (KPIs and table)
4. [ ] Fuzzy Search Results (showing typo tolerance)
5. [ ] Navbar (showing all 7 links)
6. [ ] `docker compose ps` (all 12 services running)
7. [ ] MongoDB collections (showing 6 collections)

---

## ✅ Final Checklist

Before marking project as 100% complete:

- [ ] All 12 Docker services running
- [ ] ML worker trained and detecting
- [ ] Kafka pipeline streaming metadata
- [ ] All web pages accessible and functional
- [ ] All APIs returning valid responses
- [ ] Documentation updated (README, PROGRESS)
- [ ] Screenshots captured
- [ ] Git commit with descriptive message
- [ ] Git tag created (e.g., v1.0 or sprint-4-ml-complete)
- [ ] Final push to GitHub

---

**Estimated Testing Time**: 20-30 minutes (excluding ML training wait time)

**Good luck! 🚀**
