# Neo4j Setup and Loading

## Prerequisites

- Neo4j 5.x
- A database with permission to create constraints and indexes
- Access to the database import directory
- Neo4j Browser, Cypher Shell, or another administrative Cypher client

## Prepare CSV files

Create an `rsa` folder inside the Neo4j import directory and copy all files from this repository's `data/` directory into it. The loaders reference paths such as:

```text
file:///rsa/domains.csv
file:///rsa/streams.csv
```

Do not place credentials or original private workbooks in the import directory.

## Execute the graph package

Run the numbered scripts from `cypher/` in the order shown in the repository README. Migration validation scripts should run immediately after their corresponding loaders.

## Duplicate check

The following diagnostic should return no rows for each governed code:

```cypher
MATCH (n)
UNWIND [
  n.universe_code,
  n.domain_code,
  n.stream_code,
  n.career_outcome_code,
  n.degree_code,
  n.skill_code,
  n.entrance_exam_code,
  n.institution_code
] AS governedCode
WITH labels(n) AS labels, governedCode, count(*) AS occurrences
WHERE governedCode IS NOT NULL AND occurrences > 1
RETURN labels, governedCode, occurrences
ORDER BY occurrences DESC;
```

Do not delete duplicates until their labels, relationships, provenance, and governing constraints have been reviewed.

## Connection separation

Use three database identities where practical:

- administrator for schema changes;
- restricted loader for controlled data loading;
- read-only GraphRAG/application user for queries.
