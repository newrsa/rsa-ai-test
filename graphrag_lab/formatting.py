from __future__ import annotations

import json
from typing import Any


def as_codex_markdown(packet: dict[str, Any]) -> str:
    plan = packet["plan"]
    facts = json.dumps(packet["facts"], indent=2, ensure_ascii=False, default=str)
    inventory = json.dumps(packet["inventory"], ensure_ascii=False, default=str)
    persona_instruction = (
        "Explain portfolio coverage, governance maturity, limitations, and traceability."
        if plan["persona"] == "leader"
        else "Explain practical options, pathways, and next questions in accessible language."
    )
    return f"""# RSA GraphRAG evidence packet

## Question
{packet['question']}

## Retrieval decision
- Persona: {plan['persona']}
- Intent: {plan['intent']}
- Reason: {plan['reason']}
- Search terms: {', '.join(plan['search_terms']) or '(none)'}
- Education stage: {plan.get('education_stage') or '(not stated)'}
- Returned facts: {packet['retrieval']['result_count']}
- Attached source records: {packet['retrieval']['source_record_count']}

## Graph inventory
```json
{inventory}
```

## Retrieved graph facts
```json
{facts}
```

## Instructions to Codex
{persona_instruction}
Use only the facts in this packet. Cite source workbook/sheet/row or URL when supplied.
Clearly label interpretation, ranking, and missing evidence. If no relevant facts were
returned, say that the graph cannot currently answer the question; do not fill gaps from
general knowledge. Do not present exploration results as admission or eligibility decisions.
"""
