# config.py — Configuration globale de l'application

APP_TITLE = "🌤️ Prévision Météo Personnalisée"
APP_ICON = "🌤️"

# Villes prédéfinies
CITIES = {
    "Casablanca": {"lat": 33.5731, "lon": -7.5898},
    "Paris": {"lat": 48.8566, "lon": 2.3522},
    "London": {"lat": 51.5074, "lon": -0.1278},
    "New York": {"lat": 40.7128, "lon": -74.0060},
    "Tokyo": {"lat": 35.6895, "lon": 139.6917},
    "Dubai": {"lat": 25.2048, "lon": 55.2708},
    "Marrakech": {"lat": 31.6295, "lon": -7.9811},
    "Rabat": {"lat": 34.0132, "lon": -6.8326},
    "Madrid": {"lat": 40.4168, "lon": -3.7038},
    "Berlin": {"lat": 52.5200, "lon": 13.4050},
}

# Variables météo disponibles
WEATHER_VARIABLES = {
    "Température (°C)": "temperature_2m",
    "Humidité (%)": "relative_humidity_2m",
    "Précipitations (mm)": "precipitation",
    "Vitesse du vent (km/h)": "wind_speed_10m",
    "Pression (hPa)": "surface_pressure",
    "Couverture nuageuse (%)": "cloud_cover",
    "Indice UV": "uv_index",
}

# Couleurs par variable
VARIABLE_COLORS = {
    "temperature_2m": "#FF6B35",
    "relative_humidity_2m": "#4ECDC4",
    "precipitation": "#45B7D1",
    "wind_speed_10m": "#96CEB4",
    "surface_pressure": "#FFEAA7",
    "cloud_cover": "#DDA0DD",
    "uv_index": "#FFD700",
}

API_BASE_URL = "https://api.open-meteo.com/v1/forecast"
