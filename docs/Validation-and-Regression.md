# Validation and Regression

Validation is part of publication, not a post-release activity.

## Database checks

Run:

- `cypher/08_validate_interdisciplinary_v1_1.cypher`
- `cypher/11_validate_remaining_universes.cypher`
- `cypher/30_integrity_validation.cypher`
- representative queries from `cypher/40_question_bank_queries.cypher`

`cypher/41_demo_queries_no_parameters.cypher` contains convenient demonstrations with values embedded in the query.

## Publication rule

A source batch should be published only if:

1. every expected workbook is identified;
2. workbook and sheet contracts pass;
3. canonical identifiers are unique;
4. referenced endpoints exist;
5. structural integrity checks pass;
6. the selected question-bank regression set passes;
7. a load report and source revision are retained.
