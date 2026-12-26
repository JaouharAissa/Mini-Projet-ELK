# Mini-Projet ELK : Monitoring et Analyse de Logs

**Étudiant** : Jaouhar Aissa  
**Encadrant** : M. Mohamed Najeh Issaoui, IT Business School  
**Scénario** : C - Sécurité et Authentification  
**Stack** : Elasticsearch 8.13.4, Logstash 8.13.4, Kibana 8.13.4, Flask 3.0, MongoDB 7, Redis 7, Docker Compose

---

## 📋 Description

Plateforme complète de monitoring et d'analyse de logs de sécurité permettant :
- Centralisation et indexation de logs (CSV, JSON, TXT)
- Recherche avancée avec filtres et pagination
- Visualisations Kibana (timeline, géolocalisation, top 10 IPs)
- Gestion des métadonnées dans MongoDB
- Cache Redis pour optimisation des performances
- API REST documentée avec Swagger/OpenAPI

---

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   Flask     │────▶│  Logstash    │────▶│Elasticsearch │
│   (8000)    │     │   (9600)     │     │   (9200)     │
└─────────────┘     └──────────────┘     └──────────────┘
      │                                           │
      ├───────────────┐                          │
      ▼               ▼                          ▼
┌──────────┐    ┌──────────┐             ┌──────────┐
│ MongoDB  │    │  Redis   │             │  Kibana  │
│ (27017)  │    │  (6379)  │             │  (5601)  │
└──────────┘    └──────────┘             └──────────┘
      ▲                                           │
      │                                           │
      │         ┌──────────────┐                 │
      └─────────│ Kafka Stream │◀────────────────┘
                │  (metadata)  │
                └──────────────┘
                       │
                ┌──────┴──────┐
                ▼             ▼
         ┌──────────┐  ┌──────────┐
         │ML Worker │  │Alert     │
         │(anomaly) │  │Worker    │
         └──────────┘  └──────────┘
```

**Services Docker** :
- **elasticsearch** : Indexation et recherche de logs
- **logstash** : Ingestion et transformation (3 pipelines : CSV, JSON, TXT)
- **kibana** : Visualisation et exploration
- **mongodb** : Métadonnées, anomalies ML, et historique
- **redis** : Cache des requêtes (TTL 60s) et sessions
- **kafka** : Streaming de métadonnées en temps réel
- **ml-worker** : Détection d'anomalies par Machine Learning (Isolation Forest)
- **alert-worker** : Génération d'alertes de sécurité
- **webapp** : API REST Flask + Interface web

---

## 🚀 Démarrage Rapide

### Prérequis

- **Docker** 24.x et **Docker Compose** 2.x
- **8 Go RAM** minimum recommandés
- **Ports disponibles** : 5601, 8000, 9200, 9600, 27017, 6379

### Installation

1. **Cloner le dépôt**
   ```bash
   git clone https://github.com/JaouharAissa/Mini-Projet-ELK.git
   cd Mini-Projet-ELK
   ```

2. **Créer le fichier `.env`**
   ```bash
   cp .env.example .env
   # Éditer .env si nécessaire (valeurs par défaut fonctionnent)
   ```

3. **Démarrer tous les services**
   ```bash
   docker compose up -d
   ```

   **Temps de démarrage** : ~2-3 minutes (première fois : téléchargement des images ~5 min)

4. **Vérifier l'état des services**
   ```bash
   docker compose ps
   ```

   Tous les services doivent être `Up` et `healthy`.

5. **Accéder aux interfaces**
   - **Application Web** : http://localhost:8000
   - **Swagger UI (API Documentation)** : http://localhost:8000/api/docs
   - **Kibana** : http://localhost:5601
   - **Elasticsearch** : http://localhost:9200
   - **Logstash API** : http://localhost:9600

---

## 🧪 Vérification

```bash
# Health check de tous les services
curl http://localhost:8000/health | python3 -m json.tool

