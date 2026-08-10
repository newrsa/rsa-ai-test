# Aspirant Answer Presentation Contract

## Purpose

RSA answers should communicate useful career and education guidance without exposing storage technology or displaying empty technical fields.

## Language rules

For aspirants:

- say “available information,” “verified sources,” or “national policy”;
- do not say “the graph records,” “Neo4j returned,” “node,” “relationship,” “Cypher,” or “database row”;
- lead with the answer, then state conditions and limitations;
- use short sentences and familiar education terminology;
- distinguish national policy from institution and programme implementation;
- say clearly when verified information is unavailable;
- never replace missing evidence with an unrelated career result.

Technical terminology may be shown in Leader mode when it materially explains architecture, coverage, governance or data quality.

## Empty-value rules

The client must treat the following as absent:

- `null` or `undefined`;
- an empty string;
- an empty array;
- an empty object.

Absent values must not create cards, badges, footers, table columns or placeholders. In particular:

- do not show `0 sources` when no source count was returned;
- do not show `0% match` when no confidence value was returned;
- do not show `Evidence pending` unless evidence is genuinely pending and useful to the user;
- do not render a result card whose fields are all absent;
- hide a table column when it is absent for every returned row;
- hide the complete supporting-results section when no displayable rows remain.

## Answer states

| State | User-facing behavior |
|---|---|
| `PROGRAMME_CONFIRMED` | State the confirmed option and cite the programme source |
| `NATIONAL_FRAMEWORK_ONLY` | Explain national policy and require programme verification |
| `CONDITIONAL` | State the conditions that must be satisfied |
| `INSUFFICIENT_EVIDENCE` | Say that verified information is unavailable; do not improvise |

## Example

Preferred:

> National policy provides an Undergraduate Certificate after 40 credits plus four additional skill-enhancement credits. Your university must confirm that this option applies to your programme.

Avoid:

> The graph records an ExitAward node with 40 credits.

