# Backend Query and Aspirant Contract

The browser must never connect directly to Neo4j and must never submit Cypher. A trusted backend owns the database credentials, validates profile fields, selects an approved query from `cypher/42_backend_api_queries.cypher`, and passes only parameters to the Neo4j driver.

## Request flow

```mermaid
flowchart LR
    A[Aspirant form or chat] --> B[Backend validation]
    B --> C[Intent and entity extraction]
    C --> D[Approved query ID]
    D --> E[(Neo4j read-only user)]
    E --> F[Structured evidence]
    F --> G[Answer composer]
    G --> H[Answer, pathways, sources, limitations]
```

## Initial aspirant profile

Keep the first version small and explainable:

```json
{
  "education_stage": "12th",
  "preferred_universe_codes": ["UNI-SCIENCE"],
  "interest_keywords": ["engineering", "design", "technology"],
  "preferred_work_modes": [],
  "location": null,
  "language": "en"
}
```

Only `preferred_universe_codes`, `interest_keywords`, and `education_stage` are currently used by the baseline recommendation query. Work mode, location, affordability, aptitude, and language should become ranking or eligibility factors only after the corresponding graph relationships are populated and tested.

## API request

```http
POST /api/v1/career-recommendations
Content-Type: application/json
```

```json
{
  "profile": {
    "education_stage": "12th",
    "preferred_universe_codes": ["UNI-SCIENCE"],
    "interest_keywords": ["engineering", "design", "technology"]
  },
  "limit": 10
}
```

The backend maps this to `API-04` using named Neo4j parameters:

```json
{
  "universe_codes": ["UNI-SCIENCE"],
  "interest_keywords": ["engineering", "design", "technology"],
  "education_stage": "12th",
  "result_limit": 10
}
```

## API response

```json
{
  "recommendations": [
    {
      "career_code": "stable graph identifier",
      "career": "display name",
      "pathway": "source-backed stream",
      "domain": "career domain",
      "universe": "Science",
      "matched_keywords": ["engineering"],
      "relevance_score": 13,
      "governance_status": "Validated"
    }
  ],
  "explanation": "Ranked from the selected universe and matching interests.",
  "limitations": [
    "This is career exploration, not an admission or eligibility decision."
  ]
}
```

The response must retain graph codes so the interface can request career detail (`API-05`), comparison (`API-06`), and evidence (`API-07`) without searching by display names.

## Backend safety rules

1. Use a dedicated Neo4j read-only account.
2. Store credentials only on the server.
3. Maintain a query-ID allowlist; do not execute browser-supplied Cypher.
4. Validate universe codes against `API-02`.
5. Normalize, length-limit, and Lucene-escape search text.
6. Limit lists, result counts, query time, and request frequency.
7. Return structured values rather than Neo4j internal node identifiers.
8. Keep source evidence with every generated answer.
9. Label inferred ranking separately from eligibility facts.
10. Return an explicit insufficiency response when evidence is missing.

## Moving from forms to GraphRAG

The same contract supports natural-language questions:

1. Classify the question into an approved intent.
2. Resolve named entities to stable graph codes.
3. Use `API-03` for lexical candidates.
4. Run a bounded query such as `API-04`, `API-05`, or `API-07`.
5. Build an evidence pack from returned graph facts and sources.
6. Ask the language model to explain only that evidence.

Vector retrieval can later complement `API-03`; it should not replace graph traversal or evidence validation.

## Current data-readiness finding

The live baseline test completed successfully for all eight backend queries. It also reported that 923 `Domain`, `Stream`, or `CareerOutcome` nodes currently lack a `SUPPORTED_BY_SOURCE` relationship. Recommendations can still traverse populated career paths, but the answer service must not describe every result as fully traceable. `API-08` should remain a release gate while those provenance relationships are completed.
