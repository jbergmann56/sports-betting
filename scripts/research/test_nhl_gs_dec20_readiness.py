import unittest

from nhl_gs_dec20_readiness import audit_readiness


class ReadinessTest(unittest.TestCase):
    def test_fails_closed_and_redacts_private_fields(self):
        document = {
            "info": {
                "games": 1,
                "history": "finals through prior day",
                "account": {"balance": "must not escape"},
                "cash": "must not escape",
            },
            "board": [
                {
                    "game_id": "NHL:2026-12-20:A@B",
                    "start_utc": "2026-12-20T18:00:00Z",
                    "event_last_modified_utc": None,
                }
            ],
            "all_rows": [
                {
                    "market": "OU",
                    "model": "V15 Conditional Count",
                    "release": "V15-TEST",
                    "p_win": 0.5,
                    "cash": "must not escape",
                }
            ],
        }
        result = audit_readiness(
            document,
            source_name="fixture.json",
            source_sha256="0" * 64,
            source_bytes=1,
            preserved_at_utc="2026-12-20T13:00:00Z",
            official_schedule_games=2,
            official_missing_matchups=["C@D"],
        )
        self.assertEqual(result["decision"], "FAIL_CLOSED")
        self.assertEqual(result["protocol"]["eligible_dates_added"], 0)
        self.assertIn("missing_direct_grand_salami_quote", result["protocol"]["failures"])
        self.assertIn("missing_original_quote_times", result["protocol"]["failures"])
        self.assertIn("missing_stable_official_game_ids", result["protocol"]["failures"])
        self.assertNotIn("must not escape", repr(result))

    def test_complete_fixture_passes_protocol_shape(self):
        document = {
            "info": {"games": 1, "history": "prior day", "source": "Pushes refund"},
            "board": [
                {
                    "game_id": "2026020001",
                    "start_utc": "2026-12-20T18:00:00Z",
                    "event_last_modified_utc": "2026-12-20T13:00:00Z",
                }
            ],
            "all_rows": [
                {
                    "market": "GS Total",
                    "model": "control",
                    "release": "CONTROL-1",
                    "p_win": 0.5,
                }
            ],
        }
        result = audit_readiness(
            document,
            source_name="fixture.json",
            source_sha256="1" * 64,
            source_bytes=1,
            preserved_at_utc="2026-12-20T13:01:00Z",
            official_schedule_games=1,
            official_missing_matchups=[],
        )
        self.assertTrue(result["protocol"]["passed"])
        self.assertEqual(result["decision"], "ELIGIBLE_FOR_PAIRED_SCORING")


if __name__ == "__main__":
    unittest.main()
