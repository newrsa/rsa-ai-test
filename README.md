# RSA Career Knowledge Graph

Neo4j 5.x knowledge-graph assets for the Right Step Ahead career and aspiration platform. This repository contains the ontology baselines, normalized graph data, and Cypher schema, loading, validation, and query scripts.

It intentionally contains **no web application, dashboard, tunnelling configuration, or frontend code**.

## What is included

| Area | Contents |
|---|---|
| `cypher/` | Neo4j 5.x constraints, indexes, loaders, migrations, integrity checks, and demonstration queries |
| `data/` | Canonical CSV datasets and normalization/validation reports |
| `ontology/` | Finalized universe ontology documents |
| `docs/` | Requirements baseline, design decisions, migration guides, and project wiki |

The graph represents six career universes: Science, Arts and Humanities, Commerce, Management, Law, and Interdisciplinary.

## Start here

1. Read the [architecture overview](docs/Architecture.md).
2. Follow the [Neo4j setup and loading guide](docs/Neo4j-Setup-and-Loading.md).
3. Run the [validation suite](docs/Validation-and-Regression.md).
4. See the [GraphRAG roadmap](docs/GraphRAG-Roadmap.md).
5. Use the [backend query and aspirant contract](docs/Backend-Query-and-Aspirant-Contract.md).
6. Review the [source and evidence architecture](docs/Source-Evidence-Architecture.md).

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
12_create_evidence_schema.cypher
13_migrate_workbook_provenance.cypher
14_create_source_backed_assertions.cypher
15_validate_evidence_layer.cypher
30_integrity_validation.cypher
42_backend_api_queries.cypher
43_backend_demo_queries.cypher
```

Scripts use idempotent `MERGE` operations on governed identifiers so repeat execution does not intentionally create duplicate canonical entities.

## Current GraphRAG status

The repository supplies the governed graph foundation and query regression assets. Hybrid retrieval, embeddings, answer generation, and model serving are planned work; they are not represented here as production-complete features.

## Security

- Never commit Neo4j passwords or Google service-account JSON files.
- Use a restricted data-loader account and a separate read-only query account.
- Treat source revisions as immutable and publish only batches that pass validation.
- Review the public dataset and ontology licensing before redistribution outside the project.

## Project status

The database baseline, normalized CSV files, universe migrations, integrity checks, and demonstration queries are available. GraphRAG retrieval and answer generation are planned future increments.
