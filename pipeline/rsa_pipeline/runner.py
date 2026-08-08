from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .config import Settings
from .drive import GoogleDriveSource
from .manifest import Manifest
from .neo4j_audit import register_file
from .validation import validate_workbook


def run_sync(settings: Settings, dry_run: bool = False) -> dict:
    if not settings.drive_folder_id or not settings.google_credentials:
        raise RuntimeError("RSA_DRIVE_FOLDER_ID and RSA_GOOGLE_CREDENTIALS must be configured")
    if not settings.google_credentials.exists():
        raise RuntimeError(f"Google credentials file not found: {settings.google_credentials}")

    batch_id = datetime.now(timezone.utc).strftime("rsa-%Y%m%dT%H%M%SZ")
    source = GoogleDriveSource(settings.google_credentials, settings.drive_folder_id)
    manifest = Manifest(settings.manifest_path)
    rules = settings.source_rules()
    report = {"batch_id": batch_id, "discovered": 0, "unchanged": 0, "validated": 0, "failed": 0, "files": []}
    try:
        files = source.list_files()
        report["discovered"] = len(files)
        for item in files:
            if not manifest.needs_download(item):
                report["unchanged"] += 1
                continue
            if dry_run:
                report["files"].append({"name": item.name, "action": "would_download"})
                continue
            safe_name = Path(item.name).name
            destination = settings.raw_dir / batch_id / f"{item.file_id}_{safe_name}"
            try:
                source.download(item, destination)
                calculated = hashlib.sha256(destination.read_bytes()).hexdigest()
                universe, errors = validate_workbook(destination, rules)
                if errors:
                    raise ValueError("; ".join(errors))
                register_file(settings, batch_id, item, universe, str(destination))
                manifest.record(item, "VALIDATED", batch_id, destination)
                report["validated"] += 1
                report["files"].append({"name": item.name, "universe": universe, "sha256": calculated, "status": "VALIDATED"})
            except Exception as exc:
                manifest.record(item, "FAILED", batch_id, destination, str(exc))
                report["failed"] += 1
                report["files"].append({"name": item.name, "status": "FAILED", "error": str(exc)})
        report_path = settings.runtime_dir / "reports" / f"{batch_id}.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if report["failed"]:
            raise RuntimeError(f"Batch {batch_id} failed validation for {report['failed']} file(s); see {report_path}")
        return report
    finally:
        manifest.close()
