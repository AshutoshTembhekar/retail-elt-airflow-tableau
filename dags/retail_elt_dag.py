from __future__ import annotations

from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = "/opt/airflow/project"
RUN_PREFIX = f"cd {PROJECT_DIR} && PYTHONPATH={PROJECT_DIR} python3 "

with DAG(
    dag_id="retail_elt_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["retail", "duckdb", "tableau"],
) as dag:
    load_duckdb = BashOperator(
        task_id="load_duckdb",
        cwd=PROJECT_DIR,
        bash_command=RUN_PREFIX + "src/load_duckdb.py",
    )

    train_auc = BashOperator(
        task_id="train_auc",
        cwd=PROJECT_DIR,
        bash_command=RUN_PREFIX + "src/train_auc.py",
    )

    export_tableau = BashOperator(
        task_id="export_tableau",
        cwd=PROJECT_DIR,
        bash_command=RUN_PREFIX + "src/export_tableau.py",
    )

    build_dashboard = BashOperator(
        task_id="build_dashboard",
        cwd=PROJECT_DIR,
        bash_command=RUN_PREFIX + "src/build_dashboard.py",
    )

    load_duckdb >> train_auc >> export_tableau >> build_dashboard
