# RSA Career Knowledge Graph

Neo4j 5.x knowledge-graph assets for the Right Step Ahead career and aspiration platform. This repository contains the ontology baselines, normalized graph data, Cypher schema/load/validation scripts, and the Google Drive-to-Neo4j ingestion foundation.

It intentionally contains **no web application, dashboard, tunnelling configuration, or frontend code**.

## What is included

| Area | Contents |
|---|---|
| `cypher/` | Neo4j 5.x constraints, indexes, loaders, migrations, integrity checks, and demonstration queries |
| `data/` | Canonical CSV datasets and normalization/validation reports |
| `ontology/` | Finalized universe ontology documents |
| `docs/` | Requirements baseline, design decisions, migration guides, and project wiki |
| `pipeline/` | Python and Airflow foundation for governed Google Drive ingestion |

The graph represents six career universes: Science, Arts and Humanities, Commerce, Management, Law, and Interdisciplinary.

## Start here

1. Read the [architecture overview](docs/Architecture.md).
2. Follow the [Neo4j setup and loading guide](docs/Neo4j-Setup-and-Loading.md).
3. Run the [validation suite](docs/Validation-and-Regression.md).
4. Review the [pipeline foundation](pipeline/README.md).
5. See the [GraphRAG roadmap](docs/GraphRAG-Roadmap.md).

The original requirements sources are retained under [`docs/reference/`](docs/reference/), including the 300-question bank, structural-integrity test set, and GAS rulebook.

## Load order

Copy the contents of `data/` to a folder named `rsa` inside the configured Neo4j import directory. Run the scripts in this order:

```text
01_create_schema.cypher
02_seed_universes.cypher
03_load_canonical_nodes.cypher
04_load_structural_relationships.cypher
05_load_provenance.cypher
06_migrate_interdisciplinary_v1_1_schema.cypher
07_load_interdisciplinary_v1_1.cypher
08_validate_interdisciplinary_v1_1.cypher
09_migrate_remaining_universe_schemas.cypher
10_load_remaining_universe_registries.cypher
11_validate_remaining_universes.cypher
30_integrity_validation.cypher
```

Scripts use idempotent `MERGE` operations on governed identifiers so repeat execution does not intentionally create duplicate canonical entities.

## Current GraphRAG status

The repository supplies the governed graph foundation and query regression assets. Hybrid retrieval, embeddings, answer generation, and model serving are planned work; they are not represented here as production-complete features.

## Security

- Never commit Neo4j passwords or Google service-account JSON files.
- Use a restricted pipeline writer account and a separate read-only application account.
- Treat source revisions as immutable and publish only batches that pass validation.
- Review the public dataset and ontology licensing before redistribution outside the project.

## Project status

The database baseline and universe migrations are available. The ingestion pipeline currently handles source discovery, changed-file detection, immutable staging, workbook validation, manifest tracking, and Neo4j ingestion audit records. Per-universe workbook normalization and GraphRAG are the next development increments.
