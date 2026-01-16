#!/usr/bin/env python3
"""
Script de transformation et nettoyage des données météo
Transforme weather_records → weather_clean
"""
import os
from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv

load_dotenv('/opt/airflow/.env')
load_dotenv('.env')

def connect_to_mongodb():
    """Connexion à MongoDB Atlas"""
    mongodb_uri = os.environ.get('MONGODB_URI')
    database_name = os.environ.get('MONGODB_DATABASE', 'weather_data')
    
    client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000)
    db = client[database_name]
    return client, db

def clean_and_transform_data():
    """
    Nettoie et transforme les données brutes
    """
    print("🔄 Démarrage de la transformation des données...")
    
    client, db = connect_to_mongodb()
    
    # Collections
    raw_collection = db['weather_records']
    clean_collection = db['weather_clean']
    
    # 1. Récupérer toutes les données brutes
    raw_data = list(raw_collection.find())
    print(f"📊 {len(raw_data)} enregistrements bruts trouvés")
    
    if not raw_data:
        print("⚠️ Aucune donnée à transformer")
        client.close()
        return
    
    # 2. Nettoyer et transformer
    cleaned_data = []
    errors = 0
    
    for record in raw_data:
        try:
            # Nettoyer les données
            cleaned_record = {
                # Informations de base
                'city': record.get('city', '').strip(),
                'country': record.get('country', 'Unknown'),
                
                # Températures (vérifier qu'elles sont valides)
                'temperature': round(float(record.get('temperature', 0)), 1),
                'feels_like': round(float(record.get('feels_like', 0)), 1),
                'temp_min': round(float(record.get('temp_min', 0)), 1),
                'temp_max': round(float(record.get('temp_max', 0)), 1),
                
                # Autres données météo
                'pressure': int(record.get('pressure', 0)),
                'humidity': int(record.get('humidity', 0)),
                'wind_speed': round(float(record.get('wind_speed', 0)), 1),
                'clouds': int(record.get('clouds', 0)),
                
                # Météo (nettoyer et normaliser)
                'weather': record.get('weather', 'Unknown'),
                'weather_description': record.get('weather_description', '').lower(),
                
                # Timestamps
                'timestamp': record.get('timestamp'),
                'api_timestamp': record.get('api_timestamp'),
                
                # Données calculées/enrichies
                'temp_range': round(float(record.get('temp_max', 0)) - float(record.get('temp_min', 0)), 1),
                'is_hot': float(record.get('temperature', 0)) > 25,
                'is_cold': float(record.get('temperature', 0)) < 10,
                'is_humid': int(record.get('humidity', 0)) > 70,
                
                # Métadonnées
                'data_quality': 'good' if all([
                    record.get('temperature'),
                    record.get('humidity'),
                    record.get('pressure')
                ]) else 'incomplete',
                
                'processed_at': datetime.now()
            }
            
            # Ajouter seulement si les données essentielles sont présentes
            if cleaned_record['city'] and cleaned_record['temperature']:
                cleaned_data.append(cleaned_record)
            else:
                errors += 1
                
        except Exception as e:
            print(f"⚠️ Erreur sur un enregistrement : {str(e)}")
            errors += 1
            continue
    
    # 3. Supprimer les anciennes données nettoyées
    clean_collection.delete_many({})
    print(f"🗑️ Anciennes données nettoyées supprimées")
    
    # 4. Insérer les nouvelles données nettoyées
    if cleaned_data:
        result = clean_collection.insert_many(cleaned_data)
        print(f"✅ {len(result.inserted_ids)} enregistrements nettoyés insérés")
        print(f"⚠️ {errors} enregistrements ignorés (données invalides)")
        
        # 5. Créer des index pour les performances
        clean_collection.create_index([('city', 1)])
        clean_collection.create_index([('timestamp', -1)])
        clean_collection.create_index([('temperature', 1)])
        print("📊 Index créés pour optimiser les requêtes")
        
        # 6. Statistiques
        print("\n📈 Statistiques de transformation :")
        pipeline = [
            {
                '$group': {
                    '_id': '$city',
                    'count': {'$sum': 1},
                    'avg_temp': {'$avg': '$temperature'},
                    'min_temp': {'$min': '$temperature'},
                    'max_temp': {'$max': '$temperature'}
                }
            }
        ]
        stats = list(clean_collection.aggregate(pipeline))
        
        for stat in stats:
            print(f"  {stat['_id']}: {stat['count']} enregistrements, "
                  f"Temp moyenne: {stat['avg_temp']:.1f}°C "
                  f"({stat['min_temp']:.1f}°C - {stat['max_temp']:.1f}°C)")
    
    client.close()
    print("\n✅ Transformation terminée !")
    return True

if __name__ == "__main__":
    clean_and_transform_data()