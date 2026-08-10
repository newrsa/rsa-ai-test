import csv
import json
import unittest
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class AllUniverseSemanticDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (DATA / "all_universe_semantic_enrichment.csv").open(encoding="utf-8") as handle:
            cls.enrichment = list(csv.DictReader(handle))
        with (DATA / "all_universe_interest_links.csv").open(encoding="utf-8") as handle:
            cls.links = list(csv.DictReader(handle))
        cls.report = json.loads((DATA / "all_universe_semantic_report.json").read_text(encoding="utf-8"))

    def test_all_six_universes_are_covered(self):
        self.assertEqual(len({row["universe_code"] for row in self.enrichment}), 6)

    def test_relationship_density_is_capped(self):
        counts = Counter(row["stream_code"] for row in self.links)
        self.assertLessEqual(max(counts.values()), 3)

    def test_no_duplicate_stream_concept_pairs(self):
        pairs = [(row["stream_code"], row["interest_code"]) for row in self.links]
        self.assertEqual(len(pairs), len(set(pairs)))

    def test_every_enrichment_has_evidence(self):
        self.assertTrue(all(row["semantic_text"] and row["source_record_codes"] for row in self.enrichment))

    def test_unmatched_entity_rows_are_reported(self):
        self.assertEqual(self.report["unmatched_with_entity_identity"], 31)


if __name__ == "__main__":
    unittest.main()

