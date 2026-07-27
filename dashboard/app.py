"""
app.py — Dashboard Streamlit : Weather / Energy Tracker
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from db import load_daily_weather, get_available_locations, get_last_refresh

# --- Configuration de la page ---
st.set_page_config(
    page_title="Weather & Energy Tracker",
    page_icon="🌦️",
    layout="wide",
)

st.title("🌦️ Weather & Energy Tracker")
st.caption("Pipeline automatisé Open-Meteo → PostgreSQL → dbt → Streamlit")

# --- Sidebar : filtres ---
st.sidebar.header("Filtres")

try:
    locations = get_available_locations()
except Exception as e:
    st.error(f"Impossible de se connecter à la base de données : {e}")
    st.stop()

if not locations:
    st.warning("Aucune donnée disponible pour le moment. Lance le pipeline Airflow au moins une fois.")
    st.stop()

selected_locations = st.sidebar.multiselect(
    "Localisation(s)",
    options=locations,
    default=locations,
)

date_range = st.sidebar.date_input(
    "Période",
    value=(),
    help="Laisse vide pour voir tout l'historique disponible",
)

st.sidebar.divider()
st.sidebar.caption(f"🔄 Dernière donnée chargée : {get_last_refresh()}")

# --- Chargement des données filtrées ---
date_start = date_range[0] if len(date_range) >= 1 else None
date_end = date_range[1] if len(date_range) == 2 else None

df = load_daily_weather(
    locations=selected_locations if selected_locations else None,
    date_start=date_start,
    date_end=date_end,
)

if df.empty:
    st.warning("Aucune donnée ne correspond aux filtres sélectionnés.")
    st.stop()

df["observation_date"] = pd.to_datetime(df["observation_date"])

# --- KPIs synthétiques ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Température moyenne", f"{df['avg_temperature_c'].mean():.1f} °C")
with col2:
    st.metric("Température max observée", f"{df['max_temperature_c'].max():.1f} °C")
with col3:
    st.metric("Cumul de précipitations", f"{df['total_precipitation_mm'].sum():.1f} mm")
with col4:
    nb_rainy_days = int(df["has_rain"].sum())
    st.metric("Jours de pluie", f"{nb_rainy_days} / {len(df)}")

st.divider()

# --- Onglets ---
tab_overview, tab_precip, tab_details = st.tabs(["📈 Vue d'ensemble", "🌧️ Précipitations", "🗂️ Données détaillées"])

with tab_overview:
    st.subheader("Évolution des températures")

    fig_temp = go.Figure()
    for loc in df["location"].unique():
        sub = df[df["location"] == loc]
        fig_temp.add_trace(go.Scatter(
            x=sub["observation_date"], y=sub["avg_temperature_c"],
            mode="lines+markers", name=f"{loc} — moyenne",
        ))
        fig_temp.add_trace(go.Scatter(
            x=sub["observation_date"], y=sub["max_temperature_c"],
            mode="lines", name=f"{loc} — max", line=dict(dash="dot"), opacity=0.5,
        ))
        fig_temp.add_trace(go.Scatter(
            x=sub["observation_date"], y=sub["min_temperature_c"],
            mode="lines", name=f"{loc} — min", line=dict(dash="dot"), opacity=0.5,
        ))

    fig_temp.update_layout(
        xaxis_title="Date", yaxis_title="Température (°C)",
        hovermode="x unified", height=450,
    )
    st.plotly_chart(fig_temp, use_container_width=True)

    st.subheader("Répartition des catégories de température")
    cat_counts = df["temperature_category"].value_counts().reset_index()
    cat_counts.columns = ["Catégorie", "Nombre de jours"]
    fig_cat = px.bar(cat_counts, x="Catégorie", y="Nombre de jours", color="Catégorie")
    st.plotly_chart(fig_cat, use_container_width=True)

with tab_precip:
    st.subheader("Précipitations journalières")

    fig_precip = px.bar(
        df, x="observation_date", y="total_precipitation_mm", color="location",
        labels={"total_precipitation_mm": "Précipitations (mm)", "observation_date": "Date"},
        barmode="group",
    )
    fig_precip.update_layout(height=400)
    st.plotly_chart(fig_precip, use_container_width=True)

    st.subheader("Humidité moyenne vs précipitations")
    fig_hum = px.scatter(
        df, x="avg_humidity_pct", y="total_precipitation_mm", color="location",
        size="avg_wind_speed_kmh", hover_data=["observation_date"],
        labels={"avg_humidity_pct": "Humidité moyenne (%)", "total_precipitation_mm": "Précipitations (mm)"},
    )
    st.plotly_chart(fig_hum, use_container_width=True)

with tab_details:
    st.subheader("Table de faits journalière (fct_weather_daily)")
    st.dataframe(
        df.sort_values("observation_date", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Télécharger en CSV",
        data=csv,
        file_name="weather_daily_export.csv",
        mime="text/csv",
    )