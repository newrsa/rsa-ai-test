import unittest

from graphrag_lab.formatting import as_codex_markdown
from graphrag_lab.planner import lucene_query, plan_question


class PlannerTests(unittest.TestCase):
    def test_leader_gets_universe_overview(self):
        plan = plan_question("What is available in each universe?", "leader")
        self.assertEqual(plan.intent, "universe_overview")

    def test_traceability_takes_priority(self):
        plan = plan_question("What source supports aerospace engineering?", "aspirant")
        self.assertEqual(plan.intent, "traceability")
        self.assertIn("aerospace", plan.search_terms)

    def test_education_stage_is_extracted(self):
        plan = plan_question("What can I explore after 8th?", "aspirant")
        self.assertEqual(plan.education_stage, "8th")

    def test_context_words_do_not_become_search_terms(self):
        plan = plan_question("Which engineering careers suit someone interested in machines?")
        self.assertEqual(plan.search_terms, ("engineering", "machines"))

    def test_lucene_query_is_bounded_terms(self):
        self.assertEqual(lucene_query(("engineering", "design")), '"engineering" OR "design"')

    def test_packet_contains_grounding_policy(self):
        packet = {
            "question": "test",
            "plan": {
                "persona": "aspirant", "intent": "discovery", "reason": "test",
                "search_terms": ["test"], "education_stage": None,
            },
            "inventory": {"careers": 1},
            "facts": [],
            "retrieval": {"result_count": 0, "source_record_count": 0},
        }
        rendered = as_codex_markdown(packet)
        self.assertIn("Use only the facts", rendered)
        self.assertIn("cannot currently answer", rendered)


if __name__ == "__main__":
    unittest.main()
