import json
from pathlib import Path
import unittest


ARTIFACT = Path(__file__).parents[1] / "docs/research/reproduction/nhl-2026-12-04/github_nhl_branch_evidence_recheck_20261205.json"


class GithubNhlBranchEvidenceRecheckTests(unittest.TestCase):
    def test_all_scanned_trees_are_complete_and_non_authoritative(self):
        payload = json.loads(ARTIFACT.read_text(encoding="utf-8"))
        self.assertEqual(len(payload["branches"]), 9)
        self.assertTrue(all(not row["tree_truncated"] for row in payload["branches"]))
        self.assertFalse(payload["production_authority_changed"])

    def test_finding_excludes_registry_and_historical_quote_recovery(self):
        payload = json.loads(ARTIFACT.read_text(encoding="utf-8"))
        self.assertIn("No scanned branch contains an exact frozen-v0.1 segment registry payload", payload["finding"])
        self.assertIn("provenance-complete historical ML/PL/OU quote cohort", payload["finding"])


if __name__ == "__main__":
    unittest.main()
