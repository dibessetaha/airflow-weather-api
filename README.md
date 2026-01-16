# 🌦️ Pipeline de Collecte et Analyse de Données Météo

**Pipeline automatisé de collecte, transformation et visualisation de données météo** utilisant MongoDB Atlas, Apache Airflow et Streamlit.

---

## 📋 Table des Matières

- [Architecture](#architecture)
- [Fonctionnalités](#fonctionnalités)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [Modèle de Données](#modèle-de-données)
- [Interface Streamlit](#interface-streamlit)
- [Auteur](#auteur)

---

## 🏗️ Architecture
```
┌──────────────────────────────────────────────────────────────┐
│                     AIRFLOW SCHEDULER                         │
│              (Exécution automatique toutes les 6h)           │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  API OpenWeather │
                    │   (Source data)  │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  MongoDB Atlas  │
                    │  weather_records │ ◄── Données brutes
                    │  (Collection 1)  │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Transformation │
                    │ (clean_data.py)  │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  MongoDB Atlas  │
                    │  weather_clean  │ ◄── Données nettoyées
                    │  (Collection 2)  │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Streamlit App  │
                    │  (Dashboard +   │
                    │   CRUD Ops)     │
                    └─────────────────┘
```

### Composants

1. **Source de données** : OpenWeatherMap API
2. **Orchestration** : Apache Airflow (collecte + transformation automatique)
3. **Stockage** : MongoDB Atlas
   - `weather_records` : Données brutes de l'API
   - `weather_clean` : Données nettoyées et enrichies
4. **Interface** : Streamlit (dashboard + CRUD)
5. **Containerisation** : Docker Compose

---

## ✨ Fonctionnalités

### Pipeline Automatisé
- ✅ Collecte automatique des données météo toutes les 6 heures
- ✅ Nettoyage et transformation des données
- ✅ Enrichissement (calculs, flags, métadonnées)
- ✅ Gestion d'erreurs et retry automatique

### Interface Streamlit
- 📊 **Dashboard** : Statistiques globales et graphiques interactifs
- 🔍 **Explorer** : Recherche et filtrage des données
- ✏️ **CRUD** : Création, lecture, modification, suppression

### Opérations MongoDB
- Agrégations pour statistiques
- Index pour performances
- Opérations CRUD complètes

---

## 📦 Prérequis

- Docker & Docker Compose
- Compte MongoDB Atlas (gratuit)
- Clé API OpenWeatherMap (gratuite)
- Git

---

## 🚀 Installation

### 1. Cloner le repository
```bash
git clone https://github.com/dibessetaha/airflow-weather-api.git
cd airflow-weather-api
```

### 2. Configuration
```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer avec vos credentials
nano .env
```

Contenu du `.env` :
```env
AIRFLOW_UID=50000

# MongoDB Atlas
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DATABASE=weather_data
MONGODB_COLLECTION=weather_records

# OpenWeatherMap API
WEATHER_API_KEY=votre_cle_api
WEATHER_API_URL=https://api.openweathermap.org/data/2.5/weather

# Villes à suivre
CITIES=Paris,London,New York,Tokyo,Pau
```

### 3. Lancer Airflow
```bash
# Créer les dossiers nécessaires
mkdir -p dags logs scripts

# Démarrer les services
docker-compose up -d

# Vérifier que tout tourne
docker-compose ps
```

### 4. Accéder à Airflow

- URL : http://localhost:8080
- Login : `admin` / `admin`
- Activer le DAG `weather_data_pipeline`

---

## 💻 Utilisation

### Exécuter le pipeline manuellement
```bash
# Test de connexion MongoDB
docker-compose exec airflow-webserver python /opt/airflow/scripts/test_mongodb.py

# Récupération des données API
docker-compose exec airflow-webserver python /opt/airflow/scripts/fetch_api_data.py

# Insertion dans MongoDB
docker-compose exec airflow-webserver python /opt/airflow/scripts/insert_data.py

# Transformation des données
docker-compose exec airflow-webserver python /opt/airflow/scripts/transform_data.py
```

### Lancer l'interface Streamlit
```bash
# Installer les dépendances Streamlit
cd streamlit_app
pip install -r requirements.txt

# Copier le .env
cp ../.env .env

# Lancer l'application
streamlit run app.py
```

Accès : http://localhost:8501

---

## 📊 Modèle de Données

### Collection `weather_records` (Brute)
```json
{
  "_id": ObjectId("..."),
  "city": "Paris",
  "country": "FR",
  "temperature": 15.5,
  "feels_like": 14.2,
  "temp_min": 13.0,
  "temp_max": 17.0,
  "pressure": 1013,
  "humidity": 72,
  "weather": "Clouds",
  "weather_description": "nuageux",
  "wind_speed": 3.5,
  "clouds": 75,
  "timestamp": ISODate("2026-01-16T10:30:00Z"),
  "api_timestamp": ISODate("2026-01-16T10:25:00Z")
}
```

### Collection `weather_clean` (Nettoyée)
```json
{
  "_id": ObjectId("..."),
  "city": "Paris",
  "country": "FR",
  "temperature": 15.5,
  "feels_like": 14.2,
  "temp_min": 13.0,
  "temp_max": 17.0,
  "temp_range": 4.0,
  "pressure": 1013,
  "humidity": 72,
  "wind_speed": 3.5,
  "clouds": 75,
  "weather": "Clouds",
  "weather_description": "nuageux",
  "is_hot": false,
  "is_cold": false,
  "is_humid": true,
  "data_quality": "good",
  "timestamp": ISODate("2026-01-16T10:30:00Z"),
  "api_timestamp": ISODate("2026-01-16T10:25:00Z"),
  "processed_at": ISODate("2026-01-16T10:31:00Z")
}
```

### Enrichissements

- `temp_range` : Écart entre temp_max et temp_min
- `is_hot` : Boolean (température > 25°C)
- `is_cold` : Boolean (température < 10°C)
- `is_humid` : Boolean (humidité > 70%)
- `data_quality` : Qualité des données (`good` / `incomplete`)
- `processed_at` : Date de transformation

---

## 🎨 Interface Streamlit

### Page 1 : Dashboard 📊

- Statistiques globales (total, temp moyenne, max, min)
- Graphiques interactifs (Plotly)
- Évolution temporelle par ville
- Comparaison entre villes

### Page 2 : Explorer 🔍

- Filtres avancés (ville, température, humidité)
- Tableau de données interactif
- Export CSV
- Recherche par champ

### Page 3 : CRUD ✏️

**Créer** :
- Formulaire pour ajouter un enregistrement

**Lire** :
- Par ID, ville ou tous
- Affichage détaillé

**Modifier** :
- Chercher par ID
- Modifier les champs
- Sauvegarder

**Supprimer** :
- Par ID
- Par ville (masse)
- Anciens enregistrements (nettoyage)

---

## 🛠️ Commandes Utiles
```bash
# Arrêter les services
docker-compose down

# Voir les logs
docker-compose logs -f airflow-scheduler

# Redémarrer
docker-compose restart

# Nettoyer complètement
docker-compose down -v

# Rebuild
docker-compose build --no-cache
```

---

## 📁 Structure du Projet
```
tp-nosql-pipeline/
├── dags/
│   └── weather_pipeline_dag.py
├── scripts/
│   ├── test_mongodb.py
│   ├── fetch_api_data.py
│   ├── insert_data.py
│   ├── transform_data.py
│   └── crud_operations.py
├── streamlit_app/
│   ├── app.py
│   ├── pages/
│   │   ├── 1_📊_Dashboard.py
│   │   ├── 2_🔍_Explorer.py
│   │   └── 3_✏️_CRUD.py
│   └── requirements.txt
├── logs/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md
```

---

## 👨‍💻 Auteur

**DIBESSE Mohamed**  
Étudiant en Apprentissage M1 - CESI  
Junior Software Architect PLM - Dassault Systèmes  
Formateur : DIALLO ALIMOU

---

## 📝 License

MIT License

---

## 🎓 Notes Pédagogiques

### Concepts abordés

- **NoSQL** : MongoDB, modélisation, agrégations
- **ETL** : Extract-Transform-Load
- **Orchestration** : Apache Airflow, DAGs
- **API** : Consommation d'API REST
- **Frontend** : Streamlit, visualisation de données
- **DevOps** : Docker, Docker Compose
- **Git** : Versioning, .gitignore

### Cas d'usage réel

Ce type de pipeline est utilisé dans les entreprises pour :
- Monitoring d'infrastructure
- Analyse de données IoT
- Collecte de données financières
- Agrégation de logs
- Data warehousing