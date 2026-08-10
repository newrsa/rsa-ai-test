from __future__ import annotations

import re
from dataclasses import dataclass


STOPWORDS = {
    "a", "about", "all", "an", "and", "any", "are", "as", "be", "can",
    "after", "career", "careers", "do", "explore", "for", "from", "give", "how", "i", "in",
    "is", "it", "me", "my", "of", "on", "or", "our", "show", "tell",
    "interested", "someone", "suit", "that", "the", "their", "there", "these",
    "to", "what", "which", "with",
}


@dataclass(frozen=True)
class Plan:
    intent: str
    persona: str
    search_terms: tuple[str, ...]
    education_stage: str | None
    reason: str


def _terms(question: str) -> tuple[str, ...]:
    words = re.findall(r"[a-z0-9][a-z0-9+#.-]*", question.lower())
    unique: list[str] = []
    for word in words:
        if len(word) > 2 and word not in STOPWORDS and word not in unique:
            unique.append(word)
    return tuple(unique[:8])


def plan_question(question: str, persona: str = "aspirant") -> Plan:
    normalized = question.lower()
    terms = _terms(question)
    stage_match = re.search(r"\b(8th|9th|10th|11th|12th)\b", normalized)
    education_stage = stage_match.group(1) if stage_match else None
    if any(word in normalized for word in ("source", "evidence", "trace", "provenance")):
        return Plan("traceability", persona, terms, education_stage, "The question asks how graph facts are supported.")
    if any(word in normalized for word in ("compare", "difference", "versus", " vs ")):
        return Plan("comparison", persona, terms, education_stage, "The question compares alternatives.")
    if persona == "leader" or any(
        word in normalized for word in ("universe", "backend", "coverage", "maturity", "governance")
    ):
        return Plan("universe_overview", persona, terms, education_stage, "The question asks for portfolio or graph coverage.")
    if any(word in normalized for word in ("path", "study", "become", "eligible", "degree", "exam")):
        return Plan("pathway", persona, terms, education_stage, "The question asks for an education or entry pathway.")
    return Plan("discovery", persona, terms, education_stage, "The question asks for relevant career possibilities.")


def lucene_query(terms: tuple[str, ...]) -> str:
    cleaned = [re.sub(r"[^a-zA-Z0-9+#.-]", "", term) for term in terms]
    return " OR ".join(f'"{term}"' for term in cleaned if term) or '"career"'
