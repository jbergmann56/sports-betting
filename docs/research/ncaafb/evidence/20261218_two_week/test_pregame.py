import unittest
from pregame_screen import audit, screen


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.r = dict(event_id="synthetic", quote_id="test", model_release_id="fixture",
                      market="SPREAD", selection="AWAY", line=3.5, american_price=-110,
                      probability_status="SUPPORTED", p_win=.48, p_push=0, p_loss=.52,
                      eligibility_status="PASS", wager_authorized=False, settlement_status="UNSETTLED",
                      input_hash="fixture", quote_receipt="q", feature_receipt="f", training_receipt="t",
                      forecast_receipt="s", kickoff_source="k",
                      quote_as_of_utc="2026-11-01T01:30:00-05:00",
                      feature_cutoff_utc="2026-11-01T06:00:00Z",
                      score_as_of_utc="2026-11-01T06:35:00Z",
                      snapshot_saved_utc="2026-11-01T06:36:00Z", start_time_utc="2026-11-01T07:00:00Z")

    def test_policy_is_separate(self):
        result = audit([self.r])
        self.assertEqual(result["pending_independent_review"], 1)
        self.assertEqual(result["automatic_admissions"], 0)

    def test_duplicate(self):
        self.assertEqual(audit([self.r, self.r])["blocked"], 2)

    def test_chronology(self):
        for changes in [dict(snapshot_saved_utc=self.r["start_time_utc"]),
                        dict(quote_as_of_utc="2026-11-01T01:30:00-06:00"),
                        dict(feature_cutoff_utc="2026-11-01T06:00:00"),
                        dict(training_receipt=None), dict(actual_outcome="WIN"),
                        dict(probability_status="UNSUPPORTED"), dict(p_push=.1), dict(line=3)]:
            with self.subTest(changes=changes):
                self.assertTrue(screen(dict(self.r, **changes)))
