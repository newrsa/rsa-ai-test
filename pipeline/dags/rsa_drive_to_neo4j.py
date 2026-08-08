from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

from airflow.decorators import dag, task

PIPELINE_ROOT = Path(os.getenv("RSA_PIPELINE_ROOT", "/opt/airflow/rsa-pipeline"))
sys.path.insert(0, str(PIPELINE_ROOT))

from rsa_pipeline.config import Settings
from rsa_pipeline.runner import run_sync


@dag(
    dag_id="rsa_drive_to_neo4j",
    schedule=os.getenv("RSA_PIPELINE_SCHEDULE", "0 2 * * *"),
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["rsa", "google-drive", "neo4j"],
)
def rsa_drive_to_neo4j():
    @task(retries=2)
    def ingest() -> dict:
        return run_sync(Settings.from_env())

    ingest()


rsa_drive_to_neo4j()
