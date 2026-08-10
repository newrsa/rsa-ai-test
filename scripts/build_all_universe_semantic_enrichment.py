from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from build_semantic_enrichment import CONCEPTS as ENGINEERING_CONCEPTS
from build_semantic_enrichment import clean, norm, signal_matches


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

WORKBOOK_UNIVERSE = {
    "1-Structured-Science.xlsx": "UNI-SCIENCE",
    "2-Structured- Arts_Humanities.xlsx": "UNI-HUMANITIES",
    "3-Structured - Commerce.xlsx": "UNI-COMMERCE",
    "4-Strcutured-Management.xlsx": "UNI-MANAGEMENT",
    "5-Structured- Law.xlsx": "UNI-LAW",
    "6-Structured-Interdisciplinary.xlsx": "UNI-INTERDISCIPLINARY",
}

IDENTITY_FIELDS = (
    "Speclization/Branch", "Hybrid Career / Role", "Career / Role", "Career / Pathway", "Career/Pathway",
    "Domain / Structured Course Area", "Branch", "Specialization", "Stream",
    "Career", "Role", "Pathway",
)

FIELD_GROUPS = {
    "subjects": ("subject", "focus area", "syllabus"),
    "skills": ("skill", "aptitude", "competenc"),
    "activities": ("activit", "portfolio", "project", "internship", "preparation"),
    "work_contexts": ("employer", "market", "work setting", "work mode", "work location", "ecosystem"),
    "education": ("education", "eligibility", "degree", "certification", "entrance", "selection route"),
    "outcomes": ("career outcome", "relevant career", "career / livelihood", "livelihood pathway"),
}

LAYER_GROUPS = {
    "key subjects": "subjects", "key skills": "skills", "criteria": "skills",
    "supporting activities": "activities", "portfolio": "activities",
    "internship type": "work_contexts", "structure path": "education",
    "decision points": "education", "degree": "education", "entrance exam": "education",
    "exam preparation stage": "education", "career outcomes": "outcomes",
    "relevant careers": "outcomes", "career path": "outcomes",
}

EXTRA_CONCEPTS = {
    "INTR-FINANCE-MARKETS": {
        "name": "Finance and Markets", "aliases": ["money", "finance", "investing", "banking", "markets"],
        "description": "Working with finance, accounting, banking, investment, insurance or markets.",
        "patterns": ["financ*", "account*", "bank*", "invest*", "tax*", "audit*", "insurance", "actuarial", "wealth"],
    },
    "INTR-BUSINESS-LEADERSHIP": {
        "name": "Business and Leadership", "aliases": ["business", "management", "leading teams", "strategy"],
        "description": "Leading organisations, teams, operations, products or business strategy.",
        "patterns": ["management", "manager*", "leadership", "business", "strategy", "operations", "product management", "human resource*"],
    },
    "INTR-ENTREPRENEURSHIP": {
        "name": "Entrepreneurship", "aliases": ["startup", "own business", "self-employment", "enterprise"],
        "description": "Creating and operating ventures, independent practices or enterprises.",
        "patterns": ["entrepreneur*", "startup*", "self employ*", "enterprise", "own business", "independent practice"],
    },
    "INTR-LAW-JUSTICE": {
        "name": "Law and Justice", "aliases": ["law", "legal work", "justice", "rights", "courts"],
        "description": "Working with law, legal services, justice, rights or regulation.",
        "patterns": ["law", "legal", "lawyer", "advocate", "litigation", "court*", "justice", "rights", "compliance"],
    },
    "INTR-PUBLIC-GOVERNANCE": {
        "name": "Public Service and Governance", "aliases": ["government", "public policy", "civil services", "governance"],
        "description": "Contributing to public administration, policy, government or civic institutions.",
        "patterns": ["government", "governance", "public policy", "civil service*", "administration", "municipal", "regulatory"],
    },
    "INTR-CREATIVE-COMMUNICATION": {
        "name": "Creative Communication", "aliases": ["writing", "media", "storytelling", "communication", "content"],
        "description": "Creating and communicating ideas through language, media, performance or content.",
        "patterns": ["writing", "writer", "journalis*", "media", "communication", "content", "film", "perform*", "publishing", "advertis*"],
    },
    "INTR-DESIGN-INNOVATION": {
        "name": "Design and Innovation", "aliases": ["design", "inventing", "creative technology", "user experience"],
        "description": "Designing useful products, services, experiences or visual systems.",
        "patterns": ["design", "designer", "innovation", "user experience", " ux ", " ui ", "product design", "architecture"],
    },
    "INTR-PEOPLE-SOCIETY": {
        "name": "People, Society and Culture", "aliases": ["people", "society", "culture", "communities", "human behaviour"],
        "description": "Understanding or supporting people, communities, culture and social systems.",
        "patterns": ["soci*", "culture", "community", "anthropolog*", "human behaviour", "psycholog*", "social work", "tribal"],
    },
    "INTR-EDUCATION-GUIDANCE": {
        "name": "Education and Guidance", "aliases": ["teaching", "learning", "mentoring", "counselling", "education"],
        "description": "Helping people learn, develop, choose pathways or build capabilities.",
        "patterns": ["education", "teacher", "teaching", "training", "mentor*", "counsell*", "learning", "academic"],
    },
    "INTR-RESEARCH-ANALYSIS": {
        "name": "Research and Analysis", "aliases": ["research", "investigation", "analysis", "solving complex questions"],
        "description": "Investigating questions and interpreting evidence, systems or data.",
        "patterns": ["research*", "analy*", "investigat*", "policy research", "scientist", "economist", "statistics"],
    },
    "INTR-HEALTH-WELLBEING": {
        "name": "Health and Wellbeing", "aliases": ["healthcare", "wellbeing", "care", "therapy", "medicine"],
        "description": "Supporting physical, mental or community health and wellbeing.",
        "patterns": ["health", "medical", "medicine", "therapy", "therapist", "wellness", "nutrition", "clinical", "hospital"],
    },
    "INTR-ENVIRONMENT-SUSTAINABILITY": {
        "name": "Environment and Sustainability", "aliases": ["nature", "climate", "sustainability", "conservation", "environment"],
        "description": "Protecting natural systems and developing sustainable responses to environmental challenges.",
        "patterns": ["environment*", "sustainab*", "climate", "conservation", "ecolog*", "renewable", "waste", "biodiversity"],
    },
    "INTR-COMMUNITY-DEVELOPMENT": {
        "name": "Community and Development", "aliases": ["social impact", "rural development", "community development", "inclusion"],
        "description": "Improving livelihoods, inclusion and development outcomes for communities.",
        "patterns": ["community development", "rural", "livelihood", "social impact", "inclusion", "inclusive", "ngo", "development sector"],
    },
}