# Nombre de logs dans Elasticsearch
curl http://localhost:9200/logs-security-*/_count

# Statistiques globales
curl http://localhost:8000/api/v1/stats | python3 -m json.tool
```

**Réponse attendue** :
- `/health` → `{"status": "healthy", "checks": {...}}`
- Elasticsearch → `{"count": N, ...}`
- `/api/v1/stats` → `{"total_logs": N, "error_logs": M, ...}`

---

## 📁 Structure du Projet

```
Mini-Projet-ELK/
├── docker-compose.yml           # Orchestration des services
├── .env.example                 # Variables d'environnement (template)
├── README.md                    # Ce fichier
│
├── elk/                         # Configuration ELK Stack
│   ├── elasticsearch/
│   │   └── elasticsearch.yml    # Config Elasticsearch
│   ├── logstash/
│   │   ├── logstash.yml         # Config Logstash
│   │   └── pipeline/
│   │       ├── csv.conf         # Pipeline CSV
│   │       ├── json.conf        # Pipeline JSON
│   │       └── txt.conf         # Pipeline TXT
│   └── kibana/
│       ├── kibana.yml           # Config Kibana
│       └── dashboards/          # Dashboards exportés
│           ├── README.md        # Documentation des dashboards
│           └── security-logs-dashboard.ndjson  # Dashboard Security Logs Overview
│
├── kafka-producer/              # Kafka Producer (ES → Kafka)
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── producer.py              # Service de streaming
│   └── config.py                # Configuration
│
├── kafka-consumer/              # Kafka Consumer (Kafka → MongoDB)
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── consumer.py              # Service d'ingestion
│   └── config.py                # Configuration
│
├── ml-worker/                   # ML Anomaly Detection
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── worker.py                # Service principal
│   ├── feature_extractor.py    # Extraction des 11 features
│   ├── anomaly_detector.py     # Isolation Forest
│   └── config.py                # Configuration ML
│
├── alert-worker/                # Security Alerting
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── worker.py                # Service d'alertes
│   ├── rules.py                 # Règles de détection
│   └── config.py                # Configuration
│
├── webapp/                      # Application Flask
│   ├── Dockerfile               # Image Docker de l'app
│   ├── requirements.txt         # Dépendances Python
│   ├── static/                  # Fichiers statiques (CSS, JS)
│   │   └── openapi.yaml         # Spécification OpenAPI
│   └── app/
│       ├── __init__.py          # Factory Flask
│       ├── config.py            # Configuration
│       ├── routes/              # Endpoints API
│       │   ├── api.py           # /api/v1/* endpoints (logs, stats)
│       │   ├── auth.py          # /api/v1/auth/* (login, logout, me)
│       │   ├── alerts.py        # /api/v1/alerts + /alerts page
│       │   ├── metadata.py      # /api/v1/metadata (Kafka)
│       │   ├── ml_anomalies.py  # /api/v1/ml/anomalies (ML)
│       │   ├── docs.py          # /api/docs (Swagger UI)
│       │   ├── health.py        # /health
│       │   ├── web.py           # Pages web UI
│       │   └── upload.py        # /upload, /api/v1/upload/preview
│       ├── templates/           # Templates HTML
│       │   ├── base.html        # Template de base + navbar
│       │   ├── dashboard.html   # Dashboard principal
│       │   ├── upload.html      # Upload de fichiers
│       │   ├── search.html      # Recherche avancée
│       │   ├── metadata.html    # Métadonnées Kafka
│       │   ├── ml_anomalies.html # Anomalies ML
│       │   └── alerts.html      # Alertes de sécurité
│       └── services/
│           ├── clients.py       # Connexions ES, MongoDB, Redis
│           └── validation.py    # Validation des fichiers
│
├── docs/                        # Documentation
│   ├── openapi.yaml             # Spécification OpenAPI (source)
│   ├── KIBANA_DASHBOARD_GUIDE.md  # Guide détaillé Kibana
│   ├── SPRINT_4_CHECKLIST.md    # Checklist Sprint 4
│   └── postman/                 # Collection Postman (à venir)
│
├── tests/                       # Tests pytest
│   ├── conftest.py              # Configuration pytest
│   ├── test_validation.py       # Tests du module validation
│   └── test_upload.py           # Tests des routes upload
│
└── scripts/                     # Scripts utilitaires
    └── generate_logs.py         # Génération de logs de test
