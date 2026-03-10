# utils/api.py — Gestion des appels à Open-Meteo API

import requests
import requests_cache
from retry_requests import retry
import streamlit as st

# Setup cache & retry
requests_cache.install_cache('.weather_cache', expire_after=3600)
session = retry(requests_cache.CachedSession('.weather_cache'), retries=5, backoff_factor=0.2)


def fetch_weather_data(lat: float, lon: float, variables: list, days: int = 7) -> dict:
    """
    Récupère les données météo depuis Open-Meteo API.

    Args:
        lat: Latitude
        lon: Longitude
        variables: Liste des variables météo à récupérer
        days: Nombre de jours de prévision (1-16)

    Returns:
        dict avec les données météo
    """
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(variables),
        "forecast_days": days,
        "timezone": "auto",
        "wind_speed_unit": "kmh",
    }

    try:
        response = session.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Erreur de connexion. Vérifiez votre connexion internet.")
        return None
    except requests.exceptions.Timeout:
        st.error("⏱️ Timeout: Le serveur met trop de temps à répondre.")
        return None
    except requests.exceptions.HTTPError as e:
        st.error(f"❌ Erreur HTTP: {e}")
        return None


def fetch_current_weather(lat: float, lon: float) -> dict:
    """Récupère la météo actuelle."""
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "wind_speed_10m",
            "weather_code",
            "precipitation",
            "surface_pressure",
        ],
        "timezone": "auto",
    }

    try:
        response = session.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json()
    except Exception:
        return None


def get_weather_description(code: int) -> str:
    """Convertit le code météo WMO en description."""
    codes = {
        0: "☀️ Ciel dégagé",
        1: "🌤️ Principalement dégagé",
        2: "⛅ Partiellement nuageux",
        3: "☁️ Couvert",
        45: "🌫️ Brouillard",
        48: "🌫️ Brouillard givrant",
        51: "🌦️ Bruine légère",
        53: "🌦️ Bruine modérée",
        55: "🌧️ Bruine dense",
        61: "🌧️ Pluie légère",
        63: "🌧️ Pluie modérée",
        65: "🌧️ Pluie forte",
        71: "🌨️ Neige légère",
        73: "🌨️ Neige modérée",
        75: "❄️ Neige forte",
        80: "🌦️ Averses légères",
        81: "🌧️ Averses modérées",
        82: "⛈️ Averses violentes",
        85: "🌨️ Averses de neige",
        95: "⛈️ Orage",
        96: "⛈️ Orage avec grêle",
        99: "⛈️ Orage violent avec grêle",
    }
    return codes.get(code, "🌡️ Conditions variables")
