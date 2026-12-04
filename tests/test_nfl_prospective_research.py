"""Offline contract tests for the research-only prospective cohort gate."""
import copy
import unittest

from research.nfl.prospective_cohort import admit


SHA = "a" * 64
ASOF = "2026-11-18T18:00:00Z"


def forecast(role="CHAMPION", **changes):
    row = {
        "forecast_id": "f-" + role, "game_id": "g-1", "capture_id": "capture-1",
        "quote_id": "quote-1", "role": role,
        "release_id": "NFL_REV2_CAL_20261024" if role == "CHAMPION" else "NFL_W8_FULL_SLOPE_20261026",
        "market": "Spread", "side": "Home", "line": -3.5, "odds": -110,
        "bookmaker": "Bovada", "evidence_kind": "GENUINE_PREGAME",
        "source_metadata_verified": True, "features_pregame_verified": True,
        "quote_payload_sha256": SHA, "feature_snapshot_sha256": SHA,
        "model_code_sha256": SHA, "probability_basis": "UNCONDITIONAL_WIN_PUSH_LOSS",
        "p_win": .45, "p_push": 0, "p_loss": .55,
        "kickoff_utc": "2026-11-19T01:00:00Z",
        "quote_received_utc": "2026-11-18T17:00:00Z",
        "scored_at_utc": "2026-11-18T17:01:00Z",
        "feature_cutoff_utc": "2026-11-18T16:30:00Z",
        "source_available_utc": "2026-11-18T16:40:00Z",
    }
    row.update(changes)
    return row


def evaluate(rows):
    return admit(rows, asof_utc=ASOF)