```

---

## 📡 API REST

### Documentation Interactive

**Swagger UI** : http://localhost:8000/api/docs

Utilisez **"Try it out"** pour tester chaque endpoint directement dans le navigateur.

### Endpoints Principaux

#### 🏥 Health Check
```http
GET /health
```
Retourne l'état de tous les services (Elasticsearch, MongoDB, Redis).

#### 📤 Upload de Logs
```http
POST /upload
Content-Type: multipart/form-data

file: <fichier.csv|json|txt>
```
**Formats supportés** : CSV, JSON (NDJSON), TXT  
**Taille max** : 100 Mo  
**Réponse** : `201 Created` avec métadonnées du fichier

#### 🔍 Recherche de Logs
```http
GET /api/v1/logs?q=login&level=ERROR&date_from=2024-11-29T00:00:00Z&page=1&size=50&sort=date&order=desc
```
**Paramètres** :
- `q` : Recherche textuelle (tous champs)
- `level` : Niveau (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `service` : Nom du service
- `date_from`, `date_to` : Plage de dates (ISO8601)
- `page` : Numéro de page (défaut 1)
- `size` : Résultats par page (max 100, défaut 50)
- `sort` : Tri (date, level, service)
- `order` : Ordre (asc, desc)

#### 📊 Statistiques
```http
GET /api/v1/stats
```
Retourne : `total_logs`, `error_logs`, `files_uploaded`, `logs_today`

#### 📋 Liste des Fichiers
```http
GET /api/v1/files?status=ingested&page=1&size=50
```

#### 🔎 Historique des Recherches
```http
GET /api/v1/searches?page=1&size=50
```

#### 🔬 Prévisualisation
```http
POST /api/v1/upload/preview
Content-Type: multipart/form-data

file: <fichier>
```
Valide et retourne les 10 premières lignes **sans ingestion**.

---

## 🧰 Commandes Utiles

### Gestion des Services

```bash
# Démarrer
docker compose up -d

# Arrêter
docker compose down

# Redémarrer un service
docker compose restart webapp

# Reconstruire l'image webapp après modification du code
docker compose up -d --build webapp

# Voir les logs
docker compose logs -f webapp
docker compose logs -f logstash

# Supprimer les volumes (⚠️ efface les données)
docker compose down -v
```

### Accès aux Conteneurs

```bash
# Shell dans la webapp
docker exec -it webapp bash

# Shell dans Elasticsearch
docker exec -it elasticsearch bash

# Vérifier les index ES
curl http://localhost:9200/_cat/indices?v

# Vérifier MongoDB
docker exec -it mongodb mongosh --eval "db.files.countDocuments()"

# Vérifier Redis
docker exec -it redis redis-cli KEYS "cache:*"
```

### Tests

```bash
# Installer les dépendances (dans le venv)
source .venv/bin/activate
pip install -r webapp/requirements.txt

# Lancer les tests unitaires
pytest tests/test_validation.py -v

# Lancer tous les tests avec couverture
pytest tests/ --cov=webapp/app --cov-report=html

