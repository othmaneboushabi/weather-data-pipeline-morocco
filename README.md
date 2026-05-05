# 🌦️ Weather Data Pipeline — Maroc

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-2.9.1-017CEE?style=for-the-badge&logo=apache-airflow&logoColor=white)
![MinIO](https://img.shields.io/badge/MinIO-Data%20Lake-C72E49?style=for-the-badge&logo=minio&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)

**Pipeline de données météorologiques complet pour l'aide à la décision au Maroc**

*Architecture Medallion (Bronze → Silver → Gold) | ETL Python | Orchestration Airflow | Visualisation Power BI*

</div>

---

## 🎯 Objectif

Construire un **pipeline de données end-to-end** qui collecte, transforme et analyse les données météorologiques de 4 villes marocaines pour recommander la meilleure destination de weekend.

| 🏙️ Ville | 📍 Région |
|-----------|-----------|
| Marrakech | Sud |
| Tanger | Nord |
| Dakhla | Sahara |
| Essaouira | Côte Atlantique |

---

## 🏗️ Architecture — Medallion Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   API OpenWeather                                               │
│        │                                                        │
│        ▼                                                        │
│   ┌─────────┐    ┌─────────┐    ┌─────────┐                   │
│   │  BRONZE  │───▶│  SILVER  │───▶│   GOLD   │                 │
│   │  Layer   │    │  Layer   │    │  Layer   │                 │
│   │ Raw JSON │    │ Cleaned  │    │ Scored + │                 │
│   │  MinIO   │    │  MinIO   │    │  Ranked  │                 │
│   └─────────┘    └─────────┘    └──────────┘                  │
│                                       │                         │
│                               ┌───────┴───────┐                │
│                               │               │                 │
│                          ┌────▼────┐    ┌─────▼────┐          │
│                          │ Airflow │    │ Power BI │           │
│                          │  DAG    │    │Dashboard │           │
│                          └─────────┘    └──────────┘          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Stack Technologique

| Composant | Technologie | Rôle |
|-----------|------------|------|
| 🌐 **Source** | OpenWeatherMap API | Données météo temps réel |
| 🗄️ **Stockage** | MinIO (Docker) | Data Lake compatible S3 |
| 🐍 **ETL** | Python 3.11 + boto3 | Scripts de transformation |
| ⚙️ **Orchestration** | Apache Airflow 2.9.1 | Planification quotidienne 6h |
| 📊 **Visualisation** | Power BI Desktop | Dashboard décisionnel |
| 🐳 **Déploiement** | Docker & Docker Compose | Conteneurisation complète |

---

## 📁 Structure du Projet

```
weather-data-pipeline-morocco/
│
├── 📄 docker-compose.yml          # MinIO + Airflow
│
├── 🐍 collect_weather.py          # Partie 1 — Ingestion Bronze
├── 🐍 transform_silver.py         # Partie 2 — Transformation Silver
├── 🐍 transform_gold.py           # Partie 3 — Enrichissement Gold
├── 🐍 quality_checks.py           # Partie 4 — Tests qualité
├── 🐍 export_for_powerbi.py       # Export CSV pour Power BI
│
├── 📁 airflow/
│   └── dags/
│       └── weather_pipeline.py    # Partie 5 — DAG Airflow
│
├── 📁 powerbi_data/
│   └── weather_data.csv           # Données Gold exportées
│
└── 📄 README.md
```

---

## 🚀 Installation & Lancement

### Prérequis
- Docker Desktop installé et en cours d'exécution
- Python 3.11+
- Clé API OpenWeatherMap (gratuite sur openweathermap.org)

### 1️⃣ Clone le dépôt

```bash
git clone https://github.com/othmaneboushabi/weather-data-pipeline-morocco.git
cd weather-data-pipeline-morocco
```

### 2️⃣ Lance MinIO et Airflow

```bash
docker compose up -d
```

> MinIO accessible sur **http://localhost:9001** (admin/minioadmin)  
> Airflow accessible sur **http://localhost:8080** (admin/admin)

### 3️⃣ Crée l'environnement virtuel Python

```bash
python -m venv venv
venv\Scripts\activate       # Windows
pip install requests boto3
```

### 4️⃣ Configure ta clé API

Dans `collect_weather.py`, remplace :
```python
API_KEY = "ta_clé_openweathermap_ici"
```

### 5️⃣ Lance la pipeline complète

```bash
# Ingestion Bronze
python collect_weather.py

# Transformation Silver
python transform_silver.py

# Enrichissement Gold
python transform_gold.py

# Tests qualité
python quality_checks.py

# Export Power BI
python export_for_powerbi.py
```

---

## 📊 Résultats

### 🏆 Classement météo du 05/05/2026

| Rang | Ville | Score | Temp (°C) | Humidité | Vent |
|------|-------|-------|-----------|----------|------|
| 🥇 1 | **Marrakesh** | **135** | 24.98 | 50% | 2.06 m/s |
| 🥈 2 | Dakhla | 105 | 21.01 | 68% | 9.26 m/s |
| 🥉 3 | Essaouira | 90 | 21.73 | 68% | 6.17 m/s |
| 4 | Tanger | 75 | 17.74 | 77% | 3.60 m/s |

> **🌟 Meilleure destination : Marrakesh** — température idéale, faible humidité, vent calme.

### ✅ Qualité des données

```
📦 BRONZE LAYER — 22/22 tests passés ✅
🥈 SILVER LAYER — 48/48 tests passés ✅
🥇 GOLD LAYER  —  7/7  tests passés ✅

🏆 Pipeline : VALIDE ✅ | Erreurs : 0 | Warnings : 0
```

---

## ⚙️ DAG Airflow

Le DAG s'exécute **automatiquement tous les jours à 6h00 UTC** :

```
ingestion_bronze ──▶ transformation_silver ──▶ transformation_gold ──▶ quality_checks
```

- **Schedule** : `0 6 * * *`
- **Durée moyenne** : ~1 min 10 sec
- **Tags** : `weather`, `maroc`, `pipeline`

---

## 📈 Formule du Score Météo

Le score est calculé sur une base de **100 points** avec bonus/malus :

| Critère | Condition optimale | Bonus |
|---------|-------------------|-------|
| 🌡️ Température | 20°C ≤ T ≤ 28°C | +20 |
| 💧 Humidité | H < 40% | +15 |
| 💨 Vent | V < 3 m/s | +15 |
| ☁️ Nuages | N < 20% | +15 |
| ☀️ Météo | Clear | +20 |

**Score max : 200 | Score min : 0**

---

## 🗄️ Structure MinIO (Data Lake)

```
bronze/
  weather_raw/
    city=Marrakech/date=2026-05-05/data_17h.json
    city=Tanger/date=2026-05-05/data_17h.json
    city=Dakhla/date=2026-05-05/data_17h.json
    city=Essaouira/date=2026-05-05/data_17h.json

silver/
  weather_clean/
    city=Marrakech/date=2026-05-05/data_17h.json
    ...

gold/
  weather_analytics/
    date=2026-05-05/rank1_Marrakesh.json
    date=2026-05-05/rank2_Dakhla.json
    date=2026-05-05/rank3_Essaouira Province.json
    date=2026-05-05/rank4_Tanger-Medina.json
    date=2026-05-05/summary.json
```

---

## 👥 Auteurs

| Nom | GitHub |
|-----|--------|
| **Othmane Boushabi** | [@othmaneboushabi](https://github.com/othmaneboushabi) |


**École :** EMSI — École Marocaine des Sciences de l'Ingénieur  
**Filière :** 4ème année IIR — Intelligence Artificielle et DATA  
**Année universitaire :** 2025/2026

---

## 📄 Licence

Ce projet est réalisé dans le cadre académique de l'EMSI.

---

<div align="center">
  <i>⭐ N'oublie pas de mettre une étoile si ce projet t'a été utile !</i>
</div>