# utils/data_processing.py — Traitement des données météo avec Pandas

import pandas as pd
import numpy as np


def parse_weather_response(data: dict, variables: list) -> pd.DataFrame:
    """
    Parse la réponse API en DataFrame Pandas structuré.

    Args:
        data: Réponse JSON de l'API
        variables: Variables météo demandées

    Returns:
        DataFrame avec index temporel
    """
    if not data or "hourly" not in data:
        return pd.DataFrame()

    hourly = data["hourly"]

    df = pd.DataFrame({"datetime": pd.to_datetime(hourly["time"])})

    for var in variables:
        if var in hourly:
            df[var] = hourly[var]

    df.set_index("datetime", inplace=True)
    df.index = pd.to_datetime(df.index)

    return df


def compute_daily_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule les statistiques journalières.

    Returns:
        DataFrame avec stats par jour (min, max, mean)
    """
    if df.empty:
        return pd.DataFrame()

    daily = df.resample("D").agg(["min", "max", "mean"]).round(2)
    daily.index = daily.index.strftime("%Y-%m-%d")
    daily.columns = ["_".join(col) for col in daily.columns]

    return daily


def compute_summary_stats(df: pd.DataFrame) -> dict:
    """
    Calcule les statistiques résumées pour le tableau de bord.

    Returns:
        dict avec les métriques clés
    """
    if df.empty:
        return {}

    stats = {}

    for col in df.columns:
        stats[col] = {
            "min": round(df[col].min(), 2),
            "max": round(df[col].max(), 2),
            "mean": round(df[col].mean(), 2),
            "std": round(df[col].std(), 2),
            "current": round(df[col].iloc[0], 2) if len(df) > 0 else None,
        }

    return stats


def filter_by_date_range(df: pd.DataFrame, start_date, end_date) -> pd.DataFrame:
    """Filtre le DataFrame par plage de dates."""
    if df.empty:
        return df

    mask = (df.index >= pd.Timestamp(start_date)) & (df.index <= pd.Timestamp(end_date))
    return df.loc[mask]


def resample_data(df: pd.DataFrame, freq: str = "H") -> pd.DataFrame:
    """
    Rééchantillonne les données selon la fréquence choisie.

    Args:
        freq: 'H' (horaire), '3H', '6H', 'D' (journalier)
    """
    if df.empty:
        return df

    return df.resample(freq).mean().round(2)


def add_heat_index(df: pd.DataFrame) -> pd.DataFrame:
    """Calcule l'indice de chaleur si température et humidité sont disponibles."""
    if "temperature_2m" in df.columns and "relative_humidity_2m" in df.columns:
        T = df["temperature_2m"]
        H = df["relative_humidity_2m"]
        df["heat_index"] = (
            -8.78469475556
            + 1.61139411 * T
            + 2.33854883889 * H
            - 0.14611605 * T * H
            - 0.012308094 * T**2
            - 0.0164248277778 * H**2
        ).round(2)
    return df
