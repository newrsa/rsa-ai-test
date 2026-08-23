import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import onet_pipeline


def write(path, fields, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(data)


def fixture(tmp_path):
    raw = tmp_path / "raw" / "30.3"
    write(raw / "occupation_data.csv", ["O*NET-SOC Code", "Title", "Description"],
          [{"O*NET-SOC Code": "17-2141.00", "Title": "Mechanical Engineers", "Description": "Design mechanical devices."}])
    fields = ["O*NET-SOC Code", "Title", "Element ID", "Element Name", "Scale ID", "Data Value"]
    for filename, element, name in [("essential_skills.csv", "2.A.1.a", "Reading Comprehension"),
                                    ("knowledge.csv", "2.C.3.a", "Engineering and Technology"),
                                    ("abilities.csv", "1.A.1.a.1", "Oral Comprehension")]:
        write(raw / filename, fields, [
            {"O*NET-SOC Code": "17-2141.00", "Title": "Mechanical Engineers", "Element ID": element,
             "Element Name": name, "Scale ID": "IM", "Data Value": "4.1"},
            {"O*NET-SOC Code": "17-2141.00", "Title": "Mechanical Engineers", "Element ID": element,
             "Element Name": name, "Scale ID": "LV", "Data Value": "5.2"}])
    files = []
    for path in raw.glob("*.csv"):
        files.append({"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    (raw / "source-manifest.json").write_text(json.dumps({"release": "30.3", "files": files}), encoding="utf-8")
    return tmp_path / "raw"


def config():
    return {"release": "30.3", "datasets": [
        {"name": "occupation_data", "file": "occupation_data.csv"},
        {"name": "essential_skills", "file": "essential_skills.csv", "competency_type": "ESSENTIAL_SKILL"},
        {"name": "knowledge", "file": "knowledge.csv", "competency_type": "KNOWLEDGE"},
        {"name": "abilities", "file": "abilities.csv", "competency_type": "ABILITY"}]}


def test_transform_combines_rating_scales_and_is_deterministic(tmp_path):
    raw = fixture(tmp_path)
    output = tmp_path / "out"
    manifest = onet_pipeline.transform(config(), raw, output)
    result = json.loads(manifest.read_text())
    assert result["status"] == "PASS"
    assert result["counts"] == {"occupations": 1, "competencies": 3, "occupational_requirements": 3, "orphan_rows": 0}
    with (output / "occupational_requirements.csv").open(newline="", encoding="utf-8") as handle:
        requirements = list(csv.DictReader(handle))
    assert {row["importance"] for row in requirements} == {"4.1"}
    assert {row["level"] for row in requirements} == {"5.2"}
    first_ids = [row["entity_id"] for row in requirements]
    onet_pipeline.transform(config(), raw, output)
    with (output / "occupational_requirements.csv").open(newline="", encoding="utf-8") as handle:
        assert [row["entity_id"] for row in csv.DictReader(handle)] == first_ids
