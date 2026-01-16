"""
DAG Airflow pour le pipeline de collecte de données météo
"""
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Ajouter le répertoire scripts au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from test_mongodb import test_mongodb_connection
from insert_data import insert_weather_data

# Arguments par défaut du DAG
default_args = {
    'owner': 'dibesse',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# Définition du DAG
with DAG(
    'weather_data_pipeline',
    default_args=default_args,
    description='Pipeline de collecte automatique des données météo',
    schedule_interval='0 */6 * * *',  # Toutes les 6 heures
    catchup=False,
    tags=['weather', 'mongodb', 'api'],
) as dag:
    
    # Tâche 1 : Tester la connexion MongoDB
    test_connection = PythonOperator(
        task_id='test_mongodb_connection',
        python_callable=test_mongodb_connection,
    )
    
    # Tâche 2 : Récupérer et insérer les données
    collect_and_insert = PythonOperator(
        task_id='fetch_and_insert_weather_data',
        python_callable=insert_weather_data,
    )
    
    # Tâche 3: Nettoyer et transformer les données
    transform = PythonOperator(
        task_id='clean_and_transform_data',
        python_callable=clean_and_transform_data,
    )
    
    # Définir l'ordre d'exécution
    test_connection >> collect_and_insert >> transform
    
    
    