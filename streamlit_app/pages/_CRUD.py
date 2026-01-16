import streamlit as st
import sys
import os
from datetime import datetime
from bson.objectid import ObjectId

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))
from crud_operations import WeatherCRUD

st.set_page_config(page_title="CRUD", page_icon="✏️", layout="wide")

st.title("✏️ Gestion des Données (CRUD)")

try:
    crud = WeatherCRUD()
    
    # Tabs pour les opérations CRUD
    tab1, tab2, tab3, tab4 = st.tabs(["➕ Créer", "📖 Lire", "✏️ Modifier", "🗑️ Supprimer"])
    
    # ========== CREATE ==========
    with tab1:
        st.header("➕ Créer un nouvel enregistrement")
        
        col1, col2 = st.columns(2)
        
        with col1:
            city = st.text_input("Ville", value="Paris")
            country = st.text_input("Pays (code)", value="FR")
            temperature = st.number_input("Température (°C)", value=20.0, step=0.1)
            feels_like = st.number_input("Ressenti (°C)", value=19.0, step=0.1)
            temp_min = st.number_input("Temp. Min (°C)", value=18.0, step=0.1)
            temp_max = st.number_input("Temp. Max (°C)", value=22.0, step=0.1)
        
        with col2:
            pressure = st.number_input("Pression (hPa)", value=1013, step=1)
            humidity = st.number_input("Humidité (%)", value=65, min_value=0, max_value=100, step=1)
            wind_speed = st.number_input("Vitesse du vent (m/s)", value=3.5, step=0.1)
            clouds = st.number_input("Nuages (%)", value=50, min_value=0, max_value=100, step=1)
            weather = st.selectbox("Météo", ["Clear", "Clouds", "Rain", "Snow", "Drizzle", "Thunderstorm"])
            weather_description = st.text_input("Description", value="ciel dégagé")
        
        if st.button("✅ Créer l'enregistrement", type="primary"):
            new_record = {
                'city': city,
                'country': country,
                'temperature': float(temperature),
                'feels_like': float(feels_like),
                'temp_min': float(temp_min),
                'temp_max': float(temp_max),
                'pressure': int(pressure),
                'humidity': int(humidity),
                'wind_speed': float(wind_speed),
                'clouds': int(clouds),
                'weather': weather,
                'weather_description': weather_description,
                'timestamp': datetime.now(),
                'api_timestamp': datetime.now(),
                'temp_range': float(temp_max) - float(temp_min),
                'is_hot': float(temperature) > 25,
                'is_cold': float(temperature) < 10,
                'is_humid': int(humidity) > 70,
                'data_quality': 'manual_entry',
                'processed_at': datetime.now()
            }
            
            try:
                record_id = crud.create_weather_record(new_record)
                st.success(f"✅ Enregistrement créé avec succès! ID: {record_id}")
            except Exception as e:
                st.error(f"❌ Erreur lors de la création: {str(e)}")
    
    # ========== READ ==========
    with tab2:
        st.header("📖 Consulter les enregistrements")
        
        read_option = st.radio(
            "Mode de consultation",
            ["Tous les enregistrements", "Par ville", "Par ID"]
        )
        
        if read_option == "Tous les enregistrements":
            limit = st.slider("Nombre d'enregistrements", 10, 500, 100)
            records = crud.get_all_records(limit=limit)
            
            if records:
                st.write(f"**{len(records)} enregistrements**")
                
                import pandas as pd
                df = pd.DataFrame(records)
                df['_id'] = df['_id'].astype(str)
                
                st.dataframe(
                    df[['_id', 'city', 'temperature', 'humidity', 'weather', 'timestamp']],
                    use_container_width=True
                )
        
        elif read_option == "Par ville":
            city_stats = crud.get_by_city_stats()
            cities = [stat['_id'] for stat in city_stats]
            
            selected_city = st.selectbox("Choisir une ville", cities)
            
            if selected_city:
                records = crud.get_by_city(selected_city)
                
                if records:
                    st.write(f"**{len(records)} enregistrements pour {selected_city}**")
                    
                    import pandas as pd
                    df = pd.DataFrame(records)
                    df['_id'] = df['_id'].astype(str)
                    
                    st.dataframe(df, use_container_width=True)
        
        elif read_option == "Par ID":
            record_id = st.text_input("ID de l'enregistrement")
            
            if st.button("🔍 Rechercher"):
                if record_id:
                    try:
                        record = crud.get_by_id(record_id)
                        
                        if record:
                            st.success("✅ Enregistrement trouvé!")
                            st.json(record, expanded=True)
                        else:
                            st.warning("⚠️ Aucun enregistrement trouvé avec cet ID")
                    except Exception as e:
                        st.error(f"❌ Erreur: {str(e)}")
    
    # ========== UPDATE ==========
    with tab3:
        st.header("✏️ Modifier un enregistrement")
        
        update_id = st.text_input("ID de l'enregistrement à modifier")
        
        if update_id:
            try:
                record = crud.get_by_id(update_id)
                
                if record:
                    st.success("✅ Enregistrement trouvé!")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        new_temp = st.number_input(
                            "Nouvelle température",
                            value=float(record.get('temperature', 20)),
                            step=0.1
                        )
                        new_humidity = st.number_input(
                            "Nouvelle humidité",
                            value=int(record.get('humidity', 65)),
                            min_value=0,
                            max_value=100
                        )
                    
                    with col2:
                        new_weather = st.selectbox(
                            "Nouvelle météo",
                            ["Clear", "Clouds", "Rain", "Snow", "Drizzle", "Thunderstorm"],
                            index=["Clear", "Clouds", "Rain", "Snow", "Drizzle", "Thunderstorm"].index(
                                record.get('weather', 'Clear')
                            )
                        )
                        new_description = st.text_input(
                            "Nouvelle description",
                            value=record.get('weather_description', '')
                        )
                    
                    if st.button("💾 Enregistrer les modifications", type="primary"):
                        update_data = {
                            'temperature': float(new_temp),
                            'humidity': int(new_humidity),
                            'weather': new_weather,
                            'weather_description': new_description
                        }
                        
                        success = crud.update_record(update_id, update_data)
                        
                        if success:
                            st.success("✅ Enregistrement mis à jour avec succès!")
                            st.rerun()
                        else:
                            st.error("❌ Échec de la mise à jour")
                else:
                    st.warning("⚠️ Aucun enregistrement trouvé avec cet ID")
            except Exception as e:
                st.error(f"❌ Erreur: {str(e)}")
    
    # ========== DELETE ==========
    with tab4:
        st.header("🗑️ Supprimer des enregistrements")
        
        st.warning("⚠️ Attention: La suppression est irréversible!")
        
        delete_option = st.radio(
            "Mode de suppression",
            ["Par ID", "Par ville", "Anciens enregistrements"]
        )
        
        if delete_option == "Par ID":
            delete_id = st.text_input("ID de l'enregistrement à supprimer")
            
            if st.button("🗑️ Supprimer", type="secondary"):
                if delete_id:
                    confirm = st.checkbox("Je confirme vouloir supprimer cet enregistrement")
                    
                    if confirm:
                        try:
                            success = crud.delete_record(delete_id)
                            
                            if success:
                                st.success("✅ Enregistrement supprimé avec succès!")
                            else:
                                st.error("❌ Échec de la suppression")
                        except Exception as e:
                            st.error(f"❌ Erreur: {str(e)}")
        
        elif delete_option == "Par ville":
            city_stats = crud.get_by_city_stats()
            cities = [stat['_id'] for stat in city_stats]
            
            selected_city = st.selectbox("Ville à supprimer", cities)
            
            if selected_city:
                count = next((s['count'] for s in city_stats if s['_id'] == selected_city), 0)
                st.warning(f"⚠️ {count} enregistrements seront supprimés pour {selected_city}")
                
                if st.button("🗑️ Supprimer tous les enregistrements de cette ville", type="secondary"):
                    confirm = st.checkbox(f"Je confirme vouloir supprimer {count} enregistrements")
                    
                    if confirm:
                        deleted_count = crud.delete_by_city(selected_city)
                        st.success(f"✅ {deleted_count} enregistrements supprimés!")
                        st.rerun()
        
        elif delete_option == "Anciens enregistrements":
            days = st.number_input("Supprimer les enregistrements de plus de X jours", value=30, min_value=1)
            
            if st.button(f"🗑️ Supprimer les enregistrements > {days} jours", type="secondary"):
                confirm = st.checkbox(f"Je confirme vouloir supprimer les enregistrements de plus de {days} jours")
                
                if confirm:
                    deleted_count = crud.delete_old_records(days_old=days)
                    st.success(f"✅ {deleted_count} anciens enregistrements supprimés!")
                    st.rerun()
    
    crud.close()
    
except Exception as e:
    st.error(f"❌ Erreur: {str(e)}")
    st.exception(e)