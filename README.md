# 🌦️ Pipeline de Collecte de Données Météo

Pipeline automatisé de collecte de données météo utilisant MongoDB Atlas, Airflow et une API publique.

## 📋 Prérequis

- Docker & Docker Compose
- Compte MongoDB Atlas (gratuit)
- Clé API OpenWeatherMap (gratuite)
- Git

## 🏗️ Architecture
```
┌─────────────┐      ┌──────────────┐      ┌─────────────────┐
│   Airflow   │─────▶│  API Weather │─────▶│  MongoDB Atlas  │
│  (Scheduler)│      │ OpenWeather  │      │    (Cloud)      │
└─────────────┘      └──────────────┘      └─────────────────┘
```

### Composants

- **Source** : OpenWeatherMap API (données météo en temps réel)
- **Orchestration** : Apache Airflow (exécution automatique toutes les 6h)
- **Stockage** : MongoDB Atlas (cluster cloud gratuit)
- **Containerisation** : Docker Compose

## 🚀 Installation

### 1. Cloner le repository
```bash
git clone https://github.com/votre-username/tp-nosql-pipeline.git
cd tp-nosql-pipeline
```

### 2. Créer un cluster MongoDB Atlas

1. Aller sur https://www.mongodb.com/cloud/atlas/register
2. Créer un compte gratuit
3. Créer un cluster M0 (gratuit)
4. Configurer l'accès réseau : **Allow access from anywhere** (0.0.0.0/0)
5. Créer un utilisateur de base de données
6. Récupérer la connection string

### 3. Obtenir une clé API OpenWeatherMap

1. Aller sur https://openweathermap.org/api
2. S'inscrire (gratuit)
3. Récupérer votre clé API

### 4. Configurer les variables d'environnement
```bash
cp .env.example .env
nano .env
```

Remplir avec vos informations :
```env
# MongoDB Atlas
MONGODB_URI=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/
MONGODB_DATABASE=weather_data
MONGODB_COLLECTION=weather_records

# API OpenWeatherMap
WEATHER_API_KEY=votre_cle_api_ici
WEATHER_API_URL=https://api.openweathermap.org/data/2.5/weather

# Villes à suivre
CITIES=Paris,London,New York,Tokyo,Velizy-Villacoublay

# Airflow
AIRFLOW_UID=50000
```

### 5. Lancer le projet
```bash
# Créer les répertoires nécessaires
mkdir -p ./dags ./logs ./scripts

# Initialiser Airflow
docker-compose up airflow-init

# Démarrer tous les services
docker-compose up -d

# Vérifier que tout fonctionne
docker-compose ps
```

## 🧪 Tests

### Test de connexion MongoDB
```bash
docker-compose exec airflow-webserver python /opt/airflow/scripts/test_mongodb.py
```

### Test de récupération API
```bash
docker-compose exec airflow-webserver python /opt/airflow/scripts/fetch_api_data.py
```

### Test d'insertion complète
```bash
docker-compose exec airflow-webserver python /opt/airflow/scripts/insert_data.py
```

## 📊 Utilisation

### Accéder à Airflow

1. Ouvrir http://localhost:8080
2. Login : `admin` / Password : `admin`
3. Activer le DAG `weather_data_pipeline`

### Exécution manuelle

Dans l'interface Airflow :
1. Cliquer sur le DAG `weather_data_pipeline`
2. Cliquer sur le bouton "▶️ Trigger DAG"

### Exécution automatique

Le pipeline s'exécute automatiquement **toutes les 6 heures** une fois activé.

## 📁 Structure des Données

### Document MongoDB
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
  "timestamp": ISODate("2024-01-15T10:30:00Z"),
  "api_timestamp": ISODate("2024-01-15T10:25:00Z")
}
```

## 🔍 Monitoring

### Logs Airflow
```bash
# Voir les logs en temps réel
docker-compose logs -f airflow-scheduler

# Logs du webserver
docker-compose logs -f airflow-webserver
```

### Vérifier les données dans MongoDB

Via MongoDB Compass ou l'interface Atlas :
- Database : `weather_data`
- Collection : `weather_records`

## 🛠️ Commandes Utiles
```bash
# Arrêter les services
docker-compose down

# Redémarrer
docker-compose restart

# Nettoyer complètement
docker-compose down -v

# Voir les logs d'un service
docker-compose logs airflow-scheduler

# Entrer dans le conteneur Airflow
docker-compose exec airflow-webserver bash
```

## 📈 Améliorations Possibles

- [ ] Ajouter d'autres sources de données (API financières, news, etc.)
- [ ] Implémenter un système d'alertes
- [ ] Créer des visualisations avec Grafana
- [ ] Ajouter des tests unitaires
- [ ] Mettre en place du monitoring avec Prometheus

## 👨‍💻 Auteur

**DIBESSE Taha**  
Étudiant en apprentissage - Dassault Systèmes  


## 📝 License

MIT License