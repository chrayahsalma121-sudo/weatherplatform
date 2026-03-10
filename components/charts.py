# components/charts.py — Graphiques interactifs avec Plotly

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import io

from config import VARIABLE_COLORS

PLOTLY_TEMPLATE = "plotly_dark"


def _get_color(var: str) -> str:
    return VARIABLE_COLORS.get(var, "#00D4FF")


def create_time_series_chart(df: pd.DataFrame, variable: str, label: str, city: str) -> go.Figure:
    """Graphique de série temporelle pour une variable."""
    color = _get_color(variable)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df[variable],
            mode="lines",
            name=label,
            line=dict(color=color, width=2.5),
            fill="tozeroy",
            fillcolor="rgba(0,212,255,0.1)",
            hovertemplate=f"<b>{label}</b><br>%{{x|%d/%m %H:%M}}<br>Valeur: %{{y:.1f}}<extra></extra>",
        )
    )

    mean_val = df[variable].mean()
    fig.add_hline(
        y=mean_val,
        line_dash="dash",
        line_color="rgba(255,255,255,0.4)",
        annotation_text=f"Moy: {mean_val:.1f}",
        annotation_position="right",
    )

    fig.update_layout(
        title=dict(text=f"<b>{label}</b> — {city}", font=dict(size=16)),
        xaxis_title="Date / Heure",
        yaxis_title=label,
        template=PLOTLY_TEMPLATE,
        height=380,
        margin=dict(l=50, r=50, t=60, b=50),
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0.3)",
    )

    return fig


def create_multi_variable_chart(
    df: pd.DataFrame, variables: list, labels: dict
) -> go.Figure:
    """Graphique multi-variables avec sous-graphiques."""
    if len(variables) < 2:
        return None

    fig = make_subplots(
        rows=len(variables),
        cols=1,
        shared_xaxes=True,
        subplot_titles=[labels.get(v, v) for v in variables],
        vertical_spacing=0.05,
    )

    for i, var in enumerate(variables, 1):
        if var in df.columns:
            color = _get_color(var)
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[var],
                    name=labels.get(var, var),
                    line=dict(color=color, width=2),
                    hovertemplate=f"%{{y:.1f}}<extra>{labels.get(var, var)}</extra>",
                ),
                row=i,
                col=1,
            )

    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        height=200 * len(variables),
        showlegend=True,
        hovermode="x unified",
        margin=dict(l=50, r=50, t=40, b=50),
        paper_bgcolor="rgba(0,0,0,0)",
    )

    return fig


def create_daily_bar_chart(
    daily_stats: pd.DataFrame, variable: str, label: str
) -> go.Figure:
    """Graphique à barres des statistiques journalières."""
    color = _get_color(variable)

    fig = go.Figure()

    col_mean = f"{variable}_mean"
    col_min = f"{variable}_min"
    col_max = f"{variable}_max"

    if col_mean in daily_stats.columns:
        fig.add_trace(
            go.Bar(
                x=daily_stats.index,
                y=daily_stats[col_mean],
                name="Moyenne",
                marker_color=color,
                opacity=0.8,
            )
        )

    if col_min in daily_stats.columns and col_max in daily_stats.columns:
        fig.add_trace(
            go.Scatter(
                x=daily_stats.index,
                y=daily_stats[col_max],
                mode="lines+markers",
                name="Max",
                line=dict(color="#FF6B6B", width=2, dash="dot"),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=daily_stats.index,
                y=daily_stats[col_min],
                mode="lines+markers",
                name="Min",
                line=dict(color="#74B9FF", width=2, dash="dot"),
            )
        )

    fig.update_layout(
        title=dict(
            text=f"<b>{label}</b> — Statistiques Journalières", font=dict(size=15)
        ),
        template=PLOTLY_TEMPLATE,
        height=360,
        barmode="overlay",
        margin=dict(l=50, r=50, t=60, b=50),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0.3)",
    )

    return fig


def create_heatmap(df: pd.DataFrame, variable: str, label: str) -> go.Figure:
    """Heatmap heure x jour pour une variable."""
    if variable not in df.columns:
        return None

    df_copy = df[[variable]].copy()
    df_copy["date"] = df_copy.index.date
    df_copy["hour"] = df_copy.index.hour

    pivot = df_copy.pivot_table(
        values=variable, index="hour", columns="date", aggfunc="mean"
    )
    pivot.columns = [str(c) for c in pivot.columns]

    fig = go.Figure(
        data=go.Heatmap(
            z=pivot.values,
            x=pivot.columns,
            y=[f"{h:02d}h" for h in pivot.index],
            colorscale="RdYlBu_r" if variable == "temperature_2m" else "Blues",
            hoverongaps=False,
            hovertemplate="Jour: %{x}<br>Heure: %{y}<br>Valeur: %{z:.1f}<extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(
            text=f"<b>Heatmap — {label}</b> (Heure × Jour)", font=dict(size=15)
        ),
        template=PLOTLY_TEMPLATE,
        height=380,
        margin=dict(l=60, r=50, t=60, b=50),
        paper_bgcolor="rgba(0,0,0,0)",
    )

    return fig


def create_wind_histogram(df: pd.DataFrame) -> go.Figure:
    """Distribution de la vitesse du vent."""
    fig = go.Figure()

    if "wind_speed_10m" in df.columns:
        fig.add_trace(
            go.Histogram(
                x=df["wind_speed_10m"],
                nbinsx=20,
                name="Vitesse du vent",
                marker_color="#96CEB4",
                opacity=0.8,
            )
        )

    fig.update_layout(
        title="Distribution de la vitesse du vent",
        template=PLOTLY_TEMPLATE,
        height=350,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0.3)",
    )

    return fig


def fig_to_png(fig: go.Figure) -> bytes:
    """Convertit une figure Plotly en bytes PNG pour le PDF."""
    try:
        return fig.to_image(format="png", width=900, height=400, scale=1.5)
    except Exception:
        return None