CONCEPTS = {**ENGINEERING_CONCEPTS, **EXTRA_CONCEPTS}


def useful_items(payload: dict[str, object], needles: tuple[str, ...]) -> list[str]:
    values: list[str] = []
    for key, value in payload.items():
        key_norm = norm(key)
        if not any(needle in key_norm for needle in needles):
            continue
        item = clean(value)
        if item and item not in values:
            values.append(item)
    return values


def identity(payload: dict[str, object]) -> str:
    for field in IDENTITY_FIELDS:
        value = clean(payload.get(field))
        if value:
            return value
    return ""


def stage_values(payloads: list[dict[str, object]], stage: str) -> str:
    aliases = {
        "8th": ("8th", "8th standard"), "9th": ("9th", "9th standard"),
        "10th": ("10th", "10th standard"),
    }[stage]
    values: list[str] = []
    for payload in payloads:
        layer = clean(payload.get("Layer"))
        for key, value in payload.items():
            if norm(key) not in aliases:
                continue
            item = clean(value)
            if not item:
                continue
            rendered = f"{layer}: {item}" if layer else item
            if rendered and rendered not in values:
                values.append(rendered)
        if stage == "8th":
            for key in ("Can Start During School?", "Can Start During School? (Whether early exposure/training is possible during school years)", "Preparation from 8th-12th"):
                item = clean(payload.get(key))
                if item and item not in values:
                    values.append(item)
    return " | ".join(values)


