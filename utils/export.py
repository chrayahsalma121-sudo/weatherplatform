# utils/export.py — Export des données en PDF et CSV

import pandas as pd
import io
from datetime import datetime
from fpdf import FPDF


def export_to_csv(df: pd.DataFrame, city_name: str) -> bytes:
    """
    Exporte le DataFrame en CSV.

    Returns:
        bytes du fichier CSV
    """
    output = io.StringIO()

    output.write(f"# Données météo - {city_name}\n")
    output.write(f"# Exporté le: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    output.write(f"# Source: Open-Meteo API\n")
    output.write("#\n")

    df_export = df.copy()
    df_export.index.name = "Date/Heure"
    df_export.to_csv(output)

    return output.getvalue().encode("utf-8")


class WeatherPDF(FPDF):
    """Classe PDF personnalisée pour le rapport météo."""

    def __init__(self, city_name: str):
        super().__init__()
        self.city_name = city_name
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        self.set_fill_color(30, 100, 180)
        self.rect(0, 0, 210, 20, "F")
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(255, 255, 255)
        self.cell(0, 20, f"  Rapport Météorologique — {self.city_name}", ln=True)
        self.set_text_color(0, 0, 0)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(
            0,
            10,
            f"Source: Open-Meteo API | Page {self.page_no()} | {datetime.now().strftime('%Y-%m-%d')}",
            align="C",
        )


def export_to_pdf(
    df: pd.DataFrame,
    daily_stats: pd.DataFrame,
    summary: dict,
    city_name: str,
    variable_labels: dict,
    chart_images: list = None,
) -> bytes:
    """
    Génère un rapport PDF complet.

    Args:
        df: DataFrame horaire
        daily_stats: Statistiques journalières
        summary: Métriques résumées
        city_name: Nom de la ville
        variable_labels: Mapping variable -> label lisible
        chart_images: Liste de bytes PNG des graphiques (optionnel)

    Returns:
        bytes du PDF
    """
    pdf = WeatherPDF(city_name)
    pdf.add_page()

    # ── Titre & Date ──
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(30, 100, 180)
    pdf.cell(0, 12, "Rapport de Prévision Météorologique", ln=True, align="C")

    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(
        0,
        8,
        f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')} | {len(df)} observations",
        ln=True,
        align="C",
    )
    pdf.ln(8)

    # ── Statistiques Résumées ──
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(30, 100, 180)
    pdf.cell(0, 10, "Statistiques Globales", ln=True)
    pdf.set_draw_color(30, 100, 180)
    pdf.set_line_width(0.5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    col_width = 85
    row_height = 8

    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(230, 240, 255)
    pdf.set_text_color(30, 100, 180)

    pdf.cell(col_width, row_height, "Variable", border=1, fill=True)
    pdf.cell(25, row_height, "Min", border=1, fill=True, align="C")
    pdf.cell(25, row_height, "Max", border=1, fill=True, align="C")
    pdf.cell(25, row_height, "Moyenne", border=1, fill=True, align="C")
    pdf.cell(25, row_height, "Écart-type", border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(0, 0, 0)

    for i, (var, stats) in enumerate(summary.items()):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(245, 250, 255)
        else:
            pdf.set_fill_color(255, 255, 255)
        label = variable_labels.get(var, var)
        pdf.cell(col_width, row_height, f"  {label}", border=1, fill=fill)
        pdf.cell(25, row_height, str(stats["min"]), border=1, fill=fill, align="C")
        pdf.cell(25, row_height, str(stats["max"]), border=1, fill=fill, align="C")
        pdf.cell(25, row_height, str(stats["mean"]), border=1, fill=fill, align="C")
        pdf.cell(25, row_height, str(stats["std"]), border=1, fill=fill, align="C")
        pdf.ln()

    pdf.ln(10)

    # ── Statistiques Journalières ──
    if not daily_stats.empty:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(30, 100, 180)
        pdf.cell(0, 10, "Statistiques Journalières", ln=True)
        pdf.set_draw_color(30, 100, 180)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)

        cols_to_show = daily_stats.columns[:6].tolist()
        col_w = 25
        date_w = 30

        pdf.set_font("Helvetica", "B", 8)
        pdf.set_fill_color(230, 240, 255)
        pdf.set_text_color(30, 100, 180)
        pdf.cell(date_w, row_height, "Date", border=1, fill=True)

        for col in cols_to_show:
            label = col.replace("_mean", " moy.").replace("_min", " min").replace("_max", " max")
            label = label.replace("temperature_2m", "T°").replace("relative_humidity_2m", "Hum%")
            label = label.replace("precipitation", "Préc").replace("wind_speed_10m", "Vent")
            pdf.cell(col_w, row_height, label[:10], border=1, fill=True, align="C")
        pdf.ln()

        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(0, 0, 0)

        for i, (date, row) in enumerate(daily_stats.iterrows()):
            if pdf.get_y() > 260:
                pdf.add_page()
            fill = i % 2 == 0
            if fill:
                pdf.set_fill_color(245, 250, 255)
            else:
                pdf.set_fill_color(255, 255, 255)
            pdf.cell(date_w, row_height, str(date), border=1, fill=fill)
            for col in cols_to_show:
                val = row.get(col, "N/A")
                pdf.cell(
                    col_w,
                    row_height,
                    str(val) if pd.notna(val) else "N/A",
                    border=1,
                    fill=fill,
                    align="C",
                )
            pdf.ln()

    # ── Graphiques ──
    if chart_images:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(30, 100, 180)
        pdf.cell(0, 10, "Visualisations Graphiques", ln=True)
        pdf.set_draw_color(30, 100, 180)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(6)

        for img_bytes in chart_images:
            if pdf.get_y() > 160:
                pdf.add_page()
            img_io = io.BytesIO(img_bytes)
            pdf.image(img_io, x=10, w=190)
            pdf.ln(5)

    # ── Note finale ──
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(120, 120, 120)
    pdf.multi_cell(
        0,
        6,
        "Ce rapport a été généré automatiquement par l'outil de Prévision Météorologique Personnalisée. "
        "Les données proviennent de Open-Meteo API (open-meteo.com), service météorologique gratuit et open-source. "
        "Les prévisions sont à titre indicatif uniquement.",
    )

    return bytes(pdf.output())
