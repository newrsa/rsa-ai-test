from __future__ import annotations

import os
from dataclasses import asdict
from typing import Any

from neo4j import GraphDatabase

from .planner import lucene_query, plan_question
from .queries import CANDIDATES, INVENTORY, SEMANTIC_CANDIDATES, UNIVERSE_OVERVIEW


def _records(result: Any) -> list[dict[str, Any]]:
    return [record.data() for record in result]


def retrieve(question: str, persona: str, limit: int = 10) -> dict[str, Any]:
    plan = plan_question(question, persona)
    uri = os.environ.get("NEO4J_URI", "neo4j+ssc://127.0.0.1:7687")
    user = os.environ.get("NEO4J_USERNAME")
    password = os.environ.get("NEO4J_PASSWORD")
    database = os.environ.get("NEO4J_DATABASE", "neo4j")
    if not user or not password:
        raise RuntimeError("Set NEO4J_USERNAME and NEO4J_PASSWORD before running the lab.")

    with GraphDatabase.driver(uri, auth=(user, password)) as driver:
        driver.verify_connectivity()
        with driver.session(database=database, default_access_mode="READ") as session:
            inventory = _records(session.run(INVENTORY))[0]
            if plan.intent == "universe_overview":
                facts = _records(session.run(UNIVERSE_OVERVIEW))
            else:
                bounded_limit = max(1, min(limit, 20))
                search_text = lucene_query(plan.search_terms)
                semantic_terms = tuple(
                    term for term in plan.search_terms
                    if term not in {"engineering", "engineer", plan.education_stage}
                )
                try:
                    semantic_facts = _records(
                        session.run(
                            SEMANTIC_CANDIDATES,
                            search_text=lucene_query(semantic_terms),
                            education_stage=plan.education_stage,
                            limit=bounded_limit,
                        )
                    ) if semantic_terms else []
                except Exception as error:
                    if "rsa_semantic_concepts" not in str(error):
                        raise
                    semantic_facts = []
                facts = semantic_facts or _records(
                    session.run(
                        CANDIDATES, search_text=search_text,
                        education_stage=plan.education_stage, limit=bounded_limit,
                    )
                )

    evidence_count = sum(
        len(row.get("sources") or []) + len(row.get("source_record_codes") or [])
        for row in facts
    )
    return {
        "question": question,
        "plan": asdict(plan),
        "inventory": inventory,
        "facts": facts,
        "retrieval": {
            "result_count": len(facts),
            "source_record_count": evidence_count,
            "sufficient": bool(facts),
        },
        "answer_policy": {
            "use_only_packet_facts": True,
            "distinguish_fact_from_inference": True,
            "state_missing_evidence": True,
            "do_not_claim_admission_eligibility": True,
        },
    }
