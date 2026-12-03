# Collection Postman - Mini-Projet-ELK

Cette collection Postman contient tous les endpoints de l'API avec des tests automatisés.

## 📥 Import dans Postman

1. **Ouvrir Postman**
2. **Import** → **File** → Sélectionner `Mini-Projet-ELK.postman_collection.json`
3. La collection apparaît dans la sidebar gauche

## 🔧 Configuration

### Variable d'Environnement

La collection utilise la variable `{{base_url}}` (défaut : `http://localhost:8000`).

Pour modifier :
1. **Collections** → `Mini-Projet-ELK API` → **Variables**
2. Changer `base_url` si nécessaire

Ou créer un environnement Postman :
```json
{
  "base_url": "http://localhost:8000"
}
```

## 📋 Structure de la Collection

### 1. Health (1 requête)
- **Check System Health** : Vérifie l'état d'ES, MongoDB, Redis

### 2. Upload (3 requêtes)
- **Upload CSV File** : Upload un fichier CSV
- **Preview CSV File** : Prévisualise sans ingestion
- **Upload Invalid Extension** : Test cas d'erreur 400

### 3. Search (4 requêtes)
- **Search All Logs** : Recherche sans filtres
- **Search ERROR Logs** : Filtre par niveau
- **Search with Text Query** : Recherche textuelle
- **Search with Date Range** : Filtre par dates

### 4. API v1 (8 requêtes)
- **Get All Logs** : Liste paginée
- **Get Log by ID** : Détail d'un log
- **Get Log Invalid ID (404)** : Test cas d'erreur
- **Get Logs Invalid Level (400)** : Test validation
- **Get Files** : Liste des fichiers
- **Get Files Ingested** : Filtre par statut
- **Get Stats** : Statistiques globales
- **Get Searches History** : Historique recherches

**Total** : 16 requêtes avec tests automatisés

## 🧪 Tests Automatisés

Chaque requête inclut des tests automatiques :

```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Response has expected fields", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData).to.have.property('total');
});
```

### Lancer les Tests

**Méthode 1** : Manuellement
1. Sélectionner une requête
2. Cliquer **Send**
3. Voir les résultats dans l'onglet **Test Results**

**Méthode 2** : Collection Runner
1. **Collections** → `Mini-Projet-ELK API` → **Run**
2. Sélectionner toutes les requêtes
3. **Run Mini-Projet-ELK API**
4. Voir le rapport complet

## 📤 Upload de Fichiers

Pour tester les endpoints d'upload :

1. **Upload CSV File** ou **Preview CSV File**
2. Dans **Body** → **form-data** → **file**
3. Cliquer sur **Select Files**
4. Choisir un fichier CSV/JSON/TXT
5. **Send**

**Exemple de fichier CSV** :
```csv
timestamp,level,service,event_type,src_ip,username,message
2024-12-03T10:00:00Z,INFO,auth,login_success,192.168.1.100,alice,Login successful
2024-12-03T10:00:01Z,ERROR,api,request_failed,192.168.1.101,bob,Internal error
```

## ✅ Cas de Test Couverts

| Endpoint | Cas Testé | Code Attendu |
|----------|-----------|--------------|
| /health | Services OK | 200 |
| /upload | Upload CSV | 201 |
| /upload | Extension invalide | 400 |
| /api/v1/logs | Liste paginée | 200 |
| /api/v1/logs/{id} | ID valide | 200 |
| /api/v1/logs/{id} | ID invalide | 404 |
| /api/v1/logs?level=FOO | Paramètre invalide | 400 |
| /api/v1/files | Liste fichiers | 200 |
| /api/v1/stats | Statistiques | 200 |
| /search | Recherche simple | 200 |
| /search?level=ERROR | Filtre niveau | 200 |
| /search?q=login | Recherche texte | 200 |

## 🔄 Workflow de Test Complet

1. **Check Health** → Vérifier que tous les services sont up
2. **Get Stats** → Noter le nombre actuel de logs
3. **Upload CSV File** → Uploader un fichier
4. **Wait 5s** → Attendre l'ingestion
5. **Get Stats** → Vérifier l'incrémentation
6. **Search All Logs** → Vérifier les nouveaux logs
7. **Get Files** → Vérifier le fichier uploadé

## 📊 Résultats Attendus

Avec tous les services en santé :
- **13/16 requêtes** devraient retourner 200/201
- **3/16 requêtes** testent les erreurs (400, 404)
- **100% des tests** devraient passer ✅

## 🐛 Dépannage

### Erreur 503 sur tous les endpoints
**Cause** : Services backend (ES, MongoDB, Redis) non accessibles  
**Solution** :
```bash
docker compose ps
curl http://localhost:8000/health
```

### Erreur ECONNREFUSED
**Cause** : Webapp non démarrée ou wrong URL  
**Solution** : Vérifier `base_url` = `http://localhost:8000`

### Upload échoue (timeout)
**Cause** : Fichier trop volumineux ou format invalide  
**Solution** : Tester avec un petit fichier CSV (<1 Mo)

## 📚 Documentation Complémentaire

- **Swagger UI** : http://localhost:8000/api/docs
- **OpenAPI Spec** : `docs/openapi.yaml`
- **README Projet** : `README.md`

---

**Créé le** : 3 décembre 2024  
**Version** : 1.0.0  
**Compatible avec** : Postman Desktop/Web, Newman (CLI)
