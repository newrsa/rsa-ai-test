# Google Drive to Neo4j Pipeline Foundation

This package detects changed RSA workbooks in a governed Google Drive folder, stores immutable copies, validates them, records an idempotent manifest, and registers accepted source revisions in Neo4j.

## Current scope

Version 0.1 provides:

- Google Drive read-only discovery and download;
- revision/checksum-based change detection;
- immutable batch staging;
- governed matching for all six universe workbook names;
- XLSX validation;
- a local SQLite ingestion manifest;
- Neo4j `LoadBatch` and `IngestedFile` audit records;
- an Airflow DAG.

It does not yet convert workbook sheets into canonical graph nodes and relationships. That transformation and controlled publication stage is the next pipeline increment.

## Configuration

Copy `.env.example` to an untracked `.env` file and set the Google Drive folder, service-account credential path, and restricted Neo4j pipeline-user connection.

Never commit the service-account JSON file or a real password.

## Tests

```powershell
$env:PYTHONPATH = "$PWD\pipeline"
python -m pip install -r pipeline\requirements.txt
python -m pytest pipeline\tests
```

Apache Airflow should run on Linux, a Linux container, or WSL 2. The pipeline business logic remains ordinary Python so it can be tested independently of Airflow.
