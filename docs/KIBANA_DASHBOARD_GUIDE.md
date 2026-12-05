# 📊 Guide de Création du Dashboard Kibana

**Sprint 4 - Option 1**  
**Objectif**: Créer un dashboard "Security Logs Overview" avec 3 visualisations

---

## 🎯 Visualisations à Créer

1. **Timeline** - Évolution temporelle des logs par niveau de gravité
2. **Top 10 IP Sources** - Les adresses IP les plus actives
3. **Distribution Géographique** - Carte mondiale des logs

---

## 📋 Étape 1: Accéder à Kibana

1. **Ouvrir le navigateur**
2. **Aller sur**: http://localhost:5601
3. **Attendre** que Kibana charge (première fois peut prendre 1-2 min)

---

## 🗂️ Étape 2: Créer le Data View

### 2.1 Ouvrir le Menu
- Cliquer sur ☰ (menu hamburger en haut à gauche)
- Aller dans **Management** → **Stack Management**

### 2.2 Créer Data View
1. Dans le menu gauche, cliquer **Data Views**
2. Cliquer **Create data view**
3. Remplir:
   - **Name**: `Security Logs`
   - **Index pattern**: `logs-security-*`
   - **Timestamp field**: `@timestamp`
4. Cliquer **Save data view to Kibana**

✅ **Data View créé!**

---

## 📊 Étape 3: Créer les Visualisations

### Visualisation 1: Timeline (Évolution Temporelle)

#### 3.1 Créer la Visualisation
1. Menu ☰ → **Analytics** → **Visualize Library**
2. Cliquer **Create visualization**
3. Choisir **Area** ou **Line**
4. Sélectionner le Data View: **Security Logs**

#### 3.2 Configurer les Axes
**Axe Horizontal (X-axis):**
- Cliquer **Add field**
- Choisir `@timestamp`
- **Interval**: Auto (ou 30 minutes)

**Axe Vertical (Y-axis):**
- Metric: **Count**

**Breakdown (Répartition par niveau):**
- Cliquer **Add field** dans la section **Break down by**
- Choisir `level.keyword`
- **Number of values**: 5 (DEBUG, INFO, WARNING, ERROR, CRITICAL)

#### 3.3 Personnaliser
- **Title**: "Evolution temporelle des logs par niveau"
- **Colors**: 
  - ERROR/CRITICAL: Rouge
  - WARNING: Orange
  - INFO: Bleu
  - DEBUG: Gris

#### 3.4 Sauvegarder
1. Cliquer **Save** (en haut à droite)
2. **Title**: `Timeline - Logs par Niveau`
3. Cliquer **Save and return**

✅ **Visualisation 1 créée!**

---

### Visualisation 2: Top 10 IP Sources

#### 3.5 Créer la Visualisation
1. Menu ☰ → **Analytics** → **Visualize Library**
2. Cliquer **Create visualization**
3. Choisir **Bar vertical** ou **Table**
4. Sélectionner le Data View: **Security Logs**

#### 3.6 Configurer
**Axe Horizontal (X-axis) ou Rows:**
- Cliquer **Add field**
- Choisir `src_ip.keyword`
- **Number of values**: 10
- **Order by**: Count (Descending)

**Axe Vertical (Y-axis) ou Metric:**
- Metric: **Count**

#### 3.7 Personnaliser
- **Title**: "Top 10 Adresses IP Sources"
- **Labels**: Afficher le nombre à côté de chaque barre

#### 3.8 Sauvegarder
1. Cliquer **Save**
2. **Title**: `Top 10 IP Sources`
3. Cliquer **Save and return**

✅ **Visualisation 2 créée!**

---

### Visualisation 3: Distribution Géographique

#### 3.9 Créer la Visualisation
1. Menu ☰ → **Analytics** → **Visualize Library**
2. Cliquer **Create visualization**
3. Choisir **Maps**
4. Sélectionner le Data View: **Security Logs**

#### 3.10 Configurer la Carte
1. Cliquer **Add layer**
2. Choisir **Choropleth** ou **Documents**
3. **Data View**: Security Logs
4. **Geospatial field**: `location` (si disponible)
   - Si pas de champ location, utiliser **Heatmap by country**

**Alternative si pas de geo_point:**
1. Utiliser **Aggregation based**
2. Field: `src_ip.keyword`
3. Kibana va essayer de géolocaliser automatiquement

#### 3.11 Personnaliser
- **Title**: "Distribution géographique des logs"
- **Zoom**: Niveau mondial
- **Colors**: Heat map (bleu → rouge selon volume)

#### 3.12 Sauvegarder
1. Cliquer **Save**
2. **Title**: `Carte Géographique - Sources`
3. Cliquer **Save and return**

✅ **Visualisation 3 créée!**

---

## 📈 Étape 4: Créer le Dashboard

### 4.1 Accéder aux Dashboards
1. Menu ☰ → **Analytics** → **Dashboard**
2. Cliquer **Create dashboard**

### 4.2 Ajouter les Visualisations
1. Cliquer **Add panel** (en haut)
2. Cliquer **Add from library**
3. Sélectionner les 3 visualisations créées:
   - Timeline - Logs par Niveau
   - Top 10 IP Sources
   - Carte Géographique - Sources

