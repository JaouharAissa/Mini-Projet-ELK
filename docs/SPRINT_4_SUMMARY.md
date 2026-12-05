# Sprint 4 - Dashboard Kibana - Résumé

**Étudiant** : Jaouhar Aissa  
**Date de réalisation** : 5 décembre 2024  
**Durée** : ~1 heure  
**Statut** : ✅ Complété

---

## 🎯 Objectif

Créer un dashboard Kibana complet pour visualiser et monitorer les logs de sécurité, avec 3 visualisations interactives et un export réutilisable.

---

## 📊 Livrables

### 1. Data View Kibana
- **Nom** : `logs-security`
- **Index pattern** : `logs-security-*`
- **Timestamp field** : `@timestamp`
- **Statut** : ✅ Configuré (pré-existant)

### 2. Visualisations Créées

#### Visualisation 1 : Security Logs Timeline
- **Type** : Area chart (graphique en aires)
- **Description** : Timeline showing security log events over time by severity level
- **Configuration** :
  - **Horizontal axis** : `@timestamp` (Date Histogram)
  - **Vertical axis** : Count of records
  - **Breakdown** : Top 3 values of `level` (INFO, WARN, DEBUG, ERROR)
  - **Couleurs** : Palette Amsterdam color blind (accessible)
- **Utilité** : Visualiser les tendances temporelles et identifier les pics d'activité par niveau de sévérité

#### Visualisation 2 : Top 10 Source IPs
- **Type** : Bar horizontal (barres horizontales)
- **Description** : Most active source IP addresses by log count
- **Configuration** :
  - **Rows** : Top 10 values of `src_ip` (Terms aggregation)
  - **Order by** : Count (Descending)
  - **Metrics** : Count of records
- **Utilité** : Identifier les IPs les plus actives pour détecter des comportements anormaux ou des attaques

#### Visualisation 3 : Log Level Distribution
- **Type** : Donut chart (graphique en anneau)
- **Description** : Pie chart showing the distribution of security logs by severity level (ERROR, WARN, INFO, DEBUG)
- **Configuration** :
  - **Slice by** : Top 5 values of `level`
  - **Metrics** : Count of records
  - **Display** : Percentage
- **Utilité** : Vue d'ensemble de la répartition des logs par niveau de gravité

### 3. Dashboard "Security Logs Overview"
- **Description** : Comprehensive dashboard for monitoring security logs, displaying timeline trends, top source IPs, and log level distribution
- **Layout** :
  - **Timeline** : Pleine largeur en haut (position 0)
  - **Top 10 IPs** : Colonne complète au milieu
  - **Log Level Distribution** : Pleine largeur en bas
- **Configuration** :
  - **Time range** : Last 30 days (stored with dashboard)
  - **Auto-refresh** : 60 seconds (1 minute)
  - **Options** : Use margins, Sync colors OFF, Sync cursor ON, Sync tooltips OFF
- **Interactivité** :
  - Clic sur un élément → filtre tout le dashboard
  - Time picker pour ajuster la période
  - Refresh automatique pour monitoring en temps réel

### 4. Export NDJSON
- **Fichier** : `elk/kibana/dashboards/security-logs-dashboard.ndjson`
- **Taille** : 9.9 KB
- **Contenu** :
  - 1 Data View (index-pattern)
  - 3 Visualisations (lens)
  - 1 Dashboard avec références
  - Métadonnées d'export
- **Utilisation** : Import dans une autre instance Kibana via Stack Management → Saved Objects → Import

---

## 🔧 Configuration Technique

### Objets Kibana Exportés

```
security-logs-dashboard.ndjson (5 objets)
├── index-pattern: logs-security (id: 2ea7f113-9eb2-4017-82d8-046cb673c641)
├── lens: Security Logs Timeline (id: b591246e-c367-48ae-a566-28262aec4e83)
├── lens: Log Level Distribution (id: 5a4cfa16-f146-4509-b960-1a6f7bc92827)
├── lens: Top 10 Source IPs (id: 31c7c216-ddb6-4093-8bea-bee6903fd3b7)
└── dashboard: Security Logs Overview (id: 97787673-c534-4d80-a83e-1ea06c4fa9ed)
```

### Champs Utilisés

- `@timestamp` (date) : Horodatage des logs
- `level` (keyword) : Niveau de sévérité (ERROR, WARN, INFO, DEBUG)
- `src_ip` (ip) : Adresse IP source
- `___records___` (count) : Comptage des documents

