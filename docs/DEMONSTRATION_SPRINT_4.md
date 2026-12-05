# Guide de Démonstration - Sprint 4 : Dashboard Kibana

**Pour** : M. Mohamed Najeh Issaoui  
**Étudiant** : Jaouhar Aissa  
**Date** : 5 décembre 2024  
**Durée de démo** : 5-7 minutes  
**Projet** : Mini-Projet-ELK (Scénario C - Sécurité)

---

## 🎯 Objectif de la Démonstration

Montrer un dashboard Kibana professionnel et interactif permettant de monitorer les logs de sécurité en temps réel, avec 3 visualisations complémentaires et un export réutilisable.

---

## 📋 Préparation (Avant la Démo)

### 1. Vérifier que les services sont démarrés

```bash
cd ~/projects/Mini-Projet-ELK
docker compose ps
```

**Attendu** : Tous les services `Up` et `healthy`

Si nécessaire :
```bash
docker compose up -d
```

### 2. Vérifier les données

```bash
curl http://localhost:9200/logs-security-*/_count
```

**Attendu** : `{"count": 4626, ...}`

### 3. Ouvrir les onglets nécessaires

- **Onglet 1** : http://localhost:5601 (Kibana - Dashboard)
- **Onglet 2** : http://localhost:8000 (Application Web)
- **Onglet 3** : https://github.com/JaouharAissa/Mini-Projet-ELK (GitHub)

---

## 🎬 Script de Démonstration

### Introduction (30 secondes)

> "Bonjour M. Issaoui. Aujourd'hui, je vais vous présenter le Sprint 4 de mon projet ELK : un dashboard Kibana complet pour monitorer les logs de sécurité. J'ai créé 3 visualisations interactives qui permettent d'analyser les tendances, identifier les IPs suspectes, et visualiser la répartition des logs par niveau de gravité."

---

### Partie 1 : Accès au Dashboard (1 minute)

**Action** : Ouvrir http://localhost:5601

1. **Naviguer vers le dashboard**
   - Menu (☰) en haut à gauche
   - Cliquer sur **Analytics** → **Dashboard**
   - Cliquer sur **"Security Logs Overview"**

**Commentaire** :
> "Voici le dashboard principal. Il contient 3 visualisations que j'ai créées spécifiquement pour ce projet."

---

### Partie 2 : Présentation des Visualisations (2 minutes)

#### Visualisation 1 : Security Logs Timeline (en haut)

**Pointer le graphique en aires colorées**

