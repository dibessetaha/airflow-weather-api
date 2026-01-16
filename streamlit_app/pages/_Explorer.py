import streamlit as st
import pandas as pd
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))
from crud_operations import WeatherCRUD

st.set_page_config(page_title="Explorer", page_icon="🔍", layout="wide")

st.title("🔍 Explorer les Données")

try:
    crud = WeatherCRUD()
    
    # Filtres
    st.sidebar.header("🎛️ Filtres")
    
    # Récupérer les villes disponibles
    city_stats = crud.get_by_city_stats()
    cities = ['Toutes'] + [stat['_id'] for stat in city_stats]
    
    selected_city = st.sidebar.selectbox("Ville", cities)
    
    # Filtres de température
    temp_filter = st.sidebar.checkbox("Filtrer par température")
    if temp_filter:
        temp_min, temp_max = st.sidebar.slider(
            "Plage de température (°C)",
            -20, 50, (0, 30)
        )
    
    # Filtres d'humidité
    humidity_filter = st.sidebar.checkbox("Filtrer par humidité")
    if humidity_filter:
        humidity_min, humidity_max = st.sidebar.slider(
            "Plage d'humidité (%)",
            0, 100, (30, 80)
        )
    
    # Récupérer les données
    if selected_city == 'Toutes':
        data = crud.get_all_records(limit=500)
    else:
        data = crud.get_by_city(selected_city)
    
    if data:
        df = pd.DataFrame(data)
        
        # Appliquer les filtres
        if temp_filter:
            df = df[(df['temperature'] >= temp_min) & (df['temperature'] <= temp_max)]
        
        if humidity_filter:
            df = df[(df['humidity'] >= humidity_min) & (df['humidity'] <= humidity_max)]
        
        # Afficher les statistiques du dataset filtré
        st.subheader(f"📊 {len(df)} enregistrements trouvés")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Temp. Moyenne", f"{df['temperature'].mean():.1f}°C")
        with col2:
            st.metric("Temp. Max", f"{df['temperature'].max():.1f}°C")
        with col3:
            st.metric("Temp. Min", f"{df['temperature'].min():.1f}°C")
        with col4:
            st.metric("Humidité Moy.", f"{df['humidity'].mean():.0f}%")
        
        st.markdown("---")
        
        # Options d'affichage
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.subheader("📋 Données")
        
        with col2:
            # Sélection des colonnes à afficher
            display_cols = st.multiselect(
                "Colonnes à afficher",
                options=df.columns.tolist(),
                default=['city', 'temperature', 'humidity', 'weather_description', 'timestamp']
            )
        
        # Afficher le dataframe
        if display_cols:
            # Convertir ObjectId en string pour l'affichage
            df_display = df[display_cols].copy()
            if '_id' in df_display.columns:
                df_display['_id'] = df_display['_id'].astype(str)
            
            st.dataframe(
                df_display,
                use_container_width=True,
                height=400
            )
            
            # Bouton de téléchargement
            csv = df_display.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Télécharger en CSV",
                data=csv,
                file_name=f'weather_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
                mime='text/csv'
            )
        
        # Recherche détaillée
        st.markdown("---")
        st.subheader("🔎 Recherche Avancée")
        
        col1, col2 = st.columns(2)
        
        with col1:
            search_field = st.selectbox(
                "Champ de recherche",
                ['city', 'weather', 'weather_description']
            )
        
        with col2:
            search_value = st.text_input("Valeur recherchée")
        
        if search_value:
            if search_field in df.columns:
                filtered_df = df[df[search_field].astype(str).str.contains(search_value, case=False, na=False)]
                st.write(f"**{len(filtered_df)} résultat(s) trouvé(s)**")
                
                if not filtered_df.empty:
                    display_cols_search = ['city', 'temperature', 'humidity', 'weather_description', 'timestamp']
                    filtered_df_display = filtered_df[display_cols_search].copy()
                    if '_id' in filtered_df.columns:
                        filtered_df_display.insert(0, '_id', filtered_df['_id'].astype(str))
                    
                    st.dataframe(filtered_df_display, use_container_width=True)
    else:
        st.warning("⚠️ Aucune donnée trouvée")
    
    crud.close()
    
except Exception as e:
    st.error(f"❌ Erreur: {str(e)}")
    st.exception(e)