class ProspectiveAdmissionTests(unittest.TestCase):
    def test_complete_pair_and_no_authority(self):
        result = evaluate([forecast(), forecast("CHALLENGER")])
        self.assertEqual((result["paired_quotes"], result["distinct_games"]), (1, 1))
        self.assertFalse(result["production_authority"])
        self.assertFalse(result["wagering_authorized"])
        self.assertFalse(result["independent_source_authentication_performed"])

    def test_negative_ev_and_pass_are_not_filtered(self):
        rows = [forecast(p_win=.10, p_loss=.90), forecast("CHALLENGER", p_win=.10, p_loss=.90)]
        self.assertEqual(evaluate(rows)["paired_quotes"], 1)
        rows = [forecast(p_win=.4, p_push=.2, p_loss=.4),
                forecast("CHALLENGER", p_win=.4, p_push=.2, p_loss=.4)]
        self.assertEqual(evaluate(rows)["paired_quotes"], 1)

    def test_missing_late_and_naive_timestamp_rejected(self):
        for change in ({"quote_received_utc": None},
                       {"quote_received_utc": "2026-11-19T01:00:00Z"},
                       {"scored_at_utc": "2026-11-18T17:01:00"}):
            with self.subTest(change=change):
                self.assertEqual(evaluate([forecast(**change), forecast("CHALLENGER")])["paired_quotes"], 0)

    def test_source_feature_or_quote_after_score(self):
        for key in ("source_available_utc", "feature_cutoff_utc", "quote_received_utc"):
            with self.subTest(key=key):
                self.assertEqual(evaluate([
                    forecast(**{key: "2026-11-18T17:02:00Z"}), forecast("CHALLENGER")
                ])["paired_quotes"], 0)

    def test_unverified_evidence_flags(self):
        for key in ("source_metadata_verified", "features_pregame_verified"):
            self.assertEqual(evaluate([forecast(**{key: False}), forecast("CHALLENGER")])["paired_quotes"], 0)
        self.assertEqual(evaluate([
            forecast(evidence_kind="RECONSTRUCTED"), forecast("CHALLENGER")
        ])["paired_quotes"], 0)

    def test_line_price_and_quote_must_match(self):
        for change in ({"line": -3}, {"odds": -120}, {"quote_id": "other"},
                       {"quote_payload_sha256": "b" * 64},
                       {"quote_received_utc": "2026-11-18T17:00:30Z"}):
            with self.subTest(change=change):
                self.assertEqual(evaluate([
                    forecast(), forecast("CHALLENGER", **change)
                ])["paired_quotes"], 0)

    def test_missing_or_duplicate_role_not_pair(self):
        self.assertEqual(evaluate([forecast()])["paired_quotes"], 0)
        self.assertEqual(evaluate([
            forecast(), forecast("CHALLENGER"),
            forecast("CHALLENGER", forecast_id="other-challenger")
        ])["paired_quotes"], 0)

    def test_refresh_does_not_inflate_count(self):
        rows = [forecast(), forecast("CHALLENGER"),
                forecast(forecast_id="f2", capture_id="capture-2", quote_id="quote-2",
                         quote_received_utc="2026-11-18T17:03:00Z", scored_at_utc="2026-11-18T17:04:00Z"),
                forecast("CHALLENGER", forecast_id="c2", capture_id="capture-2", quote_id="quote-2",
                         quote_received_utc="2026-11-18T17:03:00Z", scored_at_utc="2026-11-18T17:04:00Z")]
        result = evaluate(rows)
        self.assertEqual((result["paired_quotes"], result["distinct_games"]), (1, 1))
        self.assertEqual(result["reason_counts"]["NOT_PRIMARY_REFRESH"], 2)

    def test_two_markets_one_physical_game(self):
        rows = [forecast(), forecast("CHALLENGER"),
                forecast(forecast_id="total-f", market="Total", side="Over", line=42.5, quote_id="total"),
                forecast("CHALLENGER", forecast_id="total-c", market="Total", side="Over", line=42.5, quote_id="total")]
        result = evaluate(rows)
        self.assertEqual((result["paired_quotes"], result["distinct_games"]), (2, 1))

    def test_noncanonical_side_excluded(self):
        result = evaluate([forecast(side="Away"), forecast("CHALLENGER", side="Away")])
        self.assertEqual(result["paired_quotes"], 0)
        self.assertEqual(result["reason_counts"]["NONCANONICAL_SIDE"], 2)

    def test_exact_duplicate_copy_preserves_original(self):
        rows = [forecast(), forecast(), forecast("CHALLENGER")]
        result = evaluate(rows)
        self.assertEqual(result["paired_quotes"], 1)
        self.assertEqual(result["reason_counts"]["DUPLICATE_FORECAST_COPY"], 1)

    def test_conflicting_identity_blocks_all_copies(self):
        result = evaluate([forecast(), forecast(line=-2.5), forecast("CHALLENGER")])
        self.assertEqual(result["paired_quotes"], 0)
        self.assertEqual(result["reason_counts"]["CONFLICTING_FORECAST_ID"], 2)

    def test_moneyline_requires_explicit_unconditional_tie(self):
        rows = [forecast(market="Moneyline", line=None, p_win=.4, p_push=.01, p_loss=.59),
                forecast("CHALLENGER", market="Moneyline", line=None, p_win=.42, p_push=.01, p_loss=.57)]
        self.assertEqual(evaluate(rows)["paired_quotes"], 1)
        rows[0].pop("p_push")
        self.assertEqual(evaluate(rows)["paired_quotes"], 0)

    def test_invalid_numbers_hash_and_release(self):
        for change in ({"p_win": float("nan")}, {"p_win": True},
                       {"p_win": .9}, {"quote_payload_sha256": "unknown"},
                       {"release_id": "unapproved"}, {"probability_basis": "BINARY"}):
            with self.subTest(change=change):
                self.assertEqual(evaluate([
                    forecast(**change), forecast("CHALLENGER")
                ])["paired_quotes"], 0)

    def test_future_evidence_after_audit_asof(self):
        self.assertEqual(evaluate([
            forecast(scored_at_utc="2026-11-18T18:01:00Z"),
            forecast("CHALLENGER")
        ])["paired_quotes"], 0)

    def test_input_is_immutable_and_order_does_not_choose_refresh(self):
        rows = [forecast(), forecast("CHALLENGER")]
        original = copy.deepcopy(rows)
        one = evaluate(rows)
        two = evaluate(list(reversed(rows)))
        self.assertEqual(rows, original)
        self.assertEqual(one, two)

    def test_empty_cohort_is_not_a_performance_result(self):
        result = evaluate([])
        self.assertEqual((result["paired_quotes"], result["distinct_games"]), (0, 0))
        self.assertNotIn("roi", result)
        self.assertNotIn("profit", result)

    def test_asof_and_input_shape(self):
        with self.assertRaises(ValueError):
            admit([], asof_utc="2026-11-18T18:00:00")
        with self.assertRaises(ValueError):
            evaluate([42])


if __name__ == "__main__":
    unittest.main()