# Voir le rapport de couverture
open htmlcov/index.html
```

---

## 🎯 Fonctionnalités Implémentées

### Sprint 2 ✅

- [x] **A0** : Environnement Docker Compose complet (6 services)
- [x] **A1** : Health check Logstash (correction du défaut 9600)
- [x] **A2** : Tests complets de l'API (tous les endpoints validés)
- [x] **A3** : Cache Redis opérationnel (TTL 60s, clés SHA1)
- [x] **A4** : Délai d'ingestion < 10s (mesuré : 4 secondes pour 100 logs)
- [x] **A5** : Documentation Swagger/OpenAPI avec "Try it out"
- [x] **A6** : Tests pytest (validation.py, routes upload) - 16 tests passés
- [ ] **A7** : Collection Postman (en cours)
- [ ] **A8** : README.md final (ce fichier)
- [ ] **A9** : Démarrage à froid et critères de fin de sprint

### Configuration ELK

- **Elasticsearch** : Index pattern `logs-security-*`, mapping adapté (keyword, date, IP, geo)
- **Logstash** : 3 pipelines (CSV, JSON, TXT) avec filtres `csv`, `json`, `date`, `mutate`, `grok`, `geoip`
- **Kibana** : Data view `logs-security`, dashboard avec 3 visualisations (timeline, top IPs, distribution)

### Backend Flask

- Routes : `/health`, `/upload`, `/api/v1/logs`, `/api/v1/logs/{id}`, `/api/v1/files`, `/api/v1/stats`, `/api/v1/searches`, `/api/v1/upload/preview`
- Validation : formats CSV/JSON/TXT, structure, UTF-8, taille max
- Cache Redis : requêtes `/search` et `/api/v1/logs`
- MongoDB : collections `files` et `searches`

---

## 📚 Données de Test

### Générer des Logs

```bash
python3 scripts/generate_logs.py --format csv --lines 1000 --output test_logs.csv
```

### Uploader via l'API

```bash
curl -X POST -F "file=@test_logs.csv" http://localhost:8000/upload
```

### Vérifier l'Ingestion

```bash
# Attendre 5 secondes
sleep 5

# Compter les logs
curl http://localhost:9200/logs-security-*/_count
```

---

## 🐛 Dépannage

### Elasticsearch ne démarre pas

**Erreur** : `max virtual memory areas vm.max_map_count [65530] is too low`

**Solution** (Linux/WSL) :
```bash
sudo sysctl -w vm.max_map_count=262144
```

### Logstash port 9600 inaccessible (défaut connu)

**Symptôme** : `curl localhost:9600` → "Empty reply"  
**Contournement** :
```bash
docker compose restart logstash
```
(Pas de risque de doublon tant qu'aucun upload n'est en cours)

### Services "Unhealthy"

```bash
# Vérifier les logs
docker compose logs elasticsearch
docker compose logs logstash

# Redémarrer le service
docker compose restart <service>
```

### Webapp renvoie 503

Les services backend (ES, MongoDB, Redis) ne sont pas accessibles. Vérifier avec :
```bash
docker compose ps
curl http://localhost:8000/health
```

---

## 🔐 Sécurité

**Développement seulement** : Aucune authentification n'est activée (Sprint 3).

**Production (non implémenté)** :
- Elasticsearch : authentification activée
- Variables sensibles dans `.env` (non versionné)
- HTTPS avec Nginx reverse proxy
- Rate limiting sur l'API

---

## 🚧 Limitations Connues

- **Sort `level`** : tri alphabétique (CRITICAL, DEBUG, ERROR...), pas par gravité
- **Index `logs-security-errors`** : inclus dans le comptage (vérifier impact)
- **Cache** : s'applique aussi à `/api/v1/logs` (pas seulement `/search`)
- **Défaut Logstash 9600** : cause racine non identifiée (contournement en place)

---

## 🤖 Machine Learning : Détection d'Anomalies

### Architecture ML

Le module ML utilise **Isolation Forest** pour détecter automatiquement les comportements anormaux dans les logs :

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│Elasticsearch │────▶│  ML Worker   │────▶│   MongoDB    │
│    (logs)    │     │ (scikit-learn)│     │ (anomalies)  │
└──────────────┘     └──────────────┘     └──────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │ Flask API    │
                     │  + Web UI    │
                     └──────────────┘
```

