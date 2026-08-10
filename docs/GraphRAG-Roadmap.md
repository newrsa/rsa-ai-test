# GraphRAG Roadmap

The target is to answer questions supported by the knowledge graph with explicit evidence. It is not to generate an answer when the graph lacks sufficient information.

## Retrieval architecture

```text
question
  -> persona and intent classification
  -> entity and alias resolution
  -> full-text + vector candidate retrieval
  -> constrained graph traversal
  -> evidence ranking
  -> grounded answer with citations and confidence
```

## Required graph improvements

1. Add canonical aliases, abbreviations, spelling variants, and searchable descriptions.
2. Add source, confidence, governance status, effective dates, and verification dates to answerable assertions.
3. Create Neo4j full-text indexes for exact and lexical retrieval.
4. Select an embedding model, generate embeddings, and create matching Neo4j vector indexes.
5. Define reviewed query templates for discovery, eligibility, pathways, comparison, skills, institutions, governance, and traceability.
6. Build an evidence-pack contract consumed by the answer model.
7. Evaluate retrieval and answers against the 300-question baseline.

## Implemented local baseline

The Codex GraphRAG Lab now supplies persona/intent planning, reviewed read-only retrieval, evidence packets, insufficiency behavior, and a controlled semantic enrichment layer spanning all six universes. Version 2 uses 25 canonical concepts and 1,666 candidate alignments across 686 source-enriched streams, capped at three alignments per stream. Detailed subjects, skills, activities, education, work contexts, stage guidance, and source-record codes remain stream properties. See [Semantic Enrichment Layer](Semantic-Enrichment-Layer.md).

## Safety boundary

The first implementation should not execute unrestricted LLM-generated Cypher. A planner should select a reviewed query family, resolve validated parameters, enforce read-only access, and apply result/time limits.

## Evaluation measures

- intent and entity-resolution accuracy;
- retrieval recall at K;
- required graph relationship coverage;
- citation precision;
- unsupported-claim rate;
- clarification and refusal correctness;
- persona appropriateness;
- response latency.
