# 🎓 Guide de Démonstration Swagger UI pour le Professeur

**Projet** : Mini-Projet ELK - Monitoring et Analyse de Logs  
**Étudiant** : Jaouhar Aissa  
**Encadrant** : M. Mohamed Najeh Issaoui  
**Objectif** : Démontrer les fonctionnalités API via Swagger UI

---

## 📋 Préparation Avant la Démo

### 1. Vérifier que tous les services sont démarrés

```bash
cd ~/projects/Mini-Projet-ELK
docker compose ps
```

**Tous les services doivent afficher** : `Up (healthy)` ✅

### 2. URLs à avoir sous la main

- **Swagger UI** : http://localhost:8000/api/docs
- **Dashboard** : http://localhost:8000/dashboard
- **Login** : http://localhost:8000/login

---

## 🎬 Scénario de Démonstration (15-20 minutes)

### 📍 ÉTAPE 1: Accéder à Swagger UI (1 min)

1. **Ouvrir le navigateur**
2. **Aller sur** : http://localhost:8000/api/docs
3. **Montrer l'interface Swagger UI** avec tous les endpoints organisés par catégories

**Points à mentionner:**
- Interface interactive pour tester l'API
- Documentation OpenAPI 3.0.3
- Tous les endpoints documentés avec schémas
- Possibilité de tester directement ("Try it out")

---

### 📍 ÉTAPE 2: Authentification (3 min)

#### A. Montrer qu'on ne peut pas accéder aux endpoints protégés

1. **Dérouler** : `GET /api/v1/stats`
2. **Cliquer** : "Try it out"
3. **Cliquer** : "Execute"
4. **Résultat attendu** : `401 Unauthorized`

```json
{
  "error": "Authentication required"
}
```

**Point à mentionner** : "Toutes les API sont protégées par authentification"

#### B. Se connecter

1. **Ouvrir un nouvel onglet** : http://localhost:8000/login
2. **Entrer les identifiants:**
   - Username: `admin`
   - Password: `Admin@2024`
3. **Cliquer** : "Se connecter"
4. **Montrer** : Redirection vers le Dashboard
5. **Montrer** : Menu utilisateur en haut à droite (admin, rôle)

**Point à mentionner** : "Session créée dans Redis avec TTL 30 minutes"

#### C. Retourner sur Swagger et retester

1. **Retourner sur** : http://localhost:8000/api/docs
2. **Dérouler** : `GET /api/v1/stats`
3. **Cliquer** : "Try it out"
4. **Cliquer** : "Execute"
5. **Résultat attendu** : `200 OK` avec les statistiques

```json
{
  "total_logs": 4396,
  "logs_today": 42,
  "error_logs": 226,
  "files_uploaded": 5
}
```

**Point à mentionner** : "Session cookie automatiquement envoyé par le navigateur"

---

### 📍 ÉTAPE 3: Tester l'Endpoint Health (2 min)

1. **Dérouler** : `GET /health`
2. **Cliquer** : "Try it out"
3. **Cliquer** : "Execute"
4. **Montrer le résultat** :

```json
{
  "status": "healthy",
  "services": {
    "elasticsearch": "up",
    "mongodb": "up",
    "redis": "up"
  },
  "version": "1.0.0",
  "timestamp": "2024-12-03T..."
}
```