**Services** :
- **ml-worker** : Service Python qui analyse les logs toutes les 5 minutes
- **MongoDB** : Stocke les anomalies détectées et les métadonnées du modèle
- **Webapp** : API + dashboard de visualisation des anomalies

### Fonctionnalités ML

1. **Extraction de Features** (11 dimensions) :
   - `request_count` : Nombre total de requêtes
   - `error_rate` : Pourcentage d'erreurs
   - `unique_ips_count` : Nombre d'IPs uniques
   - `countries_count` : Nombre de pays différents
   - `services_count` : Nombre de services différents
   - `event_types_count` : Nombre de types d'événements
   - `failed_logins` : Nombre de tentatives de login échouées
   - `night_activity_rate` : Activité nocturne (00h-06h)
   - `critical_errors` : Nombre d'erreurs critiques
   - `avg_time_between_requests` : Temps moyen entre requêtes
   - `std_time_between_requests` : Écart-type du temps entre requêtes

2. **Entraînement Automatique** :
   - Modèle réentraîné toutes les heures
   - Fenêtre d'analyse : 1 heure de logs
   - Algorithme : Isolation Forest (contamination=0.1, 100 estimators)
   - Modèle sauvegardé dans `/models/anomaly_model.pkl`

3. **Détection en Temps Réel** :
   - Analyse toutes les 5 minutes
   - Seuil d'anomalie : 0.7 (scores > 0.7 = anomalie)
   - Calcul de sévérité : low (0.7-0.8), medium (0.8-0.9), high (>0.9)
   - Stockage dans MongoDB collection `ml_anomalies`

### API ML

#### 📊 Statistiques des Anomalies
```http
GET /api/v1/ml/anomalies/stats
```
**Réponse** :
```json
{
  "total_anomalies": 42,
  "by_severity": {"high": 5, "medium": 15, "low": 22},
  "by_entity_type": {"user": 20, "ip": 22},
  "last_check": "2024-12-01T10:35:00Z",
  "model_info": {
    "last_trained": "2024-12-01T10:00:00Z",
    "n_samples": 1250,
    "contamination": 0.1
  }
}
```

#### 🔍 Liste des Anomalies
```http
GET /api/v1/ml/anomalies?severity=high&entity_type=user&page=1&size=50
```
**Paramètres** :
- `severity` : Filtre par gravité (high, medium, low)
- `entity_type` : Type d'entité (user, ip)
- `page`, `size` : Pagination

#### 🔬 Détail d'une Anomalie
```http
GET /api/v1/ml/anomalies/<id>
```
**Réponse** :
```json
{
  "_id": "674c1234abcd5678ef901234",
  "entity": "user123",
  "entity_type": "user",
  "anomaly_score": 0.85,
  "severity": "medium",
  "features": {
    "request_count": 1500,
    "error_rate": 0.42,
    "failed_logins": 15,
    ...
  },
  "detected_at": "2024-12-01T10:35:00Z",
  "time_window": {"start": "...", "end": "..."}
}
```

### Interface Web

**Page ML Anomalies** : http://localhost:8000/ml-anomalies

