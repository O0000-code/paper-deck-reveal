from __future__ import annotations

import copy
import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "takeaway_contract_check.py"
SPEC = importlib.util.spec_from_file_location("takeaway_contract_check", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)
FIXTURES = ROOT / "tests" / "fixtures" / "takeaway_contract"


class TakeawayContractTests(unittest.TestCase):
    def test_single_study_both_groups_are_distinct_and_valid(self):
        payload = MODULE.load_json(FIXTURES / "single_study.json")
        errors = MODULE.validate_payload(payload)
        errors += MODULE.validate_html(payload, FIXTURES / "single_study_deck" / "index.html")
        self.assertEqual([], errors)

    def test_multi_study_empty_group_has_no_rendered_heading(self):
        payload = MODULE.load_json(FIXTURES / "multi_study.json")
        html_path = FIXTURES / "multi_study_deck" / "index.html"
        errors = MODULE.validate_payload(payload) + MODULE.validate_html(payload, html_path)
        self.assertEqual([], errors)
        self.assertNotIn("固有结构内值得学的做法", html_path.read_text(encoding="utf-8"))

    def test_deleting_evidence_fails(self):
        payload = MODULE.load_json(FIXTURES / "single_study.json")
        broken = copy.deepcopy(payload)
        del broken["takeaway_input"]["outside_structure"][0]["evidence"]
        errors = MODULE.validate_payload(broken)
        self.assertTrue(any("evidence is required" in error for error in errors), errors)

    def test_result_restatement_fails(self):
        payload = MODULE.load_json(FIXTURES / "single_study.json")
        broken = copy.deepcopy(payload)
        broken["takeaway_input"]["outside_structure"][0]["move"] = payload["takeaway_input"]["result_claims_for_dedup"][0]["text"]
        errors = MODULE.validate_payload(broken)
        self.assertTrue(any("result restatement" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
