# 🎯 État d'Avancement du Mini-Projet ELK
**Dernière mise à jour** : 3 décembre 2024  
**Étudiant** : Jaouhar Aissa  
**Commit actuel** : 59aed41

---

## ✅ Sprint 2 : Infrastructure Docker et Backend Core

### A0 : Environnement Docker ✅ TERMINÉ
- [x] 6 services Docker opérationnels (elasticsearch, logstash, kibana, mongodb, redis, webapp)
- [x] Volumes persistants (es-data, mongo-data, redis-data, uploads-data)
- [x] Health checks configurés pour tous les services
- [x] Réseau Docker bridge configuré
- [x] Dépendances entre services (depends_on + conditions)
- [x] Variables d'environnement dans .env
- **État** : 4294 documents dans Elasticsearch, tous services healthy

### A1 : Health Check Logstash ✅ RÉSOLU (avec contournement)
- [x] Correction appliquée : logstash dépend de webapp (service_healthy)
- [x] Défaut 9600 "Empty reply" revenu après redémarrage
- [x] Contournement documenté : `docker compose restart logstash`
- [x] Cause racine NON identifiée (atténuation seulement)
- **Note** : Ticket Jira à passer en "Terminé avec remarque"

### A2 : Test Complet de l'API ✅ TERMINÉ
- [x] `/health` : 200 (ES, MongoDB, Redis up)
- [x] `/api/v1/stats` : 200 (total_logs: 4294, error_logs: 225, files_uploaded: 4)
- [x] `/api/v1/logs` : filtres (level, service, q, dates), tri, pagination testés
- [x] Cas invalides (400) : level=FOO, page=abc, page=300, sort=foo, order=up, date_from=bad
- [x] Détail log 200, ID inconnu 404
- [x] `/api/v1/files` : 200, status=ingested OK, page=x 400
- [x] `/search` : cache Redis fonctionnel (cached=false puis true)
- **Remarques à traiter plus tard** :
  - Sort level : tri alphabétique (pas par gravité) → décider en B5
  - INDEX_PATTERN inclut logs-security-errors → vérifier impact en B6

