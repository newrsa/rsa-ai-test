# Source and Evidence Architecture

The evidence layer generalizes the original workbook-row provenance so that API responses, web pages, datasets, PDFs, and reviewed manual records can support the graph without changing the career ontology.

## Model

```mermaid
flowchart LR
    S[SourceSystem] -->|PUBLISHED_BY| D[SourceDocument]
    R[SourceRecord] -->|EXTRACTED_FROM| D
    R -->|HAS_REVISION| V[SourceRevision]
    E[Graph entity] -->|HAS_ASSERTION| A[KnowledgeAssertion]
    A -->|OBJECT_IS| O[Graph entity]
    A -->|SUPPORTED_BY| R
```

## Responsibilities

| Node | Responsibility |
|---|---|
| `SourceSystem` | Provider, authority, jurisdiction, terms, and refresh policy |
| `SourceDocument` | API endpoint, web page, dataset, workbook sheet, PDF, or publication |
| `SourceRecord` | Stable logical record and locator within a document |
| `SourceRevision` | Immutable observation identified by content hash and retrieval time |
| `KnowledgeAssertion` | Precise source-backed fact used by the graph and GraphRAG |

Raw HTML, API responses, and PDFs should be stored outside Neo4j in immutable object/file storage. Neo4j retains the payload URI, checksum, parser version, record locator, and evidence relationships.

## Migration order

1. Back up the database.
2. Run `12_create_evidence_schema.cypher`.
3. Run `13_migrate_workbook_provenance.cypher`.
4. Run `14_create_source_backed_assertions.cypher`.
5. Run every query in `15_validate_evidence_layer.cypher`.
6. Review counts before allowing collectors to use `44_source_ingestion_write_templates.cypher`.

The migration is additive. It does not delete current `SourceRecord` nodes or `SUPPORTED_BY_SOURCE` relationships.

### Current migration preview

The read-only preview against the current database estimates:

- 1 workbook archive `SourceSystem`;
- 100 workbook-sheet `SourceDocument` nodes;
- 2,410 initial `SourceRevision` nodes;
- 916 source-resolvable `LEADS_TO` assertions.

Relationships without a resolvable `SourceRecord` are deliberately excluded from automatic assertion creation and remain a provenance-review queue.

## Deterministic identity

Collectors must calculate stable identifiers before writing:

```text
source_system_code  = governed provider code
source_document_code = provider + canonical endpoint/document identifier
source_record_code  = document + external record ID or stable locator
source_revision_code = source record + normalized content-hash prefix
```

The same logical record with the same normalized hash is a no-op. A changed hash creates a new `SourceRevision`. A missing record is flagged for review; it is not automatically deleted.

## Collector boundary

API clients and scrapers operate outside Neo4j. They must:

1. respect authentication, licences, rate limits, terms, and robots policy;
2. store the raw response immutably;
3. normalize and hash the record;
4. call only approved write templates;
5. leave new revisions and assertions in `REVIEW_REQUIRED` status;
6. publish high-impact claims only after review and validation.

Do not store credentials, authorization headers, cookies, or personal applicant data in source nodes.

## First pilot

Use one authoritative API or stable public dataset to prove the full lifecycle:

```text
fetch -> archive -> normalize -> hash -> stage revision -> review assertion
      -> validate -> publish -> expose as GraphRAG evidence
```

After that succeeds, add one permitted web-page collector with selector-change detection and a mandatory review path.
