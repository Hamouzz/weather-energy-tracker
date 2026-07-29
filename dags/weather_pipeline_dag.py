"""
DAG orchestrant le pipeline météo :
check_api -> extract -> load -> dbt run -> dbt test
avec alerte en cas d'échec sur n'importe quelle étape.
"""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.utils.trigger_rule import TriggerRule

import requests


# --- Config par défaut du DAG ---
default_args = {
    "owner": "data_engineering",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

DBT_PROJECT_DIR = "/opt/airflow/dbt_project"


def check_api_status():
    """Vérifie que l'API Open-Meteo répond avant de lancer le pipeline."""
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": 45.8992, "longitude": 6.1294, "hourly": "temperature_2m"},
        timeout=10,
    )
    response.raise_for_status()
    print(f"API Open-Meteo disponible — status {response.status_code}")


def notify_failure(context):
    """Callback appelé automatiquement par Airflow si une tâche échoue."""
    task_id = context["task_instance"].task_id
    dag_id = context["task_instance"].dag_id
    exec_date = context["execution_date"]
    print(f"🚨 ALERTE : la tâche '{task_id}' du DAG '{dag_id}' a échoué (exécution du {exec_date})")
    # Ici tu pourras brancher un vrai envoi Slack/Email plus tard (voir note en bas)


with DAG(
    dag_id="weather_pipeline",
    description="Pipeline météo Annecy : extraction, chargement, transformation dbt",
    default_args=default_args,
    schedule_interval="@hourly",
    start_date=datetime(2026, 7, 1),
    catchup=False,
    tags=["weather", "dbt", "portfolio"],
    on_failure_callback=notify_failure,
) as dag:

    check_api = PythonOperator(
        task_id="check_api_status",
        python_callable=check_api_status,
    )

    extract_weather = BashOperator(
        task_id="extract_weather_data",
        bash_command="python /opt/airflow/extract/extract.py",
    )

    load_weather = BashOperator(
        task_id="load_weather_data",
        bash_command="python /opt/airflow/extract/load_to_postgres.py",
    )

    extract_energy = BashOperator(
        task_id="extract_energy_data",
        bash_command="python3 /opt/airflow/extract/extract_energy.py",
    )

    load_energy = BashOperator(
        task_id="load_energy_data",
        bash_command="python3 /opt/airflow/extract/load_energy_to_postgres.py",
    )

    dbt_run = BashOperator(
        task_id="run_dbt_transformations",
        bash_command=f"cd {DBT_PROJECT_DIR} && dbt run",
    )

    dbt_test = BashOperator(
        task_id="run_dbt_tests",
        bash_command=f"cd {DBT_PROJECT_DIR} && dbt test",
    )

    check_api >> extract_weather >> load_weather
    check_api >> extract_energy >> load_energy

    [load_weather, load_energy] >> dbt_run >> dbt_test