### Kibana Version

- **Version cible** : 8.8.0+
- **Type migrations** : 8.9.0 (lens), 8.0.0 (index-pattern)
- **Compatibilité** : Elasticsearch 8.x, Kibana 8.x

---

## 📂 Structure des Fichiers

```
Mini-Projet-ELK/
├── elk/
│   └── kibana/
│       └── dashboards/
│           ├── README.md                          # Documentation des dashboards
│           └── security-logs-dashboard.ndjson     # Dashboard exporté ✅
│
└── docs/
    ├── KIBANA_DASHBOARD_GUIDE.md                  # Guide détaillé étape par étape
    ├── SPRINT_4_CHECKLIST.md                      # Checklist avec vérifications
    └── SPRINT_4_SUMMARY.md                        # Ce fichier
```

---

## ✅ Tests et Validation

### Tests Réalisés

1. **Data View** :
   - ✅ Affichage correct des champs (36 fields)
   - ✅ Timestamp field `@timestamp` reconnu
   - ✅ Mapping correct (date, keyword, ip)

2. **Visualisation Timeline** :
   - ✅ Graphique affiché avec données (INFO, WARN, DEBUG visibles)
   - ✅ Couleurs distinctes par niveau
   - ✅ Axe temporel correct

3. **Visualisation Top 10 IPs** :
   - ✅ Top 10 IPs affichées avec compteurs
   - ✅ Tri décroissant par count
   - ✅ Format IP reconnu

4. **Visualisation Log Level Distribution** :
   - ✅ Donut chart affiché
   - ✅ Pourcentages calculés
   - ✅ Top 5 niveaux affichés

5. **Dashboard** :
   - ✅ 3 panels correctement positionnés
   - ✅ Time range sauvegardé (Last 30 days)
   - ✅ Auto-refresh configuré (60s)
   - ✅ Interactivité fonctionnelle (filtres croisés)

6. **Export** :
   - ✅ Fichier NDJSON généré (9.9 KB)
   - ✅ 5 objets inclus (data view + 3 viz + dashboard)
   - ✅ Références correctement exportées
   - ✅ Fichier placé dans `elk/kibana/dashboards/`

### Métriques

- **Logs disponibles** : 4626 documents dans `logs-security-*`
- **Time range** : 30 derniers jours
- **Latency dashboard** : < 1 seconde (chargement)
- **Refresh interval** : 60 secondes

---

## 🎓 Démonstration pour le Professeur

### Scénario de Démo (5 minutes)

1. **Ouvrir Kibana** : http://localhost:5601
2. **Naviguer vers Dashboard** : Analytics → Dashboard → Security Logs Overview
3. **Montrer les 3 visualisations** :
   - Timeline : "Voici l'évolution temporelle des logs, colorés par niveau de sévérité"
   - Top IPs : "Les 10 adresses IP les plus actives"
   - Distribution : "La répartition des logs par niveau (INFO majoritaire)"
4. **Démontrer l'interactivité** :
   - Cliquer sur "ERROR" dans la timeline → tout le dashboard se filtre
   - Ajuster le time range → "Last 7 days"
   - Montrer l'auto-refresh → "Se met à jour automatiquement"
5. **Montrer l'export** :
   - Stack Management → Saved Objects
   - Chercher "Security Logs Overview"
   - Montrer le fichier NDJSON dans le projet

### Points Clés à Souligner

- ✅ **Visualisations adaptées** : Timeline pour tendances, Bar pour top N, Donut pour distribution
- ✅ **Interactivité** : Filtres croisés entre visualisations
- ✅ **Configuration professionnelle** : Time range, auto-refresh, couleurs accessibles
- ✅ **Réutilisabilité** : Export NDJSON importable dans une autre instance
- ✅ **Documentation complète** : Guide, checklist, README

---

## 🚀 Utilisation du Dashboard

### Accès Direct

```bash
# Démarrer les services
docker compose up -d

# Ouvrir Kibana
http://localhost:5601

# Naviguer vers le dashboard
Analytics → Dashboard → Security Logs Overview
```

### Import dans une Autre Instance

```bash
# Dans Kibana
1. Stack Management → Saved Objects
2. Import
3. Sélectionner: elk/kibana/dashboards/security-logs-dashboard.ndjson
4. Options: Check for existing objects
5. Import
```

