"""
extract.py — Ingestion des données météo depuis Open-Meteo
Récupère les données horaires du jour + contrôle qualité + sauvegarde en JSON brut (RAW)
"""

import requests
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

# --- Configuration ---
LATITUDE = 45.8992
LONGITUDE = 6.1294
LOCATION_NAME = "Annecy"

BASE_URL = "https://api.open-meteo.com/v1/forecast"
RAW_DATA_DIR = Path(__file__).parent.parent / "data" / "raw"

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


def fetch_weather_data() -> dict:
    """Interroge l'API Open-Meteo et retourne le JSON brut."""
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m",
            "weather_code"
        ],
        "timezone": "Europe/Paris",
        "past_days": 1,
        "forecast_days": 1
    }

    logger.info(f"Appel API Open-Meteo pour {LOCATION_NAME}...")
    response = requests.get(BASE_URL, params=params, timeout=15)
    response.raise_for_status()  # lève une exception si code HTTP != 200

    logger.info(f"Réponse reçue — status {response.status_code}")
    return response.json()


def validate_data(data: dict) -> bool:
    """Contrôle qualité basique sur la réponse de l'API."""
    required_keys = ["hourly", "latitude", "longitude"]
    for key in required_keys:
        if key not in data:
            logger.error(f"Champ manquant dans la réponse API : '{key}'")
            return False

    hourly = data["hourly"]
    expected_fields = ["time", "temperature_2m", "precipitation"]
    for field in expected_fields:
        if field not in hourly:
            logger.error(f"Champ horaire manquant : '{field}'")
            return False
        if len(hourly[field]) == 0:
            logger.error(f"Champ horaire vide : '{field}'")
            return False

    # Vérifie qu'il n'y a pas que des valeurs nulles sur la température
    temps = [t for t in hourly["temperature_2m"] if t is not None]
    if len(temps) == 0:
        logger.error("Toutes les températures sont nulles — donnée suspecte")
        return False

    logger.info(f"Validation OK — {len(hourly['time'])} points horaires reçus")
    return True


def save_raw_data(data: dict) -> Path:
    """Sauvegarde le JSON brut avec un nom horodaté."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    filename = f"weather_{LOCATION_NAME.lower()}_{timestamp}.json"
    filepath = RAW_DATA_DIR / filename

    # On enrichit avec des métadonnées d'ingestion
    payload = {
        "metadata": {
            "location": LOCATION_NAME,
            "ingested_at": timestamp,
            "source": "open-meteo"
        },
        "data": data
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    logger.info(f"Données sauvegardées : {filepath}")
    return filepath


def main():
    try:
        data = fetch_weather_data()

        if not validate_data(data):
            logger.error("Échec de la validation — arrêt du pipeline")
            raise ValueError("Données invalides reçues de l'API Open-Meteo")

        filepath = save_raw_data(data)
        logger.info(f"✅ Extraction terminée avec succès : {filepath}")
        return filepath

    except requests.exceptions.RequestException as e:
        logger.error(f"❌ Erreur réseau/API : {e}")
        raise
    except Exception as e:
        logger.error(f"❌ Erreur inattendue : {e}")
        raise


if __name__ == "__main__":
    main()