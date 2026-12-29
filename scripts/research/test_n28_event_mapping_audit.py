import copy
import unittest
from n28_event_mapping_audit import audit_mapping, pinned

class MappingAuditTests(unittest.TestCase):
    def setUp(self):
        self.audit = [{"event_id":"new", "espn_id":"espn", "description":"Away @ Home", "matchup_status":"CONFIRMED", "start_utc":"2027-01-01T21:00:00+00:00", "espn_start":"2027-01-01T21:00Z"}]
        self.board = [{"reference_id":"old", "away":"Away", "home":"Home", "tip":"2027-01-01 15:00 CT"}]
        self.cohort = [{"listing":"LISTED", "reference_id":"old", "event_id":"new", "espn_id":"espn", "matchup":"Away @ Home", "matchup_status":"CONFIRMED"}]

    def test_alias_is_exposed_without_certification(self):
        r = audit_mapping(self.audit, self.board, self.cohort)
        self.assertEqual(r["reference_discrepancies"][0]["status"], "REFERENCE_ALIAS_UNEXPLAINED")
        self.assertEqual(r["independent_pregame_certifications"], 0)
        self.assertEqual(r["frozen_changes"], 0)

    def test_identity_and_participant_corruption_rejected(self):
        for key, value in [("espn_id","wrong"), ("description","Home @ Away")]:
            rows = copy.deepcopy(self.audit)
            rows[0][key] = value
            with self.assertRaises(ValueError):
                audit_mapping(rows, self.board, self.cohort)

    def test_duplicate_and_start_corruption_rejected(self):
        with self.assertRaises(ValueError):
            audit_mapping(self.audit * 2, self.board * 2, self.cohort * 2)
        rows = copy.deepcopy(self.audit)
        rows[0]["espn_start"] = "2027-01-01T21:10Z"
        with self.assertRaises(ValueError):
            audit_mapping(rows, self.board, self.cohort)

    def test_hash_corruption_rejected(self):
        with self.assertRaises(ValueError):
            pinned(b"changed", "0" * 64)

if __name__ == "__main__":
    unittest.main()