def stream_catalogue() -> tuple[dict[str, list[dict[str, str]]], dict[str, dict[str, str]]]:
    by_universe: dict[str, list[dict[str, str]]] = defaultdict(list)
    by_code: dict[str, dict[str, str]] = {}
    with (DATA / "streams.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            by_universe[row["universe_code"]].append(row)
            by_code[row["stream_code"]] = row
    return by_universe, by_code


def match_stream(name: str, streams: list[dict[str, str]]) -> tuple[dict[str, str] | None, str]:
    target = norm(name)
    if not target:
        return None, "missing_identity"
    exact = [row for row in streams if norm(row["name"]) == target]
    if len(exact) == 1:
        return exact[0], "exact"
    if len(target) >= 5:
        contained = [row for row in streams if target in norm(row["name"]) or norm(row["name"]) in target]
        contained = sorted(contained, key=lambda row: abs(len(norm(row["name"])) - len(target)))
        if len(contained) == 1 or (len(contained) > 1 and norm(contained[0]["name"]) != norm(contained[1]["name"])):
            return contained[0], "unique_containment"
    return None, "ambiguous_or_unmatched"


def main() -> None:
    by_universe, _ = stream_catalogue()
    grouped: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    unmatched: list[dict[str, object]] = []

    with (DATA / "source_records.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            universe = WORKBOOK_UNIVERSE.get(row["source_workbook"])
            if not universe:
                continue
            try:
                payload = json.loads(row.get("raw_json") or "{}")
            except json.JSONDecodeError:
                unmatched.append({"source_record_code": row["source_record_code"], "reason": "invalid_json"})
                continue
            candidate_name = identity(payload)
            stream, method = match_stream(candidate_name, by_universe[universe])
            if not stream:
                unmatched.append({
                    "source_record_code": row["source_record_code"], "universe_code": universe,
                    "source_sheet": row["source_sheet"], "candidate_name": candidate_name, "reason": method,
                })
                continue
            payload["_source_record_code"] = row["source_record_code"]
            payload["_source_workbook"] = row["source_workbook"]
            payload["_source_sheet"] = row["source_sheet"]
            grouped[(universe, stream["stream_code"])].append(payload)

    enrichment: list[dict[str, object]] = []
    links: list[dict[str, object]] = []
    concept_counts: defaultdict[str, int] = defaultdict(int)

    for (universe, stream_code), payloads in sorted(grouped.items()):
        name = next(row["name"] for row in by_universe[universe] if row["stream_code"] == stream_code)
        buckets = {group: [] for group in FIELD_GROUPS}
        for payload in payloads:
            for group, needles in FIELD_GROUPS.items():
                for item in useful_items(payload, needles):
                    if item not in buckets[group]:
                        buckets[group].append(item)
            routed_group = LAYER_GROUPS.get(norm(payload.get("Layer")))
            if routed_group:
                for key, value in payload.items():
                    if key.startswith("_") or key in IDENTITY_FIELDS or key in {"Layer", "Type", ""}:
                        continue
                    item = clean(value)
                    if item and item not in buckets[routed_group]:
                        buckets[routed_group].append(item)
        semantic_parts = [name]
        for group in ("subjects", "skills", "activities", "work_contexts", "education", "outcomes"):
            semantic_parts.extend(buckets[group])
        semantic_text = ". ".join(filter(None, semantic_parts))
        source_codes = sorted({str(payload["_source_record_code"]) for payload in payloads})
        enrichment.append({
            "stream_code": stream_code, "universe_code": universe, "semantic_text": semantic_text,
            "key_subjects_text": " | ".join(buckets["subjects"]),
            "skills_text": " | ".join(buckets["skills"]),
            "supporting_activities_text": " | ".join(buckets["activities"]),
            "work_contexts_text": " | ".join(buckets["work_contexts"]),
            "education_pathway_text": " | ".join(buckets["education"]),
            "career_outcomes_text": " | ".join(buckets["outcomes"]),
            "exploration_8th": stage_values(payloads, "8th"),
            "exploration_9th": stage_values(payloads, "9th"),
            "exploration_10th": stage_values(payloads, "10th"),
            "source_record_codes": ";".join(source_codes),
        })
        searchable = f" {norm(semantic_text)} "
        ranked: list[tuple[float, str, list[str]]] = []
        for code, concept in CONCEPTS.items():
            matches = sorted({p for p in concept["patterns"] if signal_matches(searchable, p)})
            if matches:
                ranked.append((min(0.95, 0.65 + 0.1 * len(matches)), code, matches))
        for confidence, code, matches in sorted(ranked, reverse=True)[:3]:
            links.append({
                "stream_code": stream_code, "interest_code": code,
                "matched_signals": ";".join(matches), "confidence": confidence,
                "governance_status": "Candidate",
                "inference_method": "CONTROLLED_RULE_FROM_SOURCE_TEXT",
            })
            concept_counts[code] += 1

    concept_rows = []
    for code, concept in CONCEPTS.items():
        concept_rows.append({
            "interest_code": code, "name": concept["name"],
            "aliases": ";".join(concept["aliases"]), "description": concept["description"],
            "governance_status": "Candidate",
        })

    def write_csv(name: str, rows: list[dict[str, object]], fields: list[str] | None = None) -> None:
        if not rows and not fields:
            raise RuntimeError(f"No rows generated for {name}")
        with (DATA / name).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields or list(rows[0]))
            writer.writeheader(); writer.writerows(rows)

    write_csv("all_universe_interest_concepts.csv", concept_rows)
    write_csv("all_universe_semantic_enrichment.csv", enrichment)
    write_csv("all_universe_interest_links.csv", links)
    write_csv("all_universe_semantic_unmatched.csv", unmatched,
              ["source_record_code", "universe_code", "source_sheet", "candidate_name", "reason"])

    universe_counts = defaultdict(lambda: {"enriched_streams": 0, "candidate_links": 0})
    for row in enrichment:
        universe_counts[row["universe_code"]]["enriched_streams"] += 1
    stream_universe = {row["stream_code"]: row["universe_code"] for row in enrichment}
    for row in links:
        universe_counts[stream_universe[row["stream_code"]]]["candidate_links"] += 1
    total_streams = {universe: len(rows) for universe, rows in by_universe.items()}
    unmatched_with_identity = sum(1 for row in unmatched if row.get("candidate_name"))
    report = {
        "canonical_concepts": len(concept_rows), "streams_enriched": len(enrichment),
        "candidate_relationships": len(links), "matched_source_records": sum(len(v) for v in grouped.values()),
        "unmatched_source_records": len(unmatched),
        "unmatched_with_entity_identity": unmatched_with_identity,
        "non_entity_or_missing_identity_records": len(unmatched) - unmatched_with_identity,
        "canonical_streams_by_universe": total_streams,
        "by_universe": dict(universe_counts),
        "concept_usage": dict(sorted(concept_counts.items())),
        "content_hash": hashlib.sha256(json.dumps(enrichment, sort_keys=True).encode()).hexdigest(),
    }
    (DATA / "all_universe_semantic_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
