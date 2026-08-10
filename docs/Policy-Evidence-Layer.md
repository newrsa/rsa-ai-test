# RSA Education Policy Evidence Layer

## Purpose

This layer adds verifiable national education-policy evidence without treating a national framework as proof that every institution or programme implements the same option.

## Evidence boundary

RSA distinguishes three levels:

1. **National framework** — what a national regulation or guideline provides.
2. **Regulator requirement** — what an applicable statutory or professional regulator requires.
3. **Programme confirmation** — what a named institution has formally adopted for a particular programme and academic session.

A national policy assertion may support a conditional explanation. It must not produce a programme-specific confirmation unless a `ProgrammeOffering` has `ADOPTS_POLICY` evidence from an official institutional source.

## Package contents

| File | Purpose |
|---|---|
| `cypher/20_create_policy_evidence_schema.cypher` | Constraints and indexes |
| `data/policy_documents.csv` | Official source registry |
| `data/policy_clauses.csv` | Clause-level normalized evidence |
| `data/policy_assertions.csv` | Structured candidate assertions |
| `cypher/21_load_policy_evidence_candidates.cypher` | Idempotent candidate loader |
| `cypher/22_validate_policy_evidence.cypher` | Structural and publication-blocker validation |
| `cypher/46_policy_evidence_queries.cypher` | Read-only GraphRAG retrieval contracts |
| `templates/policy_assertion_template.csv` | Template for future reviewed assertions |

## Deliberate safety state

The supplied assertions use:

```text
review_status = CANDIDATE_SOURCE_CHECKED
governance_status = REVIEW_REQUIRED
```

The loader also uses `PENDING_ORIGINAL_DOCUMENT_HASH` until the original downloaded document is hashed. Consequently, the supplied package cannot become answerable through queries that require `PUBLISHED` status.

## Required review before publication

For every assertion, a human reviewer must:

1. open the official canonical source;
2. verify document status and effective date;
3. verify the stated page and clause;
4. compare later regulations and amendments;
5. verify the normalized statement preserves every condition;
6. record the original-document SHA-256 hash;
7. set `review_status` to `HUMAN_APPROVED`;
8. set `governance_status` to `PUBLISHED` only after validation returns no blockers.

Never approve a document marked draft, consultation, proposal or superseded as a current rule.

## Initial data scope

The candidate package covers:

- undergraduate certificate, diploma and degree credit requirements;
- year-two and year-three re-entry and the seven-year maximum duration;
- undergraduate major credit share;
- RPL assessment and the guideline ceiling;
- internship credit and duration guidance;
- reasonable-accommodation need assessment;
- SEDG institutional support;
- the ABC boundary that the registered HEI prescribes award requirements.

It does not claim that any university or Science programme has adopted these provisions.

Policy rules use labels such as `ExitAwardRule`. They do not reuse the canonical `ExitAward` label, which remains reserved for an actual award implemented by a programme offering.

## Loading order

1. Copy the three `policy_*.csv` files into the `rsa` folder under the Neo4j `import` directory.
2. Run `cypher/12_create_evidence_schema.cypher` if not already applied.
3. Run `cypher/20_create_policy_evidence_schema.cypher`.
4. Run `cypher/21_load_policy_evidence_candidates.cypher`.
5. Run `cypher/22_validate_policy_evidence.cypher`.

If the pre-release loader was already open and executed before `ExitAwardRule` was introduced, run `cypher/23_repair_policy_rule_labels.cypher` once. It only relabels policy rules and does not alter canonical programme awards.

Candidate loading is safe and idempotent, but it should first be tested in a non-production database.

## Answer-state contract

GraphRAG must return one of:

- `PROGRAMME_CONFIRMED`
- `NATIONAL_FRAMEWORK_ONLY`
- `CONDITIONAL`
- `INSUFFICIENT_EVIDENCE`

An LLM may explain retrieved evidence but must not upgrade the answer state.

## Next implementation slice

Select one institution and one current four-year Science programme. Register its academic ordinance, curriculum and programme handbook as separate official documents, then connect only explicitly adopted policies using `ADOPTS_POLICY`. This creates the first end-to-end programme-confirmed answer.
