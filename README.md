# 🌦️ Weather & Energy Tracker

Pipeline de données automatisé qui croise météo et consommation électrique régionale pour analyser leur corrélation — de l'ingestion API à la restitution BI.

![Airflow DAG](docs/screenshots/dashboard_Streamlit_onglet_Vue_d_ensemble.png)

## 🎯 Le projet

Ce pipeline ingère quotidiennement des données météo (Open-Meteo) et énergie (ODRÉ / éCO2mix RTE) pour la région Auvergne-Rhône-Alpes, les transforme via dbt selon une architecture en couches (staging → intermediate → marts), et les restitue dans un dashboard interactif Streamlit.

**Question métier explorée :** comment la consommation électrique régionale varie-t-elle avec la température, et quelle part y prennent les énergies renouvelables ?

## 🏗️ Architecture

Le tout orchestré par **Apache Airflow**, exécuté toutes les heures, avec retries automatiques et alerting sur échec.

![Pipeline DAG](docs/screenshots/graph_Airflow.png)

## 🛠️ Stack technique

| Composant | Technologie |
|---|---|
| Ingestion | Python (`requests`) |
| Orchestration | Apache Airflow 2.9 (Docker) |
| Stockage | PostgreSQL 16 |
| Transformation | dbt 1.12 |
| Visualisation | Streamlit + Plotly |
| Conteneurisation | Docker Compose |

## 📊 Modélisation des données

18 tests dbt (`not_null`, `unique`, `accepted_values`) garantissent la qualité des données à chaque étape.

![Lignage dbt](docs/screenshots/lineage_graph.png)

## 📈 Dashboard

4 onglets : vue d'ensemble météo, précipitations, corrélation énergie/météo, export des données brutes.

![Dashboard](docs/screenshots/graph_temp_conso.png)

## 🚀 Lancer le projet

### Prérequis
- Docker + Docker Compose
- Python 3.11+

### Installation

```bash
git clone https://github.com/Hamouzz/weather-energy-tracker.git
cd weather-energy-tracker

# Prépare les permissions des volumes partagés Docker
./setup_permissions.sh

# Configure les variables d'environnement
cp .env.example .env

# Lance l'infrastructure (Postgres + Airflow)
docker compose up -d --build

# Installe l'environnement Python local (pour dbt et le dashboard)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Utilisation

- **Airflow UI** : http://localhost:8081 (admin/admin) — active et déclenche le DAG `weather_pipeline`
- **Dashboard** : `cd dashboard && streamlit run app.py` → http://localhost:8501
- **Documentation dbt** : `cd dbt_project && dbt docs generate && dbt docs serve` → http://localhost:8080

## 🔍 Choix techniques notables

- **Pattern ELT** : les données brutes sont stockées telles quelles en `JSONB`, le typage et la transformation se font après coup via dbt — permet d'absorber les changements de schéma des APIs sans perte d'information.
- **DAG Airflow en losange** : les extractions météo et énergie tournent en parallèle et convergent avant les transformations dbt, pour ne jamais construire le mart combiné sur des données partielles.
- **Grain de jointure au jour** : météo (horaire) et énergie (quart d'heure) sont réconciliées au grain journalier — un choix de modélisation assumé pour garder la jointure simple et robuste.
- **Permissions Docker/host** : utilisation du bit `setgid` sur les volumes partagés pour que les fichiers créés par le conteneur (uid Airflow) et par l'hôte restent toujours accessibles aux deux, sans `chown` manuel répété.

## 📌 Limites et pistes d'amélioration

- Historique encore court (quelques jours) — la corrélation météo/consommation demande plusieurs mois de données pour être robuste statistiquement
- Alerting actuellement loggé, pas encore branché sur Slack/Email
- Pas de tests unitaires Python sur les scripts d'extraction (seulement des tests dbt sur les données transformées)