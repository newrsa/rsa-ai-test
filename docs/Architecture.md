# Architecture

## Data flow

```mermaid
flowchart LR
    D[Google Drive workbooks] --> A[Airflow schedule]
    A --> V[Python validation and normalization]
    V --> S[Immutable batch staging]
    S --> N[(Neo4j staging)]
    N --> T[Integrity and question-bank regression]
    T --> P[(Published graph)]
    P --> R[Future hybrid GraphRAG retrieval]
```

## Graph layers

1. **Universe layer** establishes the six top-level career universes.
2. **Taxonomy layer** contains domains, streams, and career outcomes.
3. **Pathway layer** connects degrees, entrance examinations, skills, institutions, and other pathway concepts.
4. **Provenance layer** connects graph entities to source records.
5. **Governance layer** records status, version, ownership, and refresh metadata.
6. **Retrieval layer (planned)** adds aliases, searchable text, embeddings, evidence packs, and constrained query planning.

## Identity and idempotency

Canonical nodes are matched using governed codes such as `universe_code`, `domain_code`, `stream_code`, and `career_outcome_code`. Loaders use `MERGE`, while constraints in `01_create_schema.cypher` protect canonical identity.

The ingestion pipeline separately tracks Drive file identity, source revision, checksum, batch ID, and validation status. Reprocessing an unchanged revision is skipped.
