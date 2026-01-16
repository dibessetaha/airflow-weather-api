#!/usr/bin/env python3
"""
Script de récupération des données depuis l'API météo
"""
import os
import requests
from dotenv import load_dotenv
from datetime import datetime

# Charger les variables d'environnement
load_dotenv('/opt/airflow/.env')
load_dotenv('.env')

def fetch_weather_data():
    """
    Récupère les données météo pour les villes configurées
    """
    api_key = os.getenv('WEATHER_API_KEY')
    api_url = os.getenv('WEATHER_API_URL')
    cities = os.getenv('CITIES', 'Paris').split(',')
    
    weather_data = []
    
    print(f"🌍 Récupération des données météo pour {len(cities)} villes...")
    
    for city in cities:
        city = city.strip()
        try:
            # Faire la requête API
            params = {
                'q': city,
                'appid': api_key,
                'units': 'metric',  # Celsius
                'lang': 'fr'
            }
            
            print(f"🔄 Récupération des données pour {city}...")
            response = requests.get(api_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Structurer les données
            weather_record = {
                'city': city,
                'country': data.get('sys', {}).get('country'),
                'temperature': data.get('main', {}).get('temp'),
                'feels_like': data.get('main', {}).get('feels_like'),
                'temp_min': data.get('main', {}).get('temp_min'),
                'temp_max': data.get('main', {}).get('temp_max'),
                'pressure': data.get('main', {}).get('pressure'),
                'humidity': data.get('main', {}).get('humidity'),
                'weather': data.get('weather', [{}])[0].get('main'),
                'weather_description': data.get('weather', [{}])[0].get('description'),
                'wind_speed': data.get('wind', {}).get('speed'),
                'clouds': data.get('clouds', {}).get('all'),
                'timestamp': datetime.now(),
                'api_timestamp': datetime.fromtimestamp(data.get('dt', 0))
            }
            
            weather_data.append(weather_record)
            print(f"✅ Données récupérées pour {city} : {weather_record['temperature']}°C")
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur API pour {city} : {str(e)}")
        except Exception as e:
            print(f"❌ Erreur inattendue pour {city} : {str(e)}")
    
    print(f"✅ {len(weather_data)} enregistrements récupérés")
    return weather_data

if __name__ == "__main__":
    data = fetch_weather_data()
    print("\n📊 Données récupérées :")
    for record in data:
        print(f"  - {record['city']}: {record['temperature']}°C, {record['weather_description']}")