**Fonctionnalités** :
- Dashboard avec 4 cartes KPI (total, high/medium/low severity)
- Graphique en temps réel de la distribution par gravité
- Tableau avec filtres (gravité, type d'entité)
- Pagination et recherche
- Modal de détail avec toutes les features
- Indicateur du dernier entraînement du modèle

### Configuration ML

Variables d'environnement dans `.env` :

```bash
# ML Worker Configuration
ML_CHECK_INTERVAL=300          # Intervalle de vérification (secondes)
ML_TRAINING_INTERVAL=3600      # Intervalle de réentraînement (secondes)
ML_ANOMALY_THRESHOLD=0.7       # Seuil de détection (0-1)
ML_WINDOW_HOURS=1              # Fenêtre d'analyse (heures)
ML_CONTAMINATION=0.1           # Proportion d'anomalies attendues
ML_N_ESTIMATORS=100            # Nombre d'arbres Isolation Forest
ML_MAX_SAMPLES=256             # Échantillons max par arbre
```

### Cas d'Usage

**Détection automatique de** :
- 🚨 **Attaques brute-force** : Augmentation soudaine de `failed_logins`
- 🌍 **Connexions suspectes** : Utilisateur se connectant depuis de nombreux pays
- ⏰ **Activité nocturne anormale** : Taux élevé de `night_activity_rate`
- ⚠️ **Comportements anormaux** : Pics de requêtes ou d'erreurs inhabituels
- 🔒 **Compromission de compte** : Changement soudain de patterns d'utilisation

### Tests Manuels

```bash
# Vérifier que le ML worker tourne
docker compose ps ml-worker

# Voir les logs du worker
docker logs ml-worker --tail 50 -f

# Compter les anomalies détectées
docker exec mongodb mongosh elk_monitoring --eval 'db.ml_anomalies.countDocuments({})'

# Vérifier l'état du modèle
docker exec mongodb mongosh elk_monitoring --eval 'db.ml_models.find().pretty()'

# Tester l'API
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/ml/anomalies/stats | python3 -m json.tool
```

---

## 📅 Sprints Suivants

### Sprint 3 ✅

- [x] **B1** : Login avec validation (username, password)
- [x] **B2** : Sessions Redis avec CSRF protection
- [x] **B3** : Logout et invalidation session
- [x] **B4** : Blocage d'IP après 5 échecs (blocklist Redis, TTL 15 min)
- [x] **B5** : Tests complets (11 tests passés)
- [x] **B6** : Rôles analyste/admin avec décorateurs
- [x] **B7** : Dashboard Kibana (préparation)
- [x] **B8** : Documentation des endpoints d'authentification
- [x] **F1** : Interface web Bootstrap 5 responsive
- [x] **F2** : Page de connexion sécurisée
- [x] **F3** : Dashboard principal avec statistiques
- [x] **F4** : Upload de fichiers avec prévisualisation
- [x] **F5** : Recherche avancée avec filtres
- [x] **F6** : Affichage des résultats avec pagination

### Sprint 4 ✅

- [x] **Dashboard Kibana Complet** : 3 visualisations + 1 dashboard exporté
  - **Security Logs Timeline** : Graphique temporel coloré par niveau (Area chart)
  - **Top 10 Source IPs** : Barre horizontale des IPs les plus actives
  - **Log Level Distribution** : Répartition par niveau (Donut chart)
  - **Dashboard "Security Logs Overview"** : Vue consolidée avec auto-refresh 1 minute
- [x] **Data View** : `logs-security-*` configuré avec `@timestamp`
- [x] **Export NDJSON** : Fichier complet dans `elk/kibana/dashboards/`
- [x] **Documentation** : Guide complet et checklist étape par étape

### Sprint 5 (Propositions d'amélioration)

**Option 1 - Alerting** :
- Règles d'alertes configurables
- Notifications email et webhook (Slack/Discord)
- Dashboard des alertes avec Acknowledge/Resolve/Snooze

**Option 2 - Observabilité** :
- Prometheus + Grafana
- Métriques applicatives et business
- Logs structurés JSON avec trace_id

**Option 3 - Sécurité avancée** :
- HTTPS avec certificats SSL
- Authentification Elasticsearch
- Rate limiting et WAF

### Sprint 5 (Module L : Observabilité)

- Prometheus + Grafana
- Métriques applicatives et business
- Logs structurés JSON avec trace_id

---

## 📞 Contact

**Étudiant** : Jaouhar Aissa  
**Encadrant** : M. Mohamed Najeh Issaoui (issaoui.mn@itbs.tn)  
**Dépôt GitHub** : https://github.com/JaouharAissa/Mini-Projet-ELK

---

## 📄 Licence

Projet académique - IT Business School © 2024
