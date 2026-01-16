import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))
from crud_operations import WeatherCRUD

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

st.title("📊 Dashboard Météo")

# Connexion à MongoDB
try:
    crud = WeatherCRUD()
    
    # Statistiques globales
    st.header("🌍 Statistiques Globales")
    stats = crud.get_statistics()
    
    if stats:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Enregistrements", f"{stats['total_records']:,}")
        with col2:
            st.metric("Temp. Moyenne", f"{stats['avg_temp']:.1f}°C")
        with col3:
            st.metric("Temp. Max", f"{stats['max_temp']:.1f}°C")
        with col4:
            st.metric("Temp. Min", f"{stats['min_temp']:.1f}°C")
    
    # Statistiques par ville
    st.header("🏙️ Statistiques par Ville")
    city_stats = crud.get_by_city_stats()
    
    if city_stats:
        df_cities = pd.DataFrame(city_stats)
        df_cities.columns = ['Ville', 'Nombre', 'Temp Moyenne', 'Humidité Moyenne']
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Graphique : Température moyenne par ville
            fig = px.bar(
                df_cities,
                x='Ville',
                y='Temp Moyenne',
                title='Température Moyenne par Ville',
                color='Temp Moyenne',
                color_continuous_scale='RdYlBu_r'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Graphique : Nombre d'enregistrements par ville
            fig = px.pie(
                df_cities,
                values='Nombre',
                names='Ville',
                title='Répartition des Enregistrements'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Tableau des données
        st.subheader("📋 Détails par Ville")
        st.dataframe(df_cities, use_container_width=True)
    
    # Évolution temporelle
    st.header("📈 Évolution Temporelle")
    
    city_choice = st.selectbox(
        "Choisir une ville",
        [stat['_id'] for stat in city_stats] if city_stats else []
    )
    
    if city_choice:
        city_data = crud.get_by_city(city_choice)
        
        if city_data:
            df_city = pd.DataFrame(city_data)
            df_city['timestamp'] = pd.to_datetime(df_city['timestamp'])
            df_city = df_city.sort_values('timestamp')
            
            # Graphique de température
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_city['timestamp'],
                y=df_city['temperature'],
                mode='lines+markers',
                name='Température',
                line=dict(color='red', width=2)
            ))
            fig.add_trace(go.Scatter(
                x=df_city['timestamp'],
                y=df_city['feels_like'],
                mode='lines',
                name='Ressenti',
                line=dict(color='orange', width=1, dash='dash')
            ))
            
            fig.update_layout(
                title=f'Évolution de la Température à {city_choice}',
                xaxis_title='Date',
                yaxis_title='Température (°C)',
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    crud.close()
    
except Exception as e:
    st.error(f"❌ Erreur: {str(e)}")