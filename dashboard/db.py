"""
db.py — Connexion à PostgreSQL et requêtes pour le dashboard
"""

import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Charge le .env à la racine du projet
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)


def get_engine():
    """Crée une connexion SQLAlchemy vers PostgreSQL (host local, hors Docker)."""
    db_url = (
        f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )
    return create_engine(db_url)


def load_daily_weather(locations=None, date_start=None, date_end=None) -> pd.DataFrame:
    """Charge la table de faits journalière, avec filtres optionnels."""
    query = "SELECT * FROM fct_weather_daily WHERE 1=1"
    params = {}

    if locations:
        query += " AND location = ANY(%(locations)s)"
        params["locations"] = locations
    if date_start:
        query += " AND observation_date >= %(date_start)s"
        params["date_start"] = date_start
    if date_end:
        query += " AND observation_date <= %(date_end)s"
        params["date_end"] = date_end

    query += " ORDER BY observation_date ASC"

    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df


def get_available_locations() -> list:
    """Liste les localisations distinctes présentes en base."""
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql("SELECT DISTINCT location FROM fct_weather_daily ORDER BY location", conn)
    return df["location"].tolist()


def get_last_refresh() -> str:
    """Récupère le timestamp du dernier chargement RAW (fraîcheur des données)."""
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql("SELECT MAX(loaded_at) as last_loaded FROM raw_weather", conn)
    val = df["last_loaded"].iloc[0]
    return val.strftime("%d/%m/%Y %H:%M") if val is not None else "Inconnu"

def load_daily_weather_energy(locations=None, date_start=None, date_end=None) -> pd.DataFrame:
    """Charge le mart combiné météo/énergie, avec filtres optionnels."""
    query = "SELECT * FROM fct_weather_energy_daily WHERE 1=1"
    params = {}

    if locations:
        query += " AND location = ANY(%(locations)s)"
        params["locations"] = locations
    if date_start:
        query += " AND observation_date >= %(date_start)s"
        params["date_start"] = date_start
    if date_end:
        query += " AND observation_date <= %(date_end)s"
        params["date_end"] = date_end

    query += " ORDER BY observation_date ASC"

    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df