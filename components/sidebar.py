# components/sidebar.py — Panneau de contrôle latéral

import streamlit as st
from config import CITIES, WEATHER_VARIABLES


def render_sidebar() -> dict:
    """
    Affiche le panneau de configuration et retourne les paramètres choisis.

    Returns:
        dict avec city, lat, lon, variables, days, resample_freq, chart_type, load
    """
    st.sidebar.markdown(
        """
    <div style='text-align:center; padding: 10px 0 20px 0;'>
        <span style='font-size:3rem;'>🌤️</span>
        <h2 style='color:#60A5FA; margin:0; font-size:1.3rem;'>Météo Personnalisée</h2>
        <p style='color:#94A3B8; font-size:0.8rem; margin:4px 0 0 0;'>Open-Meteo API</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown("### 📍 Localisation")

    location_mode = st.sidebar.radio(
        "Mode de saisie",
        ["Ville prédéfinie", "Coordonnées GPS"],
        horizontal=True,
    )

    lat, lon, city_name = 33.5731, -7.5898, "Casablanca"

    if location_mode == "Ville prédéfinie":
        city_name = st.sidebar.selectbox(
            "Choisir une ville", list(CITIES.keys()), index=0
        )
        lat = CITIES[city_name]["lat"]
        lon = CITIES[city_name]["lon"]
        st.sidebar.info(f"📌 Lat: {lat} | Lon: {lon}")
    else:
        col1, col2 = st.sidebar.columns(2)
        lat = col1.number_input(
            "Latitude", value=33.57, min_value=-90.0, max_value=90.0, step=0.01
        )
        lon = col2.number_input(
            "Longitude", value=-7.59, min_value=-180.0, max_value=180.0, step=0.01
        )
        city_name = st.sidebar.text_input("Nom (affichage)", value="Ma Ville")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📅 Période")

    days = st.sidebar.slider(
        "Jours de prévision",
        min_value=1,
        max_value=16,
        value=7,
        help="Open-Meteo offre jusqu'à 16 jours de prévision",
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Variables Météo")

    selected_labels = st.sidebar.multiselect(
        "Choisir les variables",
        options=list(WEATHER_VARIABLES.keys()),
        default=[
            "Température (°C)",
            "Humidité (%)",
            "Précipitations (mm)",
            "Vitesse du vent (km/h)",
        ],
    )

    selected_variables = [WEATHER_VARIABLES[l] for l in selected_labels]

    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⚙️ Options d'affichage")

    resample_options = {
        "Horaire (1h)": "h",
        "Toutes les 3h": "3h",
        "Toutes les 6h": "6h",
        "Journalier": "D",
    }

    resample_label = st.sidebar.selectbox(
        "Résolution temporelle", list(resample_options.keys())
    )
    resample_freq = resample_options[resample_label]

    chart_type = st.sidebar.selectbox(
        "Type de graphique principal",
        ["Série temporelle", "Barres journalières", "Heatmap"],
    )

    st.sidebar.markdown("---")

    load_btn = st.sidebar.button(
        "🔄 Charger les données",
        use_container_width=True,
        type="primary",
    )

    st.sidebar.markdown(
        """
    <div style='margin-top:20px; padding:10px; background:rgba(96,165,250,0.1);
         border-radius:8px; border:1px solid rgba(96,165,250,0.2);'>
        <p style='color:#94A3B8; font-size:0.75rem; margin:0; text-align:center;'>
            ⚡ Données: <a href='https://open-meteo.com' style='color:#60A5FA;'>open-meteo.com</a><br>
            Cache: 1 heure
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    return {
        "city": city_name,
        "lat": lat,
        "lon": lon,
        "variables": selected_variables,
        "variable_labels": {WEATHER_VARIABLES[l]: l for l in selected_labels},
        "days": days,
        "resample_freq": resample_freq,
        "chart_type": chart_type,
        "load": load_btn,
    }
