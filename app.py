# app.py — Application principale Streamlit

import streamlit as st
import pandas as pd
from datetime import datetime

from config import APP_TITLE, APP_ICON
from utils.api import fetch_weather_data, fetch_current_weather, get_weather_description
from utils.data_processing import (
    parse_weather_response,
    compute_daily_stats,
    compute_summary_stats,
    resample_data,
)
from utils.export import export_to_csv, export_to_pdf
from components.charts import (
    create_time_series_chart,
    create_multi_variable_chart,
    create_daily_bar_chart,
    create_heatmap,
    fig_to_png,
)
from components.sidebar import render_sidebar

# ── Configuration de la page ──
st.set_page_config(
    page_title="Météo Personnalisée",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS Personnalisé ──
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .metric-card {
        background: linear-gradient(135deg, rgba(30,41,59,0.9), rgba(15,23,42,0.9));
        border: 1px solid rgba(96,165,250,0.2);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        backdrop-filter: blur(10px);
    }

    .section-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: #60A5FA;
        border-left: 4px solid #60A5FA;
        padding-left: 12px;
        margin: 24px 0 16px 0;
    }

    .stDownloadButton > button {
        background: linear-gradient(135deg, #1D4ED8, #7C3AED) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }

    .stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(99,102,241,0.4) !important;
    }

    div[data-testid="metric-container"] {
        background: rgba(30,41,59,0.6);
        border: 1px solid rgba(96,165,250,0.15);
        border-radius: 12px;
        padding: 16px;
    }

    .stTabs [data-baseweb="tab"] {
        color: #94A3B8 !important;
        font-weight: 500 !important;
    }

    .stTabs [aria-selected="true"] {
        color: #60A5FA !important;
        border-bottom-color: #60A5FA !important;
    }

    .weather-header {
        background: linear-gradient(135deg, rgba(29,78,216,0.3), rgba(124,58,237,0.3));
        border: 1px solid rgba(96,165,250,0.3);
        border-radius: 20px;
        padding: 28px 36px;
        margin-bottom: 28px;
    }
</style>
""",
    unsafe_allow_html=True,
)


def render_current_weather_card(current_data: dict, city: str):
    """Affiche la carte météo actuelle."""
    if not current_data or "current" not in current_data:
        return

    curr = current_data["current"]
    code = curr.get("weather_code", 0)
    desc = get_weather_description(code)

    st.markdown(
        f"""
    <div class="weather-header">
        <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:16px;">
            <div>
                <h1 style="margin:0; font-size:2.5rem; color:white; font-weight:700;">{city}</h1>
                <p style="margin:4px 0 0 0; color:#94A3B8; font-size:1.1rem;">{desc}</p>
                <p style="margin:4px 0 0 0; color:#64748B; font-size:0.85rem;">
                    📅 {datetime.now().strftime('%A %d %B %Y, %H:%M')}
                </p>
            </div>
            <div style="text-align:right;">
                <div style="font-size:3.5rem; font-weight:700;
                     background:linear-gradient(135deg,#60A5FA,#A78BFA);
                     -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
                    {curr.get('temperature_2m', 'N/A')}°C
                </div>
            </div>
        </div>
        <div style="display:flex; gap:24px; margin-top:16px; flex-wrap:wrap;">
            <span style="color:#94A3B8; font-size:0.9rem;">
                💧 Humidité: <b style="color:white;">{curr.get('relative_humidity_2m','N/A')}%</b>
            </span>
            <span style="color:#94A3B8; font-size:0.9rem;">
                💨 Vent: <b style="color:white;">{curr.get('wind_speed_10m','N/A')} km/h</b>
            </span>
            <span style="color:#94A3B8; font-size:0.9rem;">
                🌧️ Précipitations: <b style="color:white;">{curr.get('precipitation','N/A')} mm</b>
            </span>
            <span style="color:#94A3B8; font-size:0.9rem;">
                🔵 Pression: <b style="color:white;">{curr.get('surface_pressure','N/A')} hPa</b>
            </span>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


def render_metrics(summary: dict, variable_labels: dict):
    """Affiche les métriques KPI."""
    if not summary:
        return

    st.markdown(
        '<div class="section-title">📈 Indicateurs Clés</div>', unsafe_allow_html=True
    )

    vars_to_show = list(summary.items())[:4]
    cols = st.columns(len(vars_to_show))

    for col, (var, stats) in zip(cols, vars_to_show):
        label = variable_labels.get(var, var)
        with col:
            col.metric(
                label=label,
                value=f"{stats['mean']:.1f}",
                delta=f"Max: {stats['max']} | Min: {stats['min']}",
            )


def render_charts(df: pd.DataFrame, daily_stats: pd.DataFrame, params: dict):
    """Affiche les graphiques dans des onglets."""
    variables = params["variables"]
    variable_labels = params["variable_labels"]
    chart_type = params["chart_type"]
    city = params["city"]

    available = [v for v in variables if v in df.columns]
    if not available:
        st.warning("Aucune variable disponible pour les graphiques.")
        return []

    tab_names = ["📊 " + variable_labels.get(v, v) for v in available]
    tab_names.append("🔗 Vue Combinée")
    tabs = st.tabs(tab_names)

    chart_images = []

    for i, var in enumerate(available):
        with tabs[i]:
            if chart_type == "Série temporelle":
                fig = create_time_series_chart(
                    df, var, variable_labels.get(var, var), city
                )
            elif chart_type == "Barres journalières":
                fig = create_daily_bar_chart(
                    daily_stats, var, variable_labels.get(var, var)
                )
            else:
                fig = create_heatmap(df, var, variable_labels.get(var, var))

            if fig:
                st.plotly_chart(fig, use_container_width=True)
                img = fig_to_png(fig)
                if img:
                    chart_images.append(img)

                with st.expander("📋 Statistiques détaillées"):
                    stats_df = df[[var]].describe().round(2)
                    st.dataframe(stats_df, use_container_width=True)

    with tabs[-1]:
        if len(available) >= 2:
            fig_multi = create_multi_variable_chart(df, available, variable_labels)
            if fig_multi:
                st.plotly_chart(fig_multi, use_container_width=True)
        else:
            st.info("Sélectionnez au moins 2 variables pour la vue combinée.")

    return chart_images


def render_data_table(df: pd.DataFrame, variable_labels: dict):
    """Affiche le tableau de données brutes."""
    st.markdown(
        '<div class="section-title">📋 Données Brutes</div>', unsafe_allow_html=True
    )

    df_display = df.copy()
    df_display.columns = [variable_labels.get(c, c) for c in df_display.columns]
    df_display.index = df_display.index.strftime("%Y-%m-%d %H:%M")
    df_display = df_display.round(2)

    st.dataframe(df_display, use_container_width=True, height=350)


def render_export_section(
    df: pd.DataFrame,
    daily_stats: pd.DataFrame,
    summary: dict,
    params: dict,
    chart_images: list,
):
    """Section d'export PDF et CSV."""
    st.markdown(
        '<div class="section-title">💾 Exporter les données</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        csv_data = export_to_csv(df, params["city"])
        st.download_button(
            label="📥 Télécharger CSV",
            data=csv_data,
            file_name=f"meteo_{params['city'].lower().replace(' ','_')}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col2:
        with st.spinner("Génération du PDF..."):
            try:
                pdf_data = export_to_pdf(
                    df=df,
                    daily_stats=daily_stats,
                    summary=summary,
                    city_name=params["city"],
                    variable_labels=params["variable_labels"],
                    chart_images=chart_images if chart_images else [],
                )
                st.download_button(
                    label="📄 Télécharger PDF",
                    data=pdf_data,
                    file_name=f"rapport_meteo_{params['city'].lower().replace(' ','_')}_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
            except Exception as e:
                st.error(f"Erreur PDF: {e}")

    with col3:
        st.info(
            f"📊 {len(df)} observations | {len(df.columns)} variables | {params['days']} jours"
        )


# ════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════


def main():
    params = render_sidebar()

    st.markdown(
        f"<h1 style='color:white; margin-bottom:4px;'>{APP_TITLE}</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='color:#94A3B8; margin-bottom:24px;'>Analyse et visualisation météorologique interactive • Open-Meteo API</p>",
        unsafe_allow_html=True,
    )

    if "df" not in st.session_state:
        st.session_state.df = None
        st.session_state.daily_stats = None
        st.session_state.summary = None
        st.session_state.current = None
        st.session_state.params = None

    if params["load"] or st.session_state.df is None:
        if not params["variables"]:
            st.warning("⚠️ Veuillez sélectionner au moins une variable météo.")
            st.stop()

        with st.spinner(f"⏳ Chargement des données pour {params['city']}..."):
            raw_data = fetch_weather_data(
                lat=params["lat"],
                lon=params["lon"],
                variables=params["variables"],
                days=params["days"],
            )
            current_data = fetch_current_weather(params["lat"], params["lon"])

        if raw_data is None:
            st.error("❌ Impossible de récupérer les données. Vérifiez votre connexion.")
            st.stop()

        df = parse_weather_response(raw_data, params["variables"])
        df = resample_data(df, params["resample_freq"])

        st.session_state.df = df
        st.session_state.daily_stats = compute_daily_stats(df)
        st.session_state.summary = compute_summary_stats(df)
        st.session_state.current = current_data
        st.session_state.params = params

        st.success(
            f"✅ {len(df)} observations chargées pour **{params['city']}**"
        )

    df = st.session_state.df
    daily_stats = st.session_state.daily_stats
    summary = st.session_state.summary
    current_data = st.session_state.current
    active_params = st.session_state.params or params

    if df is None or df.empty:
        st.info(
            "👈 Configurez vos paramètres dans le panneau gauche et cliquez sur **Charger les données**."
        )
        st.stop()

    render_current_weather_card(current_data, active_params["city"])
    render_metrics(summary, active_params["variable_labels"])

    st.markdown("---")

    st.markdown(
        '<div class="section-title">📊 Visualisations</div>', unsafe_allow_html=True
    )
    chart_images = render_charts(df, daily_stats, active_params)

    st.markdown("---")

    render_data_table(df, active_params["variable_labels"])

    st.markdown("---")

    render_export_section(df, daily_stats, summary, active_params, chart_images or [])


if __name__ == "__main__":
    main()
