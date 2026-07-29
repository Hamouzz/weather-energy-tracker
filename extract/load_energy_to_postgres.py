"""
load_energy_to_postgres.py — Charge les fichiers JSON énergie dans raw_energy
"""

import json
import logging
from pathlib import Path
from datetime import datetime

import psycopg2
from dotenv import load_dotenv
import os

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}

RAW_DATA_DIR = Path(__file__).parent.parent / "data" / "raw_energy"
SCHEMA_FILE = Path(__file__).parent / "create_raw_energy_table.sql"


def ensure_table_exists(conn):
    with open(SCHEMA_FILE, "r") as f:
        conn.cursor().execute(f.read())
    conn.commit()
    logger.info("Table raw_energy vérifiée/créée")


def load_json_file(conn, filepath: Path):
    with open(filepath, "r", encoding="utf-8") as f:
        payload = json.load(f)

    metadata = payload["metadata"]
    ingested_at = datetime.strptime(metadata["ingested_at"], "%Y%m%dT%H%M%SZ")

    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO raw_energy (region, ingested_at, source, payload)
            VALUES (%s, %s, %s, %s)
            """,
            (metadata["region"], ingested_at, metadata["source"], json.dumps(payload["data"])),
        )
    conn.commit()
    logger.info(f"Fichier chargé en base : {filepath.name}")


def main():
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        ensure_table_exists(conn)

        json_files = sorted(RAW_DATA_DIR.glob("energy_*.json"))
        if not json_files:
            logger.warning("Aucun fichier JSON trouvé dans data/raw_energy/")
            return

        for filepath in json_files:
            load_json_file(conn, filepath)

        logger.info(f"✅ {len(json_files)} fichier(s) énergie chargé(s) avec succès")
    finally:
        conn.close()


if __name__ == "__main__":
    main()