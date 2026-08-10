from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def norm(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()


def clean(value: object) -> str:
    text = str(value or "").strip()
    return "" if text in {"-", "null", "None"} else text


def signal_matches(searchable: str, pattern: str) -> bool:
    prefix = pattern.endswith("*")
    token = re.escape(pattern[:-1] if prefix else pattern)
    suffix = r"[a-z0-9]*" if prefix else ""
    return re.search(rf"(?<![a-z0-9]){token}{suffix}(?![a-z0-9])", searchable) is not None


CONCEPTS = {
    "INTR-MECHANICAL-SYSTEMS": {
        "name": "Mechanical Systems",
        "aliases": ["machines", "machinery", "engines", "mechanisms", "moving parts"],
        "description": "Designing, building, operating or improving machines and mechanical equipment.",
        "patterns": ["mechanic*", "automobile", "mechatronic*", "cad", "workshop*", "tool engineering", "thermodynamic*", "fluid design"],
    },
    "INTR-COMPUTING-INTELLIGENCE": {
        "name": "Computing and Intelligence",
        "aliases": ["computers", "coding", "software", "AI", "technology", "digital", "data", "cybersecurity"],
        "description": "Creating software, computational systems, data solutions or intelligent technology.",
        "patterns": ["computer", "software", "programming", "coding", "ai", "artificial intelligence", "technology", "digital", "data science", "cyber", "cloud", "algorithm"],
    },
    "INTR-BUILT-ENVIRONMENT": {
        "name": "Built Environment",
        "aliases": ["buildings", "construction", "infrastructure", "structures"],
        "description": "Planning, constructing and maintaining buildings and infrastructure.",
        "patterns": ["civil", "construction", "structur*", "geotech*", "survey*", "infrastructure", "epc"],
    },
    "INTR-ELECTRICAL-ELECTRONIC": {
        "name": "Electrical and Electronic Systems",
        "aliases": ["circuits", "electronics", "power systems", "embedded systems"],
        "description": "Working with electricity, circuits, electronics, power or embedded systems.",
        "patterns": ["electrical", "electronic*", "circuit*", "power system*", "embedded", "vlsi", "telecom", "instrumentation"],
    },
    "INTR-CHEMICAL-MATERIALS": {
        "name": "Chemicals and Materials",
        "aliases": ["chemistry", "materials", "polymers", "metals", "ceramics"],
        "description": "Developing or transforming chemicals, materials and industrial substances.",
        "patterns": ["chemical", "chemistry", "material*", "polymer*", "plastic*", "metallurg*", "ceramic*", "textile*", "leather", "pulp", "paper"],
    },
    "INTR-BIO-HEALTH-TECH": {
        "name": "Biology and Health Technology",
        "aliases": ["medical devices", "biotechnology", "health technology", "biology"],
        "description": "Applying engineering and technology to biological or healthcare needs.",
        "patterns": ["biomedical", "biotech*", "medical", "biology", "bioengineering"],
    },
    "INTR-TRANSPORT-MOBILITY": {
        "name": "Transport and Mobility",
        "aliases": ["vehicles", "cars", "aircraft", "ships", "mobility"],
        "description": "Designing or supporting vehicles and transportation systems.",
        "patterns": ["automobile", "automotive", "aeronaut*", "aerospace", "aviation", "transport*", "vehicle*", "marine", "naval"],
    },
    "INTR-AGRI-FOOD-SYSTEMS": {
        "name": "Agriculture and Food Systems",
        "aliases": ["farming", "agricultural equipment", "food processing", "dairy"],
        "description": "Applying technology to agriculture, food production or related systems.",
        "patterns": ["agricultur*", "food", "dairy", "farm*"],
    },
    "INTR-EARTH-ENVIRONMENT": {
        "name": "Earth and Environment",
        "aliases": ["environment", "earth", "geospatial", "sustainability"],
        "description": "Working with environmental, earth, geographic or sustainability challenges.",
        "patterns": ["environment*", "geo", "geomatic*", "geoinform*", "earth", "sustainab*"],
    },
    "INTR-MARINE-NAVAL": {
        "name": "Marine and Naval Systems",
        "aliases": ["ships", "marine machinery", "naval systems", "ocean engineering"],
        "description": "Designing or operating ships, marine equipment and naval systems.",
        "patterns": ["marine", "naval", "ship*", "ocean*"],
    },
    "INTR-INDUSTRIAL-PRODUCTION": {
        "name": "Industrial Production",
        "aliases": ["factories", "production", "manufacturing", "industrial systems"],
        "description": "Improving manufacturing, production and industrial operations.",
        "patterns": ["industrial", "production", "manufactur*", "factory", "packaging", "printing"],
    },
    "INTR-SAFETY-PROTECTION": {
        "name": "Safety and Protection",
        "aliases": ["fire safety", "risk prevention", "protective systems"],
        "description": "Preventing hazards and designing safer technical systems.",
        "patterns": ["fire", "safety", "hazard", "risk"],
    },
}


def load_streams() -> dict[str, dict[str, str]]:
    with (DATA / "streams.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return {
        norm(row["name"]): row
        for row in rows
        if row.get("universe_code") == "UNI-SCIENCE"
    }


def source_groups() -> dict[str, list[dict[str, object]]]:
    groups: dict[str, list[dict[str, object]]] = defaultdict(list)
    with (DATA / "source_records.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("source_workbook") != "1-Structured-Science.xlsx" or row.get("source_sheet") != "Engineering":
                continue
            payload = json.loads(row.get("raw_json") or "{}")
            branch = payload.get("Speclization/Branch")
            if branch:
                payload["_source_record_code"] = row["source_record_code"]
                groups[norm(branch)].append(payload)
    return groups


def join_values(rows: list[dict[str, object]], layer: str) -> str:
    values: list[str] = []
    for row in rows:
        if norm(row.get("Layer")) != norm(layer):
            continue
        for key, value in row.items():
            if key.startswith("_") or key in {"Layer", "Stream", "Speclization/Branch", "Type", ""}:
                continue
            item = clean(value)
            if item and item not in values:
                values.append(item)
    return " | ".join(values)


def stage_value(rows: list[dict[str, object]], stage: str) -> str:
    values: list[str] = []
    for layer in ("Structure Path", "Decision Points", "Criteria", "Key Subjects", "Supporting Activities"):
        for row in rows:
            if norm(row.get("Layer")) == norm(layer):
                item = clean(row.get(stage))
                if item and item not in values:
                    values.append(f"{layer}: {item}")
    return " | ".join(values)


def main() -> None:
    streams = load_streams()
    groups = source_groups()
    enrichment: list[dict[str, object]] = []
    links: list[dict[str, object]] = []

    for branch, rows in sorted(groups.items()):
        stream = streams.get(branch)
        if not stream:
            continue
        subjects = join_values(rows, "Key Subjects")
        activities = join_values(rows, "Supporting Activities")
        work_contexts = join_values(rows, "Internship Type")
        outcomes = join_values(rows, "Career Outcomes")
        semantic_text = ". ".join(filter(None, [stream["name"], subjects, activities, work_contexts, outcomes]))
        source_codes = sorted({str(row["_source_record_code"]) for row in rows})
        enrichment.append({
            "stream_code": stream["stream_code"],
            "semantic_text": semantic_text,
            "key_subjects_text": subjects,
            "supporting_activities_text": activities,
            "work_contexts_text": work_contexts,
            "career_outcomes_text": outcomes,
            "exploration_8th": stage_value(rows, "8th Standard"),
            "exploration_9th": stage_value(rows, "9th Standard"),
            "exploration_10th": stage_value(rows, "10th Standard"),
            "source_record_codes": ";".join(source_codes),
        })
        searchable = f" {norm(semantic_text)} "
        for code, concept in CONCEPTS.items():
            matches = sorted({pattern for pattern in concept["patterns"] if signal_matches(searchable, pattern)})
            if matches:
                links.append({
                    "stream_code": stream["stream_code"],
                    "interest_code": code,
                    "matched_signals": ";".join(matches),
                    "confidence": min(0.95, 0.65 + 0.1 * len(matches)),
                    "governance_status": "Candidate",
                    "inference_method": "CONTROLLED_RULE_FROM_SOURCE_TEXT",
                })

    with (DATA / "semantic_interest_concepts.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["interest_code", "name", "aliases", "description", "governance_status"])
        writer.writeheader()
        for code, concept in CONCEPTS.items():
            writer.writerow({
                "interest_code": code, "name": concept["name"],
                "aliases": ";".join(concept["aliases"]), "description": concept["description"],
                "governance_status": "Candidate",
            })
    if not enrichment:
        raise RuntimeError("No canonical Science engineering streams matched source records.")
    if not links:
        raise RuntimeError("No controlled semantic concept links were generated.")
    with (DATA / "science_engineering_semantic_enrichment.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(enrichment[0]))
        writer.writeheader(); writer.writerows(enrichment)
    with (DATA / "science_engineering_interest_links.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(links[0]))
        writer.writeheader(); writer.writerows(links)

    report = {
        "streams_enriched": len(enrichment), "canonical_concepts": len(CONCEPTS),
        "candidate_relationships": len(links),
        "streams_with_concepts": len({row["stream_code"] for row in links}),
        "content_hash": hashlib.sha256(json.dumps(enrichment, sort_keys=True).encode()).hexdigest(),
    }
    (DATA / "semantic_enrichment_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
