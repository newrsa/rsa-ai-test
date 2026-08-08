from __future__ import annotations

import fnmatch
from pathlib import Path


def identify_universe(filename: str, rules: dict) -> str | None:
    lowered = filename.lower()
    for source in rules["expected_sources"]:
        if any(fnmatch.fnmatch(lowered, pattern.lower()) for pattern in source["patterns"]):
            return source["universe"]
    return None


def validate_workbook(path: Path, rules: dict) -> tuple[str, list[str]]:
    errors: list[str] = []
    universe = identify_universe(path.name, rules)
    if path.suffix.lower() not in rules["allowed_extensions"]:
        errors.append(f"unsupported extension: {path.suffix}")
    if path.stat().st_size < rules["minimum_file_size"]:
        errors.append("file is smaller than the configured minimum")
    if not universe:
        errors.append("filename does not match a governed universe")
    with path.open("rb") as handle:
        if handle.read(4) != b"PK\x03\x04":
            errors.append("file is not a valid XLSX container")
    if not errors:
        from openpyxl import load_workbook
        workbook = load_workbook(path, read_only=True, data_only=True)
        if not workbook.sheetnames:
            errors.append("workbook contains no sheets")
        workbook.close()
    return universe or "Unknown", errors
