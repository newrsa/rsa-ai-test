# RSA Career Knowledge Graph

## RSA v2 external taxonomy pipeline

The repository includes a release-pinned O*NET 30.3 ingestion pipeline for the
separate Neo4j database `rsa-kg-v2`. Start with
[`v2/docs/ONET-Ingestion-Pipeline.md`](v2/docs/ONET-Ingestion-Pipeline.md).

Generated source and candidate data are intentionally excluded from Git. The
pipeline downloads official public files locally, records hashes and provenance,
produces deterministic candidate CSVs, and requires validation before loading.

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
7. Run the [Codex GraphRAG Lab](docs/Codex-GraphRAG-Lab.md) for local natural-language testing.
8. Review the [semantic enrichment layer](docs/Semantic-Enrichment-Layer.md) and its candidate-governance rules.
9. Review the [education policy evidence layer](docs/Policy-Evidence-Layer.md) before loading policy candidates.
10. Apply the [aspirant answer presentation contract](docs/Aspirant-Answer-Presentation-Contract.md) in every consuming application.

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
16_load_semantic_enrichment.cypher
17_validate_semantic_enrichment.cypher
18_load_all_universe_semantic_enrichment.cypher
19_validate_all_universe_semantic_enrichment.cypher
20_create_policy_evidence_schema.cypher
21_load_policy_evidence_candidates.cypher
22_validate_policy_evidence.cypher
23_repair_policy_rule_labels.cypher (only if the pre-release candidate loader was run)
30_integrity_validation.cypher
42_backend_api_queries.cypher
43_backend_demo_queries.cypher
46_policy_evidence_queries.cypher
```

Scripts use idempotent `MERGE` operations on governed identifiers so repeat execution does not intentionally create duplicate canonical entities.

## Current GraphRAG status

The repository supplies the governed graph foundation, query regression assets, and a local Codex GraphRAG retrieval lab. Hybrid semantic retrieval, embeddings, production answer generation, and model serving remain planned work.

## Security

- Never commit Neo4j passwords or Google service-account JSON files.
- Use a restricted data-loader account and a separate read-only query account.
- Treat source revisions as immutable and publish only batches that pass validation.
- Review the public dataset and ontology licensing before redistribution outside the project.

## Project status

The database baseline, normalized CSV files, universe migrations, integrity checks, and demonstration queries are available. GraphRAG retrieval and answer generation are planned future increments.