**Commentaire** :
> "La première visualisation montre l'évolution temporelle des logs sur les 30 derniers jours. Chaque couleur représente un niveau de sévérité :
> - Bleu : INFO (logs d'information)
> - Orange : WARN (avertissements)  
> - Rouge : ERROR (erreurs)
> - Violet : DEBUG (logs de débogage)
> 
> On voit ici que les logs INFO sont majoritaires, ce qui est normal pour un système sain. Les pics d'activité sont visibles et on peut identifier rapidement les périodes avec plus d'erreurs."

**Action** : Survoler le graphique pour montrer les tooltips avec les compteurs

---

#### Visualisation 2 : Top 10 Source IPs (au milieu)

**Pointer le graphique en barres horizontales**

**Commentaire** :
> "La deuxième visualisation affiche les 10 adresses IP sources les plus actives. C'est crucial pour la sécurité car cela permet de détecter :
> - Des comportements anormaux (une IP avec beaucoup trop de requêtes)
> - Des potentielles attaques (brute force, scan de ports)
> - Les utilisateurs ou services les plus actifs
> 
> Ici, on voit par exemple que l'IP 192.168.1.100 a généré plus de 800 logs, ce qui pourrait nécessiter une investigation."

**Action** : Survoler les barres pour montrer les compteurs exacts

---

#### Visualisation 3 : Log Level Distribution (en bas)

**Pointer le graphique en anneau (donut)**

**Commentaire** :
> "Enfin, ce donut chart montre la répartition globale des logs par niveau de sévérité, en pourcentage. C'est un indicateur de santé du système :
> - Si ERROR représente plus de 10%, il y a un problème
> - Si DEBUG est trop élevé en production, il faut optimiser le logging
> - Ici, on voit que INFO représente environ 60%, ce qui est sain
> 
> Cette vue d'ensemble permet de monitorer la qualité générale des logs."

**Action** : Survoler les segments pour montrer les pourcentages

---

### Partie 3 : Interactivité et Configuration (1.5 minutes)

#### Démonstration de l'interactivité

**Action 1** : Cliquer sur "ERROR" dans la timeline

**Commentaire** :
> "Je vais maintenant vous montrer l'interactivité du dashboard. Si je clique sur 'ERROR' dans la timeline..."

**Observer** : Toutes les visualisations se mettent à jour pour afficher uniquement les logs ERROR

**Commentaire** :
> "... tout le dashboard se filtre automatiquement. On voit maintenant uniquement les erreurs, les IPs qui génèrent des erreurs, et la distribution devient 100% ERROR. C'est très puissant pour investiguer un type de log spécifique."

**Action 2** : Supprimer le filtre (cliquer sur la croix du filtre en haut)

---

#### Ajustement du Time Range

**Action** : Cliquer sur "Last 30 days" en haut à droite

**Commentaire** :
> "Le dashboard est configuré sur les 30 derniers jours, mais je peux ajuster la période. Par exemple, je peux choisir 'Last 7 days' pour une vue plus récente, ou 'Last 90 days' pour une analyse sur le long terme."

**Action** : Sélectionner "Last 7 days" puis revenir à "Last 30 days"

---

#### Auto-refresh

**Action** : Pointer l'icône de refresh en haut à droite

**Commentaire** :
> "J'ai également configuré un auto-refresh d'1 minute. Cela signifie que le dashboard se met à jour automatiquement toutes les 60 secondes, ce qui est idéal pour du monitoring en temps réel. On peut laisser ce dashboard affiché sur un écran de supervision."

---

### Partie 4 : Export et Réutilisabilité (1 minute)

**Action** : Naviguer vers Stack Management → Saved Objects

**Commentaire** :
> "Un point important : j'ai exporté tout ce dashboard dans un fichier NDJSON. Cela permet de :
> - Versionner le dashboard avec Git
> - L'importer dans une autre instance Kibana (par exemple, en production)
> - Le partager avec d'autres équipes
> - Le restaurer en cas de problème"

**Action** : Chercher "Security Logs Overview" et montrer l'export

**Montrer** : Le fichier dans l'explorateur (`elk/kibana/dashboards/security-logs-dashboard.ndjson`)

**Commentaire** :
> "Le fichier fait 9.9 Ko et contient le dashboard complet avec les 3 visualisations et la data view. Il est prêt à être importé sur n'importe quelle instance Kibana compatible."

---

### Partie 5 : Documentation et GitHub (1 minute)

**Action** : Ouvrir GitHub (https://github.com/JaouharAissa/Mini-Projet-ELK)

**Commentaire** :
> "Tout est documenté et versionné sur GitHub. Le Sprint 4 est marqué avec le tag `sprint-4` et la version `v1.1.0`."

**Montrer** :
1. **Commits** : Le dernier commit "feat(sprint-4): Complete Kibana dashboard with 3 visualizations"
2. **Tags** : sprint-4, v1.1.0
3. **Fichiers** :
   - `elk/kibana/dashboards/security-logs-dashboard.ndjson` (le dashboard exporté)
   - `docs/KIBANA_DASHBOARD_GUIDE.md` (guide complet 40+ pages)
   - `docs/SPRINT_4_CHECKLIST.md` (checklist étape par étape)
   - `docs/SPRINT_4_SUMMARY.md` (résumé technique)

**Commentaire** :
> "J'ai créé une documentation complète avec :
> - Un guide détaillé de 40 pages pour recréer le dashboard
> - Une checklist pas-à-pas avec vérifications
> - Un résumé technique avec les métriques de validation
> - Le README principal mis à jour avec le statut Sprint 4 ✅"

---

### Conclusion (30 secondes)

**Résumé** :
> "En résumé, pour ce Sprint 4, j'ai livré :
> - ✅ 3 visualisations Kibana professionnelles
> - ✅ 1 dashboard interactif avec auto-refresh
> - ✅ Export NDJSON réutilisable (9.9 Ko, 5 objets)
> - ✅ Documentation complète (guide, checklist, résumé)
> - ✅ Code versionné sur GitHub avec tags
> 
> Le dashboard est opérationnel sur les 4626 logs actuellement en base, et il est prêt pour du monitoring en temps réel."

**Question** :
> "Avez-vous des questions sur le dashboard ou sur l'implémentation ?"

---

## 🎯 Points Clés à Mettre en Avant

### Compétences Techniques Démontrées

✅ **Kibana Lens** : Maîtrise de l'éditeur de visualisations moderne  
✅ **Data Views** : Configuration correcte de l'index pattern et du timestamp field  
✅ **Visualisations adaptées** :
  - Area chart pour tendances temporelles
  - Bar chart pour top N (IPs)
  - Donut chart pour distributions (%)
✅ **Interactivité** : Filtres croisés entre visualisations  
✅ **Configuration professionnelle** : Time range, auto-refresh, couleurs accessibles  
✅ **Export/Import** : Workflow complet avec NDJSON  
✅ **Documentation** : 3 documents techniques complets  
✅ **Versioning** : Git avec tags sémantiques  

### Choix Techniques Justifiés

1. **Area chart (Timeline)** : Visualise les tendances temporelles et permet de voir les empilements de niveaux
2. **Bar horizontal (Top IPs)** : Facilite la lecture des adresses IP (longues) et la comparaison des compteurs
3. **Donut chart (Distribution)** : Plus moderne qu'un pie chart, avec l'espace central pour afficher un total
4. **Auto-refresh 60s** : Équilibre entre fraîcheur des données et charge système
5. **Last 30 days** : Période suffisante pour détecter des tendances sans surcharger Elasticsearch

---

## 📊 Métriques de Validation

| Critère | Valeur | Statut |
|---------|--------|--------|
| Logs disponibles | 4626 documents | ✅ |
| Visualisations créées | 3 | ✅ |
| Dashboard fonctionnel | Oui | ✅ |
| Export NDJSON | 9.9 KB, 5 objets | ✅ |
| Auto-refresh | 60 secondes | ✅ |
| Time range | Last 30 days (stored) | ✅ |
| Documentation | 3 fichiers MD (guide, checklist, summary) | ✅ |
| Tests | Toutes visualisations affichent données | ✅ |
| Git tag | sprint-4, v1.1.0 | ✅ |
| GitHub push | Commit bfbcd16 | ✅ |

**Résultat** : 10/10 critères validés ✅

---

## ❓ Questions Probables du Professeur

### Q1 : "Pourquoi avoir choisi ces 3 visualisations ?"

**Réponse** :
> "J'ai choisi ces 3 visualisations car elles sont complémentaires et couvrent les besoins principaux de monitoring de logs :
> 1. **Timeline** : Pour détecter les tendances et les anomalies temporelles (pics d'erreurs)
> 2. **Top IPs** : Pour identifier les sources suspectes ou les plus actives (sécurité)
> 3. **Distribution** : Pour avoir une vue d'ensemble de la qualité des logs (santé système)
> 
> C'est une approche classique en observabilité : temps, top N, et répartition."

---

### Q2 : "Comment avez-vous géré le field 'level.keyword' ?"

**Réponse** :
> "Dans mon cas, le champ `level` est directement de type keyword dans le mapping Elasticsearch, donc je n'ai pas eu besoin d'utiliser `.keyword`. Kibana a automatiquement détecté le bon type et l'a utilisé pour l'agrégation. Si le champ avait été de type text avec un sous-champ keyword, j'aurais utilisé `level.keyword` pour éviter l'analyse textuelle."

---

### Q3 : "Le dashboard se met à jour automatiquement ?"

**Réponse** :
> "Oui, j'ai configuré un auto-refresh de 60 secondes. Toutes les minutes, Kibana ré-exécute les requêtes Elasticsearch et met à jour les visualisations. C'est idéal pour du monitoring en temps réel sans surcharger le système. On peut ajuster l'intervalle selon les besoins (5s pour du temps réel strict, 5min pour économiser les ressources)."

---

### Q4 : "Comment importer ce dashboard sur une autre instance ?"

**Réponse** :
> "C'est très simple :
> 1. Copier le fichier `security-logs-dashboard.ndjson`
> 2. Dans Kibana : Stack Management → Saved Objects → Import
> 3. Sélectionner le fichier NDJSON
> 4. Vérifier les options (check for existing objects)
> 5. Cliquer sur Import
> 
> Le dashboard apparaît immédiatement avec les 3 visualisations. Il faut juste que l'index pattern `logs-security-*` existe dans la cible, sinon Kibana le crée automatiquement."

---

### Q5 : "Quelle est la différence avec les dashboards du Sprint 3 ?"

**Réponse** :
> "Dans le Sprint 3, j'ai créé la data view `logs-security` mais sans visualisations ni dashboard. Le Sprint 4 complète le point B7 du Sprint 3 en ajoutant :
> - 3 visualisations Lens professionnelles
> - 1 dashboard interactif complet
> - L'export NDJSON pour réutilisation
> - Une documentation technique détaillée
> 
> C'est maintenant un dashboard production-ready, utilisable pour du monitoring quotidien."

---

### Q6 : "Pourquoi pas de carte géographique ?"

**Réponse** :
> "J'ai envisagé une carte géographique, mais mes logs actuels n'ont pas de champ `location` de type `geo_point`. Pour ajouter une carte, il faudrait :
> 1. Enrichir le pipeline Logstash avec le filtre `geoip` (c'est prévu)
> 2. Mapper le champ `location` comme `geo_point` dans Elasticsearch
> 3. Créer une visualisation Maps dans Kibana
> 
> C'est une amélioration future intéressante pour visualiser les attaques géographiquement. Je pourrais l'ajouter en Sprint 5 si vous le souhaitez."

---

### Q7 : "Les 4626 logs, c'est suffisant pour tester ?"

**Réponse** :
> "Oui, c'est amplement suffisant pour valider le dashboard. Les 4626 logs couvrent plusieurs jours, différents niveaux de sévérité, et de multiples IPs sources. Cela permet de :
> - Visualiser des tendances temporelles réalistes
> - Afficher un top 10 IPs significatif
> - Calculer une distribution représentative
> 
> En production, le dashboard fonctionnera de la même manière avec des millions de logs, grâce aux agrégations optimisées d'Elasticsearch."

---

### Q8 : "Comment avez-vous testé le dashboard ?"

**Réponse** :
> "J'ai effectué plusieurs tests :
> 1. **Affichage** : Toutes les visualisations affichent bien les données
> 2. **Interactivité** : Clic sur un élément → filtrage de tout le dashboard
> 3. **Time range** : Changement de période → données mises à jour
> 4. **Auto-refresh** : Vérification du rafraîchissement automatique
> 5. **Export/Import** : Export NDJSON puis ré-import pour vérifier l'intégrité
> 6. **Performance** : Temps de chargement < 1 seconde
> 
> Tous les tests sont documentés dans `docs/SPRINT_4_SUMMARY.md` avec les résultats."

---

## 🚀 Prochaines Étapes (Si le Prof Demande)

### Sprint 5 - Options Proposées

**Option 1 - Alerting et Notifications** :
- Créer des règles d'alertes Kibana (ex: >100 ERROR en 5 min)
- Configurer notifications email ou webhook (Slack/Discord)
- Dashboard des alertes actives avec Acknowledge/Resolve

**Option 2 - Dashboards Avancés** :
- Dashboard géographique avec carte monde (après ajout geoip)
- Dashboard d'authentification (tentatives échouées, blocages IP)
- Dashboard de performance (latence, throughput)

**Option 3 - Observabilité avec Grafana** :
- Intégration Prometheus + Grafana
- Métriques applicatives (latency, error rate, saturation)
- Traces distribuées avec APM

**Option 4 - Sécurité Renforcée** :
- Activation authentification Elasticsearch/Kibana
- HTTPS avec certificats SSL/TLS
- Role-Based Access Control (RBAC)

---

## 📁 Checklist Pré-Démo

Avant la présentation, vérifier :

- [ ] Services Docker démarrés (`docker compose ps`)
- [ ] 4626 logs dans Elasticsearch (`curl localhost:9200/logs-security-*/_count`)
- [ ] Kibana accessible (http://localhost:5601)
- [ ] Dashboard "Security Logs Overview" visible dans Analytics → Dashboard
- [ ] Time range configuré sur "Last 30 days"
- [ ] Auto-refresh activé (60s)
- [ ] GitHub repository à jour (commit bfbcd16, tags sprint-4 et v1.1.0)
- [ ] Navigateur avec 3 onglets ouverts (Kibana, App, GitHub)
- [ ] Documentation prête (SPRINT_4_SUMMARY.md, KIBANA_DASHBOARD_GUIDE.md)

---

## 🎓 Conseils pour la Démo

1. **Rester confiant** : Vous avez livré un travail complet et professionnel
2. **Montrer, ne pas lire** : Manipuler le dashboard plutôt que de lire des slides
3. **Être interactif** : Inviter le prof à suggérer des filtres ou des périodes
4. **Anticiper les questions** : Préparer les réponses aux questions probables
5. **Valoriser les choix techniques** : Justifier chaque décision (types de visualisations, auto-refresh, etc.)
6. **Rester humble** : Mentionner les limitations (pas de carte géo) et proposer des améliorations

---

## 📞 Ressources Utiles

- **Dashboard Kibana** : http://localhost:5601 → Analytics → Dashboard → Security Logs Overview
- **GitHub** : https://github.com/JaouharAissa/Mini-Projet-ELK
- **Documentation** :
  - `docs/SPRINT_4_SUMMARY.md` (résumé technique)
  - `docs/KIBANA_DASHBOARD_GUIDE.md` (guide détaillé)
  - `docs/SPRINT_4_CHECKLIST.md` (checklist)
- **Export** : `elk/kibana/dashboards/security-logs-dashboard.ndjson`

---

**Bonne démonstration! 🚀**

**Note** : Ce document est conçu pour être imprimé ou affiché sur un second écran pendant la présentation.
