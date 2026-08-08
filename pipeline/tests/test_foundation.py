from pathlib import Path

from rsa_pipeline.manifest import Manifest, RemoteFile
from rsa_pipeline.validation import identify_universe


RULES = {
    "expected_sources": [
        {"universe": "Science", "patterns": ["*science*.xlsx"]},
        {"universe": "Arts and Humanities", "patterns": ["*arts*humanities*.xlsx", "*humanities*.xlsx"]},
    ]
}


def test_identifies_governed_universe():
    assert identify_universe("1-Structured-Science.xlsx", RULES) == "Science"
    assert identify_universe("2-Structured- Arts_Humanities.xlsx", RULES) == "Arts and Humanities"
    assert identify_universe("bank details.xlsx", RULES) is None


def test_manifest_is_idempotent(tmp_path: Path):
    item = RemoteFile("drive-1", "science.xlsx", "2026-08-02T00:00:00Z", "abc", 100)
    manifest = Manifest(tmp_path / "manifest.sqlite3")
    assert manifest.needs_download(item)
    manifest.record(item, "VALIDATED", "batch-1", tmp_path / item.name)
    assert not manifest.needs_download(item)
    changed = RemoteFile("drive-1", item.name, "2026-08-03T00:00:00Z", "def", 101)
    assert manifest.needs_download(changed)
    manifest.close()
