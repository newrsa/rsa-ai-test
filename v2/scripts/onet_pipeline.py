"""Download and transform a pinned O*NET database release for RSA KG v2.

Uses only the Python standard library. It never connects to Neo4j and never stores
credentials. The generated CSVs are loaded by the separately reviewed Cypher file.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import urllib.request
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "config" / "onet_datasets.json"
NAMESPACE = uuid.UUID("e119d66c-d47e-4bb4-8c2b-5d99344b9810")


def canonical(prefix: str, value: str) -> str:
    token = re.sub(r"[^A-Z0-9]+", "-", value.upper()).strip("-")
    return f"{prefix}-ONET-{token}"


def entity_id(code: str) -> str:
    return str(uuid.uuid5(NAMESPACE, code))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_config(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def download(config: dict, raw_dir: Path, force: bool = False) -> Path:
    release = config["release"]
    release_dir = raw_dir / release
    release_dir.mkdir(parents=True, exist_ok=True)
    base = config["base_url"].format(release_underscore=release.replace(".", "_"))
    inventory = []
    for dataset in config["datasets"]:
        target = release_dir / dataset["file"]
        url = f"{base}/{dataset['file']}"
        if force or not target.exists():
            temporary = target.with_suffix(target.suffix + ".part")
            request = urllib.request.Request(url, headers={"User-Agent": "RSA-KG-O-NET-Ingestion/0.1"})
            with urllib.request.urlopen(request, timeout=120) as response, temporary.open("wb") as output:
                shutil.copyfileobj(response, output)
            temporary.replace(target)
        inventory.append({"dataset": dataset["name"], "file": target.name, "source_url": url,
                          "bytes": target.stat().st_size, "sha256": sha256(target)})
    manifest = {
        "source_system": "O*NET Database",
        "release": release,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "license": "CC BY 4.0",
        "license_url": config["license_url"],
        "files": inventory,
    }
    manifest_path = release_dir / "source-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest_path


def rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def value(row: dict, *names: str) -> str:
    lowered = {key.strip().lower(): (val or "").strip() for key, val in row.items()}
    for name in names:
        if name.lower() in lowered:
            return lowered[name.lower()]
    return ""


def write_csv(path: Path, fields: list[str], data: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(data)


def transform(config: dict, raw_dir: Path, output_dir: Path) -> Path:
    release = config["release"]
    source_dir = raw_dir / release
    manifest_path = source_dir / "source-manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Run download first; missing {manifest_path}")
    source_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    occupations = []
    known_codes = set()
    for row in rows(source_dir / "occupation_data.csv"):
        onet_code = value(row, "O*NET-SOC Code")
        code = canonical("OCC", onet_code)
        known_codes.add(onet_code)
        occupations.append({"entity_id": entity_id(code), "canonical_code": code,
                            "name": value(row, "Title"), "description": value(row, "Description"),
                            "onet_soc_code": onet_code, "source_release": release,
                            "governance_status": "CANDIDATE"})

    competencies: dict[tuple[str, str], dict] = {}
    requirements: dict[tuple[str, str, str], dict] = {}
    orphan_rows = []
    dataset_map = {item["name"]: item for item in config["datasets"]}
    for dataset_name in ("essential_skills", "knowledge", "abilities"):
        dataset = dataset_map[dataset_name]
        kind = dataset["competency_type"]
        for row_number, row in enumerate(rows(source_dir / dataset["file"]), start=2):
            onet_code = value(row, "O*NET-SOC Code")
            element = value(row, "Element ID")
            if onet_code not in known_codes or not element:
                orphan_rows.append({"dataset": dataset_name, "row_number": row_number,
                                    "onet_soc_code": onet_code, "element_id": element})
                continue
            comp_key = (kind, element)
            comp_code = canonical("COMP", f"{kind}-{element}")
            competencies.setdefault(comp_key, {"entity_id": entity_id(comp_code),
                "canonical_code": comp_code, "name": value(row, "Element Name"),
                "competency_type": kind, "onet_element_id": element,
                "source_release": release, "governance_status": "CANDIDATE"})
            req_key = (onet_code, kind, element)
            req_code = canonical("OREQ", f"{onet_code}-{kind}-{element}")
            req = requirements.setdefault(req_key, {"entity_id": entity_id(req_code),
                "canonical_code": req_code, "occupation_code": canonical("OCC", onet_code),
                "competency_code": comp_code, "source_dataset": dataset_name,
                "source_release": release, "governance_status": "CANDIDATE",
                "importance": "", "level": "", "data_value": "", "scale_ids": set()})
            scale = value(row, "Scale ID")
            rating = value(row, "Data Value")
            req["scale_ids"].add(scale)
            if scale == "IM":
                req["importance"] = rating
            elif scale == "LV":
                req["level"] = rating
            else:
                req["data_value"] = rating

    for req in requirements.values():
        req["scale_ids"] = "|".join(sorted(filter(None, req["scale_ids"])))
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "occupations.csv", list(occupations[0]), sorted(occupations, key=lambda x: x["canonical_code"]))
    comp_rows = sorted(competencies.values(), key=lambda x: x["canonical_code"])
    req_rows = sorted(requirements.values(), key=lambda x: x["canonical_code"])
    write_csv(output_dir / "competencies.csv", list(comp_rows[0]), comp_rows)
    write_csv(output_dir / "occupational_requirements.csv", list(req_rows[0]), req_rows)
    write_csv(output_dir / "orphan_rows.csv", ["dataset", "row_number", "onet_soc_code", "element_id"], orphan_rows)

    output_files = ["occupations.csv", "competencies.csv", "occupational_requirements.csv", "orphan_rows.csv"]
    result = {"source_manifest_sha256": sha256(manifest_path), "release": release,
              "generated_at": datetime.now(timezone.utc).isoformat(),
              "status": "PASS" if not orphan_rows else "FAIL",
              "counts": {"occupations": len(occupations), "competencies": len(comp_rows),
                         "occupational_requirements": len(req_rows), "orphan_rows": len(orphan_rows)},
              "files": [{"file": name, "sha256": sha256(output_dir / name)} for name in output_files]}
    result_path = output_dir / "transformation-manifest.json"
    result_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if orphan_rows:
        raise ValueError(f"Transformation failed: {len(orphan_rows)} orphan source rows")
    return result_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("download", "transform", "all"))
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "staging" / "raw" / "onet")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "staging" / "validated" / "onet")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    config = read_config(args.config)
    if args.command in ("download", "all"):
        print(download(config, args.raw_dir, args.force))
    if args.command in ("transform", "all"):
        print(transform(config, args.raw_dir, args.output_dir / config["release"]))


if __name__ == "__main__":
    main()
