"""
extract_energy.py — Ingestion des données énergie régionales (ODRÉ / éCO2mix)
"""

import requests
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

LIBELLE_REGION = "Auvergne-Rhône-Alpes"

BASE_URL = "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-tr/records"
RAW_DATA_DIR = Path(__file__).parent.parent / "data" / "raw_energy"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def fetch_energy_data() -> dict:
    """Récupère les derniers enregistrements énergie pour la région ciblée."""
    params = {
        "where": f'libelle_region="{LIBELLE_REGION}"',
        "order_by": "date_heure desc",
        "limit": 100,
    }

    logger.info(f"Appel API ODRÉ (éCO2mix régional) pour {LIBELLE_REGION}...")
    response = requests.get(BASE_URL, params=params, timeout=15)
    response.raise_for_status()

    logger.info(f"Réponse reçue — status {response.status_code}")
    return response.json()


def validate_data(data: dict) -> bool:
    """Contrôle qualité basique sur la réponse de l'API."""
    if "results" not in data:
        logger.error("Champ 'results' manquant dans la réponse API")
        return False

    if len(data["results"]) == 0:
        logger.error("Aucun enregistrement reçu")
        return False

    sample = data["results"][0]
    required_fields = ["date_heure", "libelle_region", "consommation"]
    for field in required_fields:
        if field not in sample:
            logger.error(f"Champ manquant dans les résultats : '{field}'")
            return False

    logger.info(f"Validation OK — {len(data['results'])} enregistrements reçus")
    return True


def save_raw_data(data: dict) -> Path:
    """Sauvegarde le JSON brut avec un nom horodaté."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    filename = f"energy_{LIBELLE_REGION.lower().replace('-', '_')}_{timestamp}.json"
    filepath = RAW_DATA_DIR / filename

    payload = {
        "metadata": {
            "region": LIBELLE_REGION,
            "ingested_at": timestamp,
            "source": "odre-eco2mix-regional",
        },
        "data": data,
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    logger.info(f"Données sauvegardées : {filepath}")
    return filepath


def main():
    try:
        data = fetch_energy_data()

        if not validate_data(data):
            raise ValueError("Données invalides reçues de l'API ODRÉ")

        filepath = save_raw_data(data)
        logger.info(f"✅ Extraction énergie terminée : {filepath}")
        return filepath

    except requests.exceptions.RequestException as e:
        logger.error(f"❌ Erreur réseau/API : {e}")
        raise


if __name__ == "__main__":
    main()