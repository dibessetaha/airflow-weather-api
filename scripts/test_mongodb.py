#!/usr/bin/env python3
"""
Script de test de connexion MongoDB Atlas
"""
import os
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

# Charger les variables d'environnement
load_dotenv('/opt/airflow/.env')
load_dotenv('.env')

def test_mongodb_connection():
    """
    Teste la connexion à MongoDB Atlas et affiche des informations
    """
    try:
        # Récupérer les configurations
        mongodb_uri = os.getenv('MONGODB_URI')
        database_name = os.getenv('MONGODB_DATABASE', 'weather_data')
        
        print("🔄 Tentative de connexion à MongoDB Atlas...")
        print(f"📊 Base de données : {database_name}")
        
        # Créer la connexion
        client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000)
        
        # Tester la connexion
        client.admin.command('ping')
        print("✅ Connexion réussie à MongoDB Atlas!")
        
        # Afficher les informations du cluster
        db = client[database_name]
        collections = db.list_collection_names()
        print(f"📁 Collections disponibles : {collections if collections else 'Aucune collection'}")
        
        # Tester l'insertion d'un document test
        test_collection = db['test']
        test_doc = {
            'message': 'Test de connexion',
            'timestamp': datetime.now(),
            'status': 'success'
        }
        result = test_collection.insert_one(test_doc)
        print(f"✅ Document test inséré avec ID : {result.inserted_id}")
        
        # Lire le document test
        doc = test_collection.find_one({'_id': result.inserted_id})
        print(f"✅ Document test récupéré : {doc}")
        
        # Supprimer le document test
        test_collection.delete_one({'_id': result.inserted_id})
        print("✅ Document test supprimé")
        
        # Statistiques
        for collection_name in collections:
            count = db[collection_name].count_documents({})
            print(f"📊 Collection '{collection_name}' : {count} documents")
        
        client.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur de connexion : {str(e)}")
        return False

if __name__ == "__main__":
    test_mongodb_connection()