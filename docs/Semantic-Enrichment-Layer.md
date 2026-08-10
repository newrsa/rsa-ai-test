# Semantic Enrichment Layer

The semantic layer improves natural-language retrieval without creating a node or relationship for every keyword. Version 2 covers source-backed streams across all six universes while preserving universe-specific stage, subject, activity, skill, education, work-context and outcome fields.

## Storage strategy

Detailed source content is stored as searchable `Stream` properties:

- `semantic_text`;
- `key_subjects_text`;
- `supporting_activities_text`;
- `work_contexts_text`;
- `career_outcomes_text`;
- `exploration_8th`, `exploration_9th`, and `exploration_10th`;
- `semantic_source_record_codes`.

Only stable semantic groupings become `Interest` nodes. Aliases such as `machines`, `machinery`, `engines`, and `moving parts` are properties of the single `Mechanical Systems` concept rather than separate graph nodes.

## Governance boundary

The 12 initial concepts and their 68 alignments are marked `Candidate`. Alignments are reproducibly inferred from source text using controlled matching rules. They must remain distinguishable from published source facts:

```text
Stream-[:ALIGNS_WITH_INTEREST {
  governance_status: "Candidate",
  inference_method: "CONTROLLED_RULE_FROM_SOURCE_TEXT",
  alignment_strength: 0.65..0.95
}]->Interest
```

Reviewers can approve, reject or adjust candidate alignments without altering the underlying workbook evidence. The generation script is deterministic and its output report includes a content hash.

## Current scale

- 686 enriched streams across all six universes;
- 25 controlled interest concepts;
- 1,666 candidate alignments;
- maximum three candidate alignments per enriched stream;
- source-record codes retained on every enriched stream.

## Loading and validation

Generate the CSVs:

```powershell
python scripts/build_all_universe_semantic_enrichment.py
```

Copy the three generated semantic CSV files from `data/` into the Neo4j `import/rsa` directory. Run:

```text
18_load_all_universe_semantic_enrichment.cypher
19_validate_all_universe_semantic_enrichment.cypher
```

The validation must return `PASS`. The loader is idempotent.

## Retrieval behavior

Natural-language aliases first resolve to a controlled concept. Graph traversal then ranks connected streams. Education-stage phrases are handled separately and select stage-specific source guidance. Generic words such as `engineering` do not act as interest concepts.

If no controlled concept is resolved, retrieval falls back to the existing lexical full-text index. Future embeddings should index `semantic_text` and concept descriptions; they should complement rather than replace governed graph traversal and evidence checks.