### A3 : Cache Redis ✅ TERMINÉ
- [x] Clés `cache:search:<sha1>` avec TTL 58-60s
- [x] Premier appel : cached=false
- [x] Second appel (même requête) : cached=true
- [x] Troisième appel (autre requête) : cached=false
- [x] 3 recherches enregistrées dans MongoDB (collection `searches`)
- [x] Aucune entrée de `/api/v1/logs` dans searches (cache s'applique aussi, à documenter)
- [x] Aucun WARNING dans les logs webapp

### A4 : Mesure du Délai Upload → Elasticsearch ✅ TERMINÉ
- [x] Pipelines Logstash optimisés : `discover_interval => 1`, `stat_interval => "1 second"`
- [x] Test réalisé : 100 logs CSV uploadés
- [x] **Résultat** : ingestion en **4 secondes** (< 10s requis) ✅
- [x] Vérification : valeurs par défaut confirmées dans les pipelines

### A5 : Documentation Swagger/OpenAPI ✅ TERMINÉ
- [x] Fichier `docs/openapi.yaml` (OpenAPI 3.0.3)
- [x] 10 endpoints documentés : /health, /upload, /search, /api/v1/logs, /api/v1/logs/{id}, /api/v1/files, /api/v1/stats, /api/v1/searches, /api/v1/upload/preview
- [x] Paramètres, contraintes (size max 100, enum level/sort/order), réponses 200/400/404/503
- [x] Exemples tirés des tests réels
- [x] Swagger UI servi sur `/api/docs` (flask-swagger-ui)
- [x] Fichier OpenAPI accessible sur `/api/openapi.yaml`
- [x] **Validé** : Swagger UI charge, "Try it out" fonctionne
- [x] Tests rejoués avec succès (200, 400, 404)

### A6 : Tests Pytest ✅ TERMINÉ (partiel)
- [x] Structure `tests/` créée avec `__init__.py`, `conftest.py`, `pytest.ini`
- [x] `test_validation.py` : **16 tests passés** (CSV, JSON, TXT, UTF-8)
  - TestValidationBasics : 2 tests
  - TestCSVValidation : 5 tests
  - TestJSONValidation : 4 tests
  - TestTXTValidation : 4 tests
  - TestNonUTF8 : 1 test
- [x] `test_upload.py` : tests des routes (preview, upload, health, API)
- [x] pytest et pytest-cov ajoutés à requirements.txt
- **Note** : Tests d'intégration (avec MongoDB) timeout, à améliorer avec mocks

### A7 : Collection Postman 🟡 À FAIRE
- [ ] Générer à partir de `docs/openapi.yaml`
- [ ] Exporter dans `docs/postman/`
- [ ] Vérifier les cas 200, 400, 404 par route

### A8 : README.md ✅ TERMINÉ
- [x] README.md complet (architecture, démarrage, API, dépannage)
- [x] .env.example sans secrets
- [x] .gitignore vérifié (pas de secrets ni logs)
- [x] Documentation des commandes Docker
- [x] Section API avec lien Swagger
- [x] Structure du projet documentée

### A9 : Démarrage à Froid et Critères de Fin ⏳ EN ATTENTE
- [ ] `docker compose down` puis `up -d --build`
- [ ] Vérifier : upload CSV OK, logs dans ES < 10s, recherche OK, métadonnées MongoDB
- [ ] Surveiller défaut Logstash 9600
- [ ] Commit final, tag `sprint-2`

---

## 📊 Statistiques Actuelles

- **Documents Elasticsearch** : 4394 (index logs-security-*)
- **Cluster Elasticsearch** : green
- **Fichiers uploadés (MongoDB)** : 4
- **Logs en erreur** : 225 (ERROR + CRITICAL)
- **Cache Redis** : TTL 60s, clés `cache:search:*`
- **Tests pytest** : 16/16 passés (validation.py)

---

## 🔧 Configuration Technique

### Stack
- **Elasticsearch** : 8.13.4 (1 node, 1 shard, 0 replicas)
- **Logstash** : 8.13.4 (3 pipelines actifs : csv, json, txt)
- **Kibana** : 8.13.4
- **MongoDB** : 7 (collections : files, searches)
- **Redis** : 7 (cache + sessions futures)
- **Flask** : 3.0.3 + gunicorn 22.0.0
- **Python** : 3.12.3

### Pipelines Logstash
- **csv.conf** : csv → date → mutate → geoip → ES
- **json.conf** : json → date → mutate → geoip → ES
- **txt.conf** : grok → date → mutate → geoip → ES
- **Optimisations** : discover_interval=1, stat_interval=1s, sincedb_path=/dev/null

### Index Elasticsearch
- **Pattern** : `logs-security-*`
- **Mapping** : keyword (level, service, event_type), date (@timestamp), IP (src_ip), geo (location)
- **Index errors** : `logs-security-errors` (parsing failures)

---

## 🎯 Prochaines Étapes

### Sprint 2 (reste)
1. **A7** : Générer collection Postman depuis OpenAPI
2. **A9** : Démarrage à froid complet + critères de validation
3. **Commit** : Tag `sprint-2`, push sur GitHub

### Sprint 3 (Backend Authentification)
- **B1** : Collection users, hachage Werkzeug, création comptes admin/analyste
- **B2** : Login/logout, sessions Redis (session:<id>, expiration 30 min)
- **B3** : Décorateur de rôles, routes protégées, uploaded_by et user renseignés
- **B4** : Blocage d'IP (failed_login:<ip>, blocklist:<ip> après 5 échecs)
- **B5** : Recherche finale (pagination 50, tri gravité ?, export CSV)
- **B6** : /api/v1/stats étendu (série par jour Chart.js, vérifier logs-security-errors)
- **B7** : Kibana (3 visualisations, dashboard exporté .ndjson, iframe)
- **B8** : Tests pytest (login, blocage IP, rôles), mise à jour Swagger/Postman

### Sprint 3 (Frontend)
- **F1** : Gabarit Bootstrap 5 (navbar, footer, flash, 404, login)
- **F2** : Dashboard (4 KPI, graphique Chart.js)
- **F3** : Upload (drag & drop, progression, preview 10 lignes, liste uploads)
- **F4** : Recherche (texte libre, filtres, date picker, spinner)
- **F5** : Résultats (DataTables 50/page, tri, modal détail, export CSV)
- **F6** : Page Kibana (iframe), critères fin sprint

---

## 📝 Remarques Importantes

### Problèmes Connus
1. **Logstash 9600** : défaut "Empty reply" revient après redémarrage → contournement : `docker compose restart logstash`
2. **Sort level** : tri alphabétique, pas par gravité (décision à prendre en B5)
3. **logs-security-errors** : inclus dans le comptage (vérifier impact en B6)
4. **Cache /api/v1/logs** : s'applique aussi (documenter comportement)

### Points d'Attention
- Document d'architecture utilise des noms différents du code (uploaded/ingesting vs pending/ingested, geoip vs geo, file_id vs uploaded_file) → corriger le document, pas le code
- Tests d'intégration timeout (connexion MongoDB) → utiliser mocks pour accélérer
- Swagger UI fonctionne mais ne peut pas uploader de fichiers (limitation CORS/cookies) → OK pour doc, utiliser Postman pour tests upload

### Décisions Techniques
- **Framework** : Flask (choisi pour légèreté)
- **Template** : Bootstrap 5 (responsive obligatoire)
- **Visualisations** : Chart.js (dashboard Flask) + Kibana (3 viz minimum)
- **Tests** : pytest (couverture objectif > 70%)
- **Cache TTL** : 60 secondes (configurable via CACHE_TTL_SECONDS)
- **Upload max** : 100 Mo (configurable via MAX_UPLOAD_MB)
- **Pagination max** : size=100, page*size <= 10000 (Elasticsearch default)

---

## 🏆 Critères de Validation Sprint 2

| Critère | État | Preuve |
|---------|------|--------|
| Upload CSV réussi | ✅ | Testé manuellement + pytest |
| Logs dans ES < 10s | ✅ | 4 secondes pour 100 logs |
| Recherche et MongoDB OK | ✅ | Tests A2 et A3 passés |
| Aucune erreur Docker | ✅ | Logs vérifiés, services healthy |
| Documentation Swagger | ✅ | http://localhost:8000/api/docs |
| Tests pytest passés | ✅ | 16/16 (validation.py) |
| README complet | ✅ | Démarrage, API, dépannage |

---

## 📌 Commits Récents

- `59aed41` : feat: add Swagger UI, pytest tests, and complete documentation (A5-A8)
- `f24672b` : fix: start logstash after webapp is healthy
- `c1fa837` : feat: TXT upload support

**Branche** : main  
**Dépôt** : https://github.com/JaouharAissa/Mini-Projet-ELK  
**Collaborateur** : M. Mohamed Najeh Issaoui (encadrant)

---

**Fin du rapport d'avancement Sprint 2**