**Points à mentionner:**
- Endpoint public (pas d'auth requise)
- Vérifie la connexion aux 3 services critiques
- Utilisé pour monitoring en production

---

### 📍 ÉTAPE 4: Recherche de Logs (5 min)

#### A. Recherche simple

1. **Dérouler** : `GET /api/v1/logs`
2. **Cliquer** : "Try it out"
3. **Remplir les paramètres:**
   - `level` : ERROR
   - `size` : 10
   - `page` : 1
4. **Cliquer** : "Execute"
5. **Montrer le résultat:**

```json
{
  "total": 226,
  "page": 1,
  "size": 10,
  "took_ms": 45,
  "cached": false,
  "hits": [
    {
      "id": "...",
      "@timestamp": "2024-12-03T...",
      "level": "ERROR",
      "service": "auth-service",
      "message": "Failed login attempt",
      "src_ip": "192.168.1.100"
    },
    ...
  ]
}
```

**Points à mentionner:**
- 226 logs ERROR trouvés
- Pagination automatique
- Temps de réponse (~45ms)
- Cache Redis désactivé au premier appel (`cached: false`)

#### B. Montrer le cache Redis

1. **Cliquer à nouveau** : "Execute" (même requête)
2. **Montrer** : `cached: true` et temps réduit (~10-20ms)

**Point à mentionner** : "Cache Redis avec TTL 60 secondes pour optimiser les performances"

#### C. Recherche avec filtres multiples

1. **Modifier les paramètres:**
   - `level` : ERROR
   - `service` : auth-service
   - `date_from` : 2024-12-01
   - `sort` : date
   - `order` : desc
2. **Cliquer** : "Execute"
3. **Montrer** : Résultats filtrés

**Points à mentionner:**
- Combinaison de filtres (AND)
- Tri par date, niveau, ou service
- Recherche full-text sur `q` (message, username, event_type)

---

### 📍 ÉTAPE 5: Détail d'un Log (2 min)

1. **Copier un ID** depuis la recherche précédente
2. **Dérouler** : `GET /api/v1/logs/{log_id}`
3. **Cliquer** : "Try it out"
4. **Coller l'ID** dans le champ `log_id`
5. **Cliquer** : "Execute"
6. **Montrer le résultat complet** :

```json
{
  "id": "abc123...",
  "index": "logs-security-2024.12.03",
  "@timestamp": "2024-12-03T10:30:45.123Z",
  "level": "ERROR",
  "service": "auth-service",
  "message": "Failed login attempt from 192.168.1.100",
  "src_ip": "192.168.1.100",
  "username": "unknown",
  "event_type": "authentication_failed",
  "location": {
    "city": "Tunis",
    "country_name": "Tunisia",
    "latitude": 36.8065,
    "longitude": 10.1815
  }
}
```

**Points à mentionner:**
- Toutes les propriétés du log
- Géolocalisation GeoIP (si disponible)
- Index Elasticsearch organisé par date

---

### 📍 ÉTAPE 6: Liste des Fichiers Uploadés (2 min)

1. **Dérouler** : `GET /api/v1/files`
2. **Cliquer** : "Try it out"
3. **Paramètres (optionnels):**
   - `status` : ingested
   - `page` : 1
   - `size` : 20
4. **Cliquer** : "Execute"
5. **Montrer le résultat:**

```json
{
  "total": 5,
  "page": 1,
  "size": 20,
  "files": [
    {
      "id": "...",
      "filename": "security_logs.csv",
      "stored_name": "abc123...csv",
      "type": "csv",
      "size_bytes": 524288,
      "log_count": 1000,
      "status": "ingested",
      "uploaded_at": "2024-12-03T...",
      "uploaded_by": "admin",
      "ingested_at": "2024-12-03T..."
    },
    ...
  ]
}
```

**Points à mentionner:**
- Tracking des fichiers uploadés
- Statut : "pending" ou "ingested"
- Suivi de l'utilisateur (`uploaded_by`)
- Métadonnées stockées dans MongoDB

---

### 📍 ÉTAPE 7: Historique des Recherches (2 min)

1. **Dérouler** : `GET /api/v1/searches`
2. **Cliquer** : "Try it out"
3. **Cliquer** : "Execute"
4. **Montrer le résultat:**

```json
{
  "searches": [
    {
      "id": "...",
      "params": {
        "level": "ERROR",
        "service": "auth-service",
        "page": 1,
        "size": 10
      },
      "total": 226,
      "created_at": "2024-12-03T...",
      "user": "admin"
    },
    ...
  ]
}
```

**Points à mentionner:**
- Historique des 20 dernières recherches
- Tracking de l'utilisateur
- Stocké dans MongoDB
- Utile pour audit et analytics

---

### 📍 ÉTAPE 8: Test d'Erreurs et Validation (3 min)

#### A. Test 404 - Log inexistant

1. **Dérouler** : `GET /api/v1/logs/{log_id}`
2. **Cliquer** : "Try it out"
3. **Entrer un ID invalide** : `invalid-log-id-12345`
4. **Cliquer** : "Execute"
5. **Montrer** : `404 Not Found`

```json
{
  "error": "Log not found."
}
```

#### B. Test 400 - Paramètres invalides

1. **Dérouler** : `GET /api/v1/logs`
2. **Cliquer** : "Try it out"
3. **Entrer des paramètres invalides:**
   - `level` : INVALID_LEVEL
   - `page` : abc
4. **Cliquer** : "Execute"
5. **Montrer** : `400 Bad Request`

```json
{
  "error": "level must be one of: DEBUG, INFO, WARNING, ERROR, CRITICAL"
}
```

**Points à mentionner:**
- Validation stricte des paramètres
- Messages d'erreur clairs et explicites
- Codes HTTP standards (200, 400, 401, 404, 503)

---

### 📍 ÉTAPE 9: Montrer les Schémas OpenAPI (2 min)

1. **Dérouler** : `GET /api/v1/logs`
2. **Cliquer sur "Schema" (à côté de Example Value)**
3. **Montrer** : Structure complète de la réponse

```yaml
LogSearchResponse:
  type: object
  properties:
    total:
      type: integer
      description: Nombre total de résultats
    page:
      type: integer
    size:
      type: integer
    took_ms:
      type: integer
      description: Temps de réponse Elasticsearch
    cached:
      type: boolean
      description: Résultat depuis cache Redis
    hits:
      type: array
      items:
        $ref: '#/components/schemas/LogEntry'
```

**Points à mentionner:**
- Documentation complète avec types
- Schémas réutilisables
- Format OpenAPI 3.0.3 standard
- Peut générer clients automatiquement (Python, JS, etc.)

---

## 🎁 Points Bonus à Montrer

### 1. Télécharger la spécification OpenAPI

**URL directe** : http://localhost:8000/api/openapi.yaml

**Montrer** : Fichier YAML complet (peut être importé dans Postman, Insomnia, etc.)

### 2. Collection Postman

**Localisation** : `docs/postman/Mini-Projet-ELK.postman_collection.json`

**Montrer** : 16 requêtes préconfigurées avec tests automatisés

### 3. Dashboard Web

**URL** : http://localhost:8000/dashboard

**Montrer rapidement:**
- 4 KPI cards (mêmes données que `/api/v1/stats`)
- Graphique Chart.js
- Table fichiers récents
- Interface Bootstrap 5 responsive

---

## 📊 Résumé de la Démonstration

### Ce qui a été démontré:

✅ **10 endpoints API** testés en direct  
✅ **Authentification** avec sessions Redis  
✅ **Protection** des routes sensibles  
✅ **Cache Redis** pour optimisation  
✅ **Validation** des paramètres  
✅ **Gestion d'erreurs** (400, 401, 404)  
✅ **Documentation OpenAPI** complète  
✅ **Schémas** et types documentés  
✅ **Tracking utilisateur** (uploaded_by, user)  
✅ **Performance** (temps de réponse, cache)

### Technologies démontrées:

- Flask 3.0 (API REST)
- Elasticsearch 8.13.4 (recherche)
- MongoDB 7 (métadonnées)
- Redis 7 (cache + sessions)
- Swagger UI (documentation interactive)
- OpenAPI 3.0.3 (spécification)

---

## 🎯 Messages Clés pour le Prof

1. **"Toutes les API sont protégées par authentification"**
   - Login obligatoire
   - Sessions Redis avec TTL
   - Tracking de l'utilisateur

2. **"Performance optimisée avec cache Redis"**
   - Premier appel: query Elasticsearch
   - Appels suivants: depuis Redis
   - TTL 60 secondes

3. **"Documentation complète et testable"**
   - OpenAPI 3.0.3 standard
   - Interface Swagger interactive
   - Collection Postman avec 16 requêtes

4. **"Validation stricte et gestion d'erreurs"**
   - Codes HTTP standards
   - Messages d'erreur clairs
   - Validation côté serveur

5. **"Architecture modulaire et maintenable"**
   - Services séparés (auth, session, security)
   - Décorateurs réutilisables
   - Tests automatisés (27/27 passed)

---

## 🔧 Troubleshooting (Au cas où)

### Si Swagger ne charge pas:

```bash
# Vérifier que webapp est up
docker compose ps webapp

# Redémarrer webapp
docker compose restart webapp

# Attendre 10 secondes
sleep 10

# Recharger http://localhost:8000/api/docs
```

### Si pas authentifié:

```bash
# Se déconnecter et se reconnecter
# 1. Aller sur http://localhost:8000/login
# 2. Entrer: admin / Admin@2024
# 3. Retourner sur Swagger
```

### Si pas de données:

```bash
# Vérifier Elasticsearch
curl http://localhost:9200/logs-security-*/_count

# Si vide, uploader des logs via l'interface web
# http://localhost:8000/upload-ui
```

---

## 📝 Notes pour la Présentation

### Ordre recommandé:

1. ✅ Intro (30s) : "Je vais démontrer l'API via Swagger UI"
2. ✅ Health (1 min) : Montrer que tout fonctionne
3. ✅ Auth (3 min) : 401 → Login → 200
4. ✅ Stats (1 min) : Données temps réel
5. ✅ Recherche (5 min) : Filtres + cache Redis
6. ✅ Détail (2 min) : Log complet avec géolocalisation
7. ✅ Files (2 min) : Tracking uploads
8. ✅ Errors (3 min) : Validation et codes HTTP
9. ✅ Schémas (2 min) : Documentation OpenAPI
10. ✅ Conclusion (1 min) : Résumé des points clés

**Durée totale** : 15-20 minutes

### Conseils:

- 🗣️ Parler clairement et pas trop vite
- 👁️ Montrer l'écran au prof pendant la démo
- ⏸️ Faire des pauses pour questions
- 📱 Avoir le dashboard ouvert dans un autre onglet
- 📋 Imprimer ce guide comme aide-mémoire

---

## ✅ Checklist Pré-Démo

Avant de commencer la présentation, vérifier:

- [ ] Tous les services Docker sont UP (healthy)
- [ ] Swagger UI accessible : http://localhost:8000/api/docs
- [ ] Dashboard accessible : http://localhost:8000/dashboard
- [ ] Login fonctionne : admin / Admin@2024
- [ ] Il y a des données dans Elasticsearch (4396+ logs)
- [ ] Browser en plein écran
- [ ] Zoom navigateur à 100% ou 110%
- [ ] Fermer onglets inutiles
- [ ] Avoir ce guide ouvert sur un autre écran/téléphone

---

**Bonne chance pour ta démonstration! 🎓🚀**

**Repository**: https://github.com/JaouharAissa/Mini-Projet-ELK  
**Documentation**: docs/SPRINT2_COMPLETE.md + docs/SPRINT3_COMPLETE.md
