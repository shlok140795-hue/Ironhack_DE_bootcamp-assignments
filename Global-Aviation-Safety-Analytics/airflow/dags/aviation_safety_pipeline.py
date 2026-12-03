
from datetime import datetime, timedelta
from pathlib import Path
import subprocess
import sys

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator


LANDING_DIR = Path("/opt/airflow/data/landing")
SPARK_SCRIPT = "/opt/airflow/project-python/clean_data_airflow.py"


def check_landing_files():
    files = list(LANDING_DIR.glob("*.parquet"))

    if not files:
        raise FileNotFoundError(
            f"No Parquet files found in {LANDING_DIR}"
        )

    print(f"Found {len(files)} Parquet files:")

    for file in files:
        print(f"{file.name} - {file.stat().st_size:,} bytes")


def count_parquet_records():
    import pyarrow.parquet as pq

    files = list(LANDING_DIR.glob("*.parquet"))
    total_records = 0

    for file in files:
        parquet_file = pq.ParquetFile(file)
        rows = parquet_file.metadata.num_rows
        total_records += rows

        print(f"{file.name}: {rows:,} records")

    print(f"Total records across all files: {total_records:,}")


def run_pyspark_cleaning():
    print("Starting PySpark cleaning task...")

    subprocess.run(
        [sys.executable, SPARK_SCRIPT],
        check=True
    )

    print("PySpark cleaning task completed.")

def run_snowflake_loading():
    print("Starting Snowflake loading task...")

    snowflake_script = (
        "/opt/airflow/project-python/load_clean_snowflake_airflow.py"
    )

    subprocess.run(
        [sys.executable, snowflake_script],
        check=True
    )

    print("Snowflake loading task completed.")    


default_args = {
    "owner": "aviation_safety_team",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


with DAG(
    dag_id="aviation_safety_pipeline",
    default_args=default_args,
    description="Global Flight Crash Preventive Analytics Pipeline",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    tags=["aviation", "safety", "analytics"],
) as dag:

    check_files_task = PythonOperator(
        task_id="check_landing_files",
        python_callable=check_landing_files,
    )

    count_records_task = PythonOperator(
        task_id="count_parquet_records",
        python_callable=count_parquet_records,
    )

    clean_data_task = PythonOperator(
        task_id="clean_data_with_pyspark",
        python_callable=run_pyspark_cleaning,
    )

    load_snowflake_task = PythonOperator(
        task_id="load_clean_data_to_snowflake",
        python_callable=run_snowflake_loading,
    )

    check_files_task >> count_records_task >> clean_data_task >> load_snowflake_task