### Personnalisation

**Pour modifier le dashboard** :
1. Ouvrir le dashboard
2. Cliquer sur "Edit"
3. Modifier visualisations, layout, ou filtres
4. "Save" pour enregistrer les changements

**Pour ajouter une visualisation** :
1. Dans le dashboard en mode Edit
2. "Add from library" ou "Create visualization"
3. Configurer et sauvegarder

**Pour exporter à nouveau** :
1. Stack Management → Saved Objects
2. Sélectionner le dashboard
3. Export (avec "Include related objects")

---

## 📚 Documentation Associée

- **Guide complet** : `docs/KIBANA_DASHBOARD_GUIDE.md` (40+ pages avec captures d'écran attendues)
- **Checklist** : `docs/SPRINT_4_CHECKLIST.md` (procédure pas-à-pas avec vérifications)
- **README dashboards** : `elk/kibana/dashboards/README.md` (documentation du fichier exporté)
- **README principal** : `README.md` (mis à jour avec Sprint 4 ✅)

---

## 🎯 Critères de Réussite - Validation

| Critère | Statut | Détails |
|---------|--------|---------|
| Data View configuré | ✅ | `logs-security-*` avec `@timestamp` |
| 3 visualisations créées | ✅ | Timeline, Top IPs, Distribution |
| Dashboard fonctionnel | ✅ | 3 panels, interactivité, auto-refresh |
| Export NDJSON complet | ✅ | 5 objets, 9.9 KB, dans `elk/kibana/dashboards/` |
| Documentation complète | ✅ | Guide, checklist, README |
| Tests validés | ✅ | Visualisations affichent les données |
| Time range configuré | ✅ | Last 30 days (stored) |
| Auto-refresh activé | ✅ | 60 secondes |

**Résultat** : 8/8 critères validés ✅

---

## 🔄 Prochaines Étapes (Sprint 5)

### Options Proposées

**Option 1 - Alerting et Notifications** :
- Créer des règles d'alertes dans Kibana (Watcher ou Alerting)
- Configurer notifications email
- Dashboard des alertes actives

**Option 2 - Amélioration des Dashboards** :
- Dashboard géographique avec carte monde
- Dashboard de performance (latence, throughput)
- Dashboard d'authentification (tentatives échouées, blocages)

**Option 3 - Observabilité Avancée** :
- Intégration Prometheus + Grafana
- Métriques applicatives (latency, error rate)
- Traces distribuées avec APM

**Option 4 - Sécurité Renforcée** :
- Activation de l'authentification Elasticsearch/Kibana
- HTTPS avec certificats SSL
- Role-based access control (RBAC)

---

## 📞 Contact et Support

**Étudiant** : Jaouhar Aissa  
**Encadrant** : M. Mohamed Najeh Issaoui  
**Établissement** : IT Business School  
**Projet** : Mini-Projet-ELK (Scénario C - Sécurité)  
**GitHub** : https://github.com/JaouharAissa/Mini-Projet-ELK

---

## 📝 Notes Techniques

### Particularités de l'Implémentation

1. **Champ `level` sans `.keyword`** : Le champ est directement de type keyword dans le mapping
2. **Layout vertical** : Les 3 visualisations sont empilées verticalement (full width) au lieu d'un layout 1+2
3. **Top 3 au lieu de Top 10** : Timeline montre top 3 niveaux (suffisant pour ERROR, WARN, INFO)
4. **Donut au lieu de Pie** : Plus moderne et lisible pour les pourcentages
5. **Auto-refresh 60s** : Équilibre entre fraîcheur des données et charge système

### Limitations Connues

- **Pas de carte géographique** : Nécessiterait un champ `location` (geo_point) dans les logs
- **Pas de filtres sauvegardés** : Utilisateur doit appliquer les filtres manuellement
- **Pas de description des axes** : Titres par défaut (Count of records, @timestamp)

### Améliorations Futures

- Ajouter une visualisation "Events by Service" (bar chart)
- Créer un dashboard de synthèse avec KPIs (metric visualizations)
- Configurer des alertes sur seuils (ex: >100 ERROR en 5 min)
- Exporter des rapports PDF planifiés (Kibana Reporting)

---

**Date de finalisation** : 5 décembre 2024  
**Version** : 1.0  
**Sprint** : 4 (Dashboard Kibana) ✅ COMPLET
