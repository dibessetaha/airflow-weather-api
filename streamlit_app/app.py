import streamlit as st
import sys
import os

# Ajouter le dossier scripts au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from crud_operations import WeatherCRUD

# Configuration de la page
st.set_page_config(
    page_title="Weather Data Manager",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Style CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        padding: 1rem;
    }
    .stat-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">🌦️ Weather Data Manager</p>', unsafe_allow_html=True)

st.markdown("""
### Bienvenue sur le gestionnaire de données météo

Cette application vous permet de :
- 📊 Visualiser les statistiques météo
- 🔍 Explorer les données collectées
- ✏️ Gérer les enregistrements (CRUD)
- 📈 Analyser les tendances

**Navigation** : Utilisez le menu latéral pour accéder aux différentes pages.
""")

# Statistiques rapides
st.markdown("---")
st.subheader("📊 Aperçu Rapide")

try:
    crud = WeatherCRUD()
    stats = crud.get_statistics()
    
    if stats:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Enregistrements",
                value=f"{stats.get('total_records', 0):,}"
            )
        
        with col2:
            st.metric(
                label="Température Moyenne",
                value=f"{stats.get('avg_temp', 0):.1f}°C"
            )
        
        with col3:
            st.metric(
                label="Humidité Moyenne",
                value=f"{stats.get('avg_humidity', 0):.0f}%"
            )
        
        with col4:
            temp_range = stats.get('max_temp', 0) - stats.get('min_temp', 0)
            st.metric(
                label="Écart de Température",
                value=f"{temp_range:.1f}°C"
            )
    
    crud.close()
    
except Exception as e:
    st.error(f"❌ Erreur de connexion à MongoDB: {str(e)}")
    st.info("💡 Vérifiez que votre fichier .env contient les bonnes informations de connexion")

# Instructions
st.markdown("---")
st.subheader("🚀 Pour Commencer")

col1, col2 = st.columns(2)

with col1:
    st.info("""
    **📊 Dashboard**
    - Visualisez les statistiques globales
    - Graphiques de température
    - Comparaison entre villes
    """)

with col2:
    st.info("""
    **✏️ CRUD Operations**
    - Créer de nouveaux enregistrements
    - Modifier les données existantes
    - Supprimer des enregistrements
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    Développé par <b>DIBESSE Taha</b> | TP NoSQL - CESI M1 | Formateur: DIALLO ALIMOU
</div>
""", unsafe_allow_html=True)