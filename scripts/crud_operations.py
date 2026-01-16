#!/usr/bin/env python3
"""
Opérations CRUD sur la collection weather_clean
"""
import os
from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv

load_dotenv('/opt/airflow/.env')
load_dotenv('.env')

class WeatherCRUD:
    def __init__(self):
        mongodb_uri = os.environ.get('MONGODB_URI')
        database_name = os.environ.get('MONGODB_DATABASE', 'weather_data')
        
        self.client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000)
        self.db = self.client[database_name]
        self.collection = self.db['weather_clean']
    
    # CREATE
    def create_weather_record(self, data):
        """Créer un nouvel enregistrement météo"""
        data['created_at'] = datetime.now()
        result = self.collection.insert_one(data)
        print(f"✅ Enregistrement créé avec ID: {result.inserted_id}")
        return result.inserted_id
    
    # READ
    def get_all_records(self, limit=100):
        """Récupérer tous les enregistrements (avec limite)"""
        return list(self.collection.find().limit(limit))
    
    def get_by_city(self, city):
        """Récupérer tous les enregistrements d'une ville"""
        return list(self.collection.find({'city': city}))
    
    def get_by_id(self, record_id):
        """Récupérer un enregistrement par son ID"""
        from bson.objectid import ObjectId
        return self.collection.find_one({'_id': ObjectId(record_id)})
    
    def get_hot_days(self, temp_threshold=25):
        """Récupérer les jours chauds (temp > seuil)"""
        return list(self.collection.find({'temperature': {'$gt': temp_threshold}}))
    
    def get_statistics(self):
        """Obtenir des statistiques globales"""
        pipeline = [
            {
                '$group': {
                    '_id': None,
                    'total_records': {'$sum': 1},
                    'avg_temp': {'$avg': '$temperature'},
                    'max_temp': {'$max': '$temperature'},
                    'min_temp': {'$min': '$temperature'},
                    'avg_humidity': {'$avg': '$humidity'}
                }
            }
        ]
        result = list(self.collection.aggregate(pipeline))
        return result[0] if result else {}
    
    def get_by_city_stats(self):
        """Statistiques par ville"""
        pipeline = [
            {
                '$group': {
                    '_id': '$city',
                    'count': {'$sum': 1},
                    'avg_temp': {'$avg': '$temperature'},
                    'avg_humidity': {'$avg': '$humidity'}
                }
            },
            {'$sort': {'count': -1}}
        ]
        return list(self.collection.aggregate(pipeline))
    
    # UPDATE
    def update_record(self, record_id, update_data):
        """Mettre à jour un enregistrement"""
        from bson.objectid import ObjectId
        update_data['updated_at'] = datetime.now()
        
        result = self.collection.update_one(
            {'_id': ObjectId(record_id)},
            {'$set': update_data}
        )
        
        if result.modified_count > 0:
            print(f"✅ Enregistrement {record_id} mis à jour")
            return True
        else:
            print(f"⚠️ Aucune modification pour {record_id}")
            return False
    
    def update_many_by_city(self, city, update_data):
        """Mettre à jour tous les enregistrements d'une ville"""
        result = self.collection.update_many(
            {'city': city},
            {'$set': update_data}
        )
        print(f"✅ {result.modified_count} enregistrements mis à jour pour {city}")
        return result.modified_count
    
    # DELETE
    def delete_record(self, record_id):
        """Supprimer un enregistrement"""
        from bson.objectid import ObjectId
        result = self.collection.delete_one({'_id': ObjectId(record_id)})
        
        if result.deleted_count > 0:
            print(f"✅ Enregistrement {record_id} supprimé")
            return True
        else:
            print(f"⚠️ Enregistrement {record_id} non trouvé")
            return False
    
    def delete_by_city(self, city):
        """Supprimer tous les enregistrements d'une ville"""
        result = self.collection.delete_many({'city': city})
        print(f"✅ {result.deleted_count} enregistrements supprimés pour {city}")
        return result.deleted_count
    
    def delete_old_records(self, days_old=30):
        """Supprimer les enregistrements de plus de X jours"""
        from datetime import timedelta
        cutoff_date = datetime.now() - timedelta(days=days_old)
        
        result = self.collection.delete_many({'timestamp': {'$lt': cutoff_date}})
        print(f"✅ {result.deleted_count} anciens enregistrements supprimés")
        return result.deleted_count
    
    def close(self):
        """Fermer la connexion"""
        self.client.close()

# Exemples d'utilisation
if __name__ == "__main__":
    crud = WeatherCRUD()
    
    # TEST CREATE
    print("\n1. CREATE - Créer un enregistrement")
    new_record = {
        'city': 'Test City',
        'country': 'FR',
        'temperature': 20.5,
        'humidity': 65,
        'weather': 'Clear'
    }
    record_id = crud.create_weather_record(new_record)
    
    # TEST READ
    print("\n2. READ - Lire les données")
    stats = crud.get_statistics()
    print(f"Statistiques: {stats}")
    
    city_stats = crud.get_by_city_stats()
    print(f"Stats par ville: {city_stats}")
    
    # TEST UPDATE
    print("\n3. UPDATE - Mettre à jour")
    crud.update_record(str(record_id), {'temperature': 22.0})
    
    # TEST DELETE
    print("\n4. DELETE - Supprimer")
    crud.delete_record(str(record_id))
    
    crud.close()