### 4.3 Organiser le Dashboard
**Layout recommandé:**
```
┌─────────────────────────────────────────────┐
│                                             │
│        Timeline - Logs par Niveau           │
│            (toute la largeur)               │
│                                             │
├──────────────────────┬──────────────────────┤
│                      │                      │
│  Top 10 IP Sources   │  Carte Géographique  │
│    (moitié gauche)   │   (moitié droite)    │
│                      │                      │
└──────────────────────┴──────────────────────┘
```

**Pour redimensionner:**
- Glisser les coins des panels
- Déplacer les panels en glissant depuis le titre

### 4.4 Ajouter un Titre et Description
1. Cliquer **Settings** (engrenage en haut)
2. **Dashboard title**: `Security Logs Overview`
3. **Description**: 
   ```
   Dashboard de monitoring des logs de sécurité
   - Évolution temporelle par niveau de gravité
   - Top 10 des IP sources les plus actives
   - Distribution géographique mondiale
   ```

### 4.5 Configurer le Time Range
1. En haut à droite, cliquer sur le calendrier
2. Choisir **Last 30 days** ou **Last 7 days**
3. Activer **Auto-refresh** : 1 minute

### 4.6 Sauvegarder le Dashboard
1. Cliquer **Save** (en haut)
2. **Title**: `Security Logs Overview`
3. ✅ **Store time with dashboard**: Coché
4. Cliquer **Save**

✅ **Dashboard créé!**

---

## 💾 Étape 5: Exporter le Dashboard

### 5.1 Accéder à Stack Management
1. Menu ☰ → **Management** → **Stack Management**
2. Cliquer **Saved Objects**

### 5.2 Exporter
1. Dans la barre de recherche, taper: `Security Logs Overview`
2. **Cocher** le dashboard
3. **Cocher aussi** les 3 visualisations liées
4. Cliquer **Export** (en haut)
5. ✅ **Include related objects**: Coché
6. Cliquer **Export**
7. Le fichier `.ndjson` est téléchargé

### 5.3 Placer le Fichier dans le Projet
1. Renommer le fichier: `security-logs-dashboard.ndjson`
2. Déplacer dans: `elk/kibana/dashboards/security-logs-dashboard.ndjson`

```bash
# Créer le dossier si nécessaire
mkdir -p elk/kibana/dashboards

# Déplacer le fichier téléchargé
mv ~/Downloads/export.ndjson elk/kibana/dashboards/security-logs-dashboard.ndjson
```

✅ **Dashboard exporté!**

---

## ✅ Vérification Finale

### Checklist:
- [ ] Data View `Security Logs` créé
- [ ] Visualisation 1: Timeline par niveau ✅
- [ ] Visualisation 2: Top 10 IP ✅
- [ ] Visualisation 3: Carte géographique ✅
- [ ] Dashboard `Security Logs Overview` créé ✅
- [ ] Dashboard organisé et configuré ✅
- [ ] Fichier .ndjson exporté ✅
- [ ] Fichier placé dans `elk/kibana/dashboards/` ✅

---

## 🎁 Bonus: Screenshots pour le Rapport

Prendre des captures d'écran:

1. **Dashboard complet**: Vue d'ensemble avec les 3 panels
2. **Timeline**: Zoom sur la visualisation 1
3. **Top 10 IP**: Zoom sur la visualisation 2
4. **Carte**: Zoom sur la visualisation 3

Placer dans: `docs/screenshots/kibana/`

---

## 🚀 Résultat Attendu

À la fin, tu auras:

```
elk/kibana/dashboards/
└── security-logs-dashboard.ndjson    (Export Kibana)

docs/screenshots/kibana/
├── dashboard-overview.png
├── timeline-visualization.png
├── top-ip-visualization.png
└── map-visualization.png
```

---

## 📝 Pour le Rapport Sprint 4

**Accomplissements:**
- ✅ Data View créé pour index `logs-security-*`
- ✅ 3 visualisations créées et configurées
- ✅ Dashboard "Security Logs Overview" opérationnel
- ✅ Export .ndjson versionnée dans le projet
- ✅ Auto-refresh configuré (1 min)
- ✅ Time range par défaut: 30 jours

**Technologies utilisées:**
- Kibana 8.13.4
- Lens (visualisation engine)
- NDJSON export format
- Elasticsearch aggregations (terms, date_histogram, geo_point)

**Métriques:**
- 4626 logs indexés dans Elasticsearch
- 3 visualisations interactives
- 1 dashboard responsive
- Refresh automatique toutes les 60 secondes

---

## 🎓 Démonstration pour le Prof

1. **Ouvrir Kibana**: http://localhost:5601
2. **Naviguer**: Menu → Dashboards → "Security Logs Overview"
3. **Montrer**:
   - Timeline: Évolution des logs ERROR/WARNING/INFO
   - Top 10: Les IP les plus actives
   - Carte: Distribution mondiale
4. **Interagir**:
   - Changer le time range (last 7 days → last 24 hours)
   - Cliquer sur une barre du Top 10 → filtre automatique
   - Zoomer sur la carte
5. **Export**: Montrer le fichier .ndjson dans le projet

**Message clé**: "Dashboard interactif et temps réel pour monitoring de sécurité"

---

**🎉 Sprint 4 Option 1 - TERMINÉ!**
