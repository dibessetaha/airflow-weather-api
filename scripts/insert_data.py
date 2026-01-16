#!/usr/bin/env python3
"""
Script d'insertion des données dans MongoDB Atlas
"""
import os
from pymongo import MongoClient
from dotenv import load_dotenv
from fetch_api_data import fetch_weather_data

# Charger les variables d'environnement
load_dotenv('/opt/airflow/.env')
load_dotenv('.env')


def insert_weather_data():
    """
    Récupère les données de l'API et les insère dans MongoDB
    """
    try:
        # 1. Récupérer les données de l'API
        print("📡 Étape 1 : Récupération des données API...")
        weather_data = fetch_weather_data()
        
        if not weather_data:
            print("⚠️ Aucune donnée à insérer")
            return False
        
        # 2. Connexion à MongoDB
        print("\n🔄 Étape 2 : Connexion à MongoDB Atlas...")
        mongodb_uri = os.getenv('MONGODB_URI')
        database_name = os.getenv('MONGODB_DATABASE', 'weather_data')
        collection_name = os.getenv('MONGODB_COLLECTION', 'weather_records')
        
        client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000)
        db = client[database_name]
        collection = db[collection_name]
        
        print(f"✅ Connecté à la base de données '{database_name}'")
        print(f"✅ Collection cible : '{collection_name}'")
        
        # 3. Insertion des données
        print(f"\n💾 Étape 3 : Insertion de {len(weather_data)} enregistrements...")
        result = collection.insert_many(weather_data)
        
        print(f"✅ {len(result.inserted_ids)} documents insérés avec succès!")
        print(f"📊 IDs des documents : {result.inserted_ids[:3]}..." if len(result.inserted_ids) > 3 else f"📊 IDs : {result.inserted_ids}")
        
        # 4. Statistiques
        total_docs = collection.count_documents({})
        print(f"\n📊 Total de documents dans la collection : {total_docs}")
        
        # Afficher un exemple de document
        sample_doc = collection.find_one()
        print(f"\n📄 Exemple de document stocké :")
        print(f"  Ville : {sample_doc.get('city')}")
        print(f"  Température : {sample_doc.get('temperature')}°C")
        print(f"  Météo : {sample_doc.get('weather_description')}")
        print(f"  Timestamp : {sample_doc.get('timestamp')}")
        
        client.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'insertion : {str(e)}")
        return False

if __name__ == "__main__":
    insert_weather_data()