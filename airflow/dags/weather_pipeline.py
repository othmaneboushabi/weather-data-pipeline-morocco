from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import subprocess
import sys

# ─── Arguments par défaut ────────────────────────────────
default_args = {
    "owner":            "airflow",
    "retries":          1,
    "retry_delay":      timedelta(minutes=5),
    "email_on_failure": False,
}

# ─── Fonctions des tâches ────────────────────────────────
def run_ingestion():
    result = subprocess.run(
        [sys.executable, "/opt/airflow/scripts/collect_weather.py"],
        capture_output=True, text=True
    )
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"Ingestion failed:\n{result.stderr}")

def run_silver():
    result = subprocess.run(
        [sys.executable, "/opt/airflow/scripts/transform_silver.py"],
        capture_output=True, text=True
    )
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"Silver failed:\n{result.stderr}")

def run_gold():
    result = subprocess.run(
        [sys.executable, "/opt/airflow/scripts/transform_gold.py"],
        capture_output=True, text=True
    )
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"Gold failed:\n{result.stderr}")

def run_quality():
    result = subprocess.run(
        [sys.executable, "/opt/airflow/scripts/quality_checks.py"],
        capture_output=True, text=True
    )
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"Quality checks failed:\n{result.stderr}")

# ─── Définition du DAG ───────────────────────────────────
with DAG(
    dag_id="weather_pipeline",
    description="Pipeline météo Maroc — Bronze → Silver → Gold → Qualité",
    default_args=default_args,
    start_date=datetime(2026, 5, 1),
    schedule="0 6 * * *",        # Tous les jours à 6h00
    catchup=False,
    tags=["weather", "maroc", "pipeline"],
) as dag:

    t1 = PythonOperator(
        task_id="ingestion_bronze",
        python_callable=run_ingestion,
    )

    t2 = PythonOperator(
        task_id="transformation_silver",
        python_callable=run_silver,
    )

    t3 = PythonOperator(
        task_id="transformation_gold",
        python_callable=run_gold,
    )

    t4 = PythonOperator(
        task_id="quality_checks",
        python_callable=run_quality,
    )

    # ─── Ordre d'exécution ───────────────────────────────
    t1 >> t2 >> t3 >> t4