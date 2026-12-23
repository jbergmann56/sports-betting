"""Ticket -> sealed sheet-row attribution (docs/betsheets/attribution-spec.md, D1-D5)."""
import json
import unittest
from datetime import datetime, timezone

from gambling.accounts.sheet_links import classify, ev_at_price, ev_bucket, evidence_status, expectation, research_segment

FIRST = {"NBA": datetime(2026, 11, 28, tzinfo=timezone.utc)}


def ticket(**kw):
    leg = {"event_id": 100, "event_date": "2026-12-10T00:00:00Z", "period": "Game"}
    t = dict(bovada_reference="T1", placed_utc="2026-12-09T20:00:00+00:00", settled_utc="2026-12-10T03:00:00+00:00",
             ticket_status="SETTLED", bet_type="Single", sport="NBA", market="Spread", is_live=0,
             away="Boston Celtics", home="Atlanta Hawks", selection="Boston Celtics -5", direction="Away",
             price_american=-110.0, risk_cents=11000, net_pnl_cents=10000, result="WIN", period="Game",
             legs_json=json.dumps([leg]))
    t.update(kw)
    return t


def row(run, scored, **kw):
    r = dict(sport="NBA", event_id="100", market="Spread", side="Away", line="-5.0", american_odds="-110.0",
             quote_status="OFFERED_PREGAME", release_wager_authorized="TRUE",
             away="Boston Celtics", home="Atlanta Hawks", start_time_utc="2026-12-10T00:00:00+00:00",
             model_release_id="NBA_R4_V27_20261030", release_role="CHAMPION", original_tier="B",
             quote_id="BOVADA:1", _row_no=1, _receipt_sha="a"*64, model_status="EVALUATED", ev="0.05", research_ev="", research_release_id="NBA_V3_FULL_MARKET_20261122",
             quote_as_of_utc=scored, score_as_of_utc=scored, _run_key=f"NBA:2026-12-10:{run}", _run_dir=run,
             _seal="INTACT", _started=scored)
    r.update(kw)
    return r


class Classify(unittest.TestCase):
    def test_every_release_in_the_latest_run_is_credited(self):
        """R4 and R3 rows of one run are scored seconds apart; both releases get the ticket (D1 picks the run)."""
        rows = [row("A", "2026-12-09T14:00:00+00:00"),                                   # R4, scored first
                row("A", "2026-12-09T14:00:04+00:00", model_release_id="NBA_R3_20261029",
                    release_role="CHALLENGER")]                                          # R3, 4 s later
        links = classify(ticket(), rows, FIRST)
        self.assertEqual(sorted(lk["release_id"] for lk in links if lk["attribution_class"] == "SHEET_SIGNAL_EXACT"),
                         ["NBA_R3_20261029", "NBA_R4_V27_20261030"])

    def test_an_earlier_run_is_not_credited(self):
        rows = [row("A", "2026-12-09T13:00:00+00:00", model_release_id="NBA_R3_20261029", release_role="CHALLENGER"),
                row("B", "2026-12-09T18:00:00+00:00")]                                  # later run: R4 only
        links = classify(ticket(), rows, FIRST)
        self.assertEqual({(lk["run_dir"], lk["release_id"]) for lk in links}, {("B", "NBA_R4_V27_20261030")})

    def test_reviewed_start_is_event_specific_and_does_not_bypass_evidence(self):
        teams = dict(away="San Antonio Spurs", home="Memphis Grizzlies")
        def resolve(at="02:47:59", event=34624998, start="02:30", name="Memphis Grizzlies", **kw):
            leg = dict(event_id=event, event_date="2026-12-09T02:45:00Z", period="Game")
            t = ticket(**teams, placed_utc=f"2026-12-09T{at}Z", legs_json=json.dumps([leg]))
            r = row("A", "2026-12-08T23:00:00Z", event_id=str(event),
                    start_time_utc=f"2026-12-09T{start}:00Z", away=teams["away"], home=name, **kw)
            return classify(t, [r], FIRST)[0]
        verified = resolve()
        self.assertEqual(verified["attribution_class"], "SHEET_SIGNAL_EXACT")
        self.assertIn("0022601230", verified["reason"])
        self.assertIn("02:48", verified["reason"])
        for change in (dict(at="02:48:00"), dict(at="02:49:00"), dict(event=999),
                       dict(start="02:00"), dict(name="other"), dict(_seal="MODIFIED"),
                       dict(_receipt_sha=None), dict(score_as_of_utc="2026-12-09T02:46:00Z")):
            with self.subTest(change=change):
                self.assertEqual(resolve(**change)["attribution_class"], "NOT_ON_SHEET")


    def test_placement_requires_both_pregame_clocks_and_a_receipt(self):
        r = row("A", "2026-12-09T14:00:00Z")
        for fields, changes, marker in [
            ({"placed_utc": "2026-12-09T18:00:00-06:00"}, {}, "TIP"),
            ({"placed_utc": "2026-12-10T00:15:45Z"}, {}, "TIP"),
            ({}, {"start_time_utc": "2026-12-09T20:00:00Z"}, "TIP"),
            ({"placed_utc": "2026-12-09T20:00:00"}, {}, "placement"),
            ({}, {"event_id": "999"}, "event"),
            ({}, {"quote_status": "LIVE"}, "UNVERIFIED_ORIGINAL_ROW"),
            ({}, {"release_wager_authorized": ""}, "UNVERIFIED_ORIGINAL_ROW"),
            ({}, {"_receipt_sha": None}, "MISSING_PREGAME_RECEIPT"),
            ({}, {"_row_no": None}, "MISSING_PREGAME_RECEIPT"),
            ({"price_american": None}, {}, "price"),
        ]:
            with self.subTest(marker=marker, changes=changes):
                [lk] = classify(ticket(**fields), [{**r, **changes}], FIRST)
                self.assertEqual(lk["attribution_class"], "NOT_ON_SHEET")
                self.assertIn(marker, lk["reason"])
                self.assertEqual(lk["net_pnl_cents"], 10000)
                self.assertIsNone(lk.get("ev_scored"))
        for start in ("2026-12-09T20:00:00Z", "", "bad"):
            leg = json.dumps([dict(event_id=100, event_date=start, period="Game")])
            self.assertEqual(classify(ticket(legs_json=leg), [r], FIRST)[0]["reason_code"],
                             "CHRONOLOGY_UNVERIFIED")
        [lk] = classify(ticket(), [r, dict(r, _run_key="B")], FIRST)
        self.assertIn("AMBIGUOUS", lk["reason"])


    def test_exact_signal_latest_run_before_placement(self):                         # D1
        rows = [row("A", "2026-12-09T14:00:00+00:00"), row("B", "2026-12-09T18:00:00+00:00"),
                row("C", "2026-12-09T21:00:00+00:00")]                                   # C is after the bet
        [lk] = classify(ticket(), rows, FIRST)
        self.assertEqual((lk["attribution_class"], lk["run_dir"], lk["segment"]), ("SHEET_SIGNAL_EXACT", "B", "B"))

    def test_price_difference_still_counts(self):                                      # D2
        [lk] = classify(ticket(price_american=-115.0), [row("A", "2026-12-09T14:00:00+00:00")], FIRST)
        self.assertEqual(lk["attribution_class"], "SHEET_SIGNAL_PRICE_DIFF")
        self.assertIn("placed -115", lk["reason"])
        self.assertIn("receipt_sha256=" + "a"*64, lk["reason"])
        self.assertIn("original_wager_authorized=TRUE", lk["reason"])

    def test_two_releases_each_credited_native_first(self):                            # D3
        s = "2026-12-09T14:00:00+00:00"
        rows = [row("A", s, model_release_id="NBA_R3_20261029", release_role="CHALLENGER", ev="", original_tier="NONE",
                    model_status="NOT_EVALUATED_BY_MODEL", research_ev="0.03"),
                row("A", s)]
        links = classify(ticket(), rows, FIRST)
        self.assertEqual([(lk["release_id"], lk["signal_basis"]) for lk in links],
                         [("NBA_R4_V27_20261030", "ORIGINAL_MODEL"),
                          ("NBA_V3_FULL_MARKET_20261122", "RESEARCH_BROAD_V3")])
        self.assertEqual(links[1]["segment"], "EV_2_5")

    def test_research_repeated_under_r4_and_r3_is_one_view(self):
        s = "2026-12-09T14:00:00+00:00"
        common = dict(ev="", original_tier="NONE", model_status="NOT_EVALUATED_BY_MODEL", research_ev="0.08")
        rows = [row("A", s, **common), row("A", s, model_release_id="NBA_R3_20261029", release_role="CHALLENGER",
                                           **common)]
        self.assertEqual(len(classify(ticket(), rows, FIRST)), 1)

    def test_against_model(self):                                                      # D4
        [lk] = classify(ticket(), [row("A", "2026-12-09T14:00:00+00:00", ev="-0.03", original_tier="Pass")], FIRST)
        self.assertEqual((lk["attribution_class"], lk["segment"], lk["reason_code"]),
                         ("SHEET_SCORED_NOT_SIGNAL", "Pass", "AGAINST_MODEL_EV"))

    def test_other_classes(self):
        s = "2026-12-09T14:00:00+00:00"
        rows = [row("A", s)]
        self.assertEqual(classify(ticket(bet_type="Parlay"), rows, FIRST)[0]["attribution_class"], "MULTI_LEG")
        self.assertEqual(classify(ticket(sport="NHL"), rows, FIRST)[0]["reason"], "sport not in the first build (D5)")
        self.assertEqual(classify(ticket(is_live=1), rows, FIRST)[0]["reason"], "live bet")
        self.assertEqual(classify(ticket(placed_utc="2026-11-20T00:00:00+00:00"), rows, FIRST)[0]["attribution_class"],
                         "PRE_ARCHIVE")
        self.assertEqual(classify(ticket(selection="Boston Celtics -4.5"), rows, FIRST)[0]["reason_code"],
                         "MISMATCHED_LINE_OR_SIDE")
        other_game = json.dumps([{"event_id": 999, "event_date": "2026-12-11T00:00:00Z", "period": "Game"}])
        self.assertEqual(classify(ticket(legs_json=other_game, away="X", home="Y"), rows, FIRST)[0]["reason_code"],
                         "MISSING_EVENT")
        self.assertEqual(classify(ticket(market="Player Points"), rows, FIRST)[0]["reason_code"], "UNSUPPORTED_MARKET")
        self.assertEqual(classify(ticket(), [row("A", "2026-12-09T21:00:00+00:00")], FIRST)[0]["reason_code"],
                         "SCORED_AFTER_PLACEMENT")                                        # flagged, not dropped
        self.assertEqual(classify(ticket(), [row("A", "2026-12-09T14:00:00+00:00", quote_as_of_utc="")],
                                  FIRST)[0]["reason_code"], "CHRONOLOGY_UNVERIFIED")

    def test_missing_placement_time_is_unverified_not_a_crash(self):
        [lk] = classify(ticket(placed_utc=None, ticket_status="PLACEMENT_NOT_COVERED"),
                        [row("A", "2026-12-09T14:00:00+00:00")], FIRST)
        self.assertEqual((lk["attribution_class"], lk["reason_code"]), ("NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED"))

    def test_broken_seal_is_not_used(self):
        [lk] = classify(ticket(), [row("A", "2026-12-09T14:00:00+00:00", _seal="MODIFIED")], FIRST)
        self.assertEqual((lk["attribution_class"], lk["reason_code"]), ("NOT_ON_SHEET", "SEAL_BROKEN"))

    def test_buckets(self):                       # lower bound inclusive, upper exclusive (agreed 2026-12-09)
        self.assertEqual([ev_bucket(x) for x in (-0.01, 0.0, 0.0199, 0.02, 0.05, 0.0999, 0.10, None)],
                         ["EV_NEGATIVE", "EV_0_2", "EV_0_2", "EV_2_5", "EV_5_10", "EV_5_10", "EV_10_PLUS",
                          "EV_UNAVAILABLE"])
        self.assertEqual(research_segment("NBA_V3_FULL_MARKET_20261122", 0.0875), "EV_5_10")

    def test_ev_at_placed_price_is_push_aware(self):
        self.assertAlmostEqual(ev_at_price(0.5, 0.0, -110), 0.5 * 100 / 110 - 0.5)
        self.assertAlmostEqual(ev_at_price(0.5, 0.04, 150), 0.5 * 1.5 - 0.46)
        self.assertIsNone(ev_at_price(None, None, -110))

    def test_link_carries_audit_fields(self):
        r = row("A", "2026-12-09T14:00:00+00:00", p_win="0.55", p_push="0.03", quote_id="BOVADA:1", _row_no=7)
        [lk] = classify(ticket(price_american=-115.0), [r], FIRST)
        self.assertEqual((lk["row_no"], lk["quote_id"], lk["chronology"], lk["attribution_basis"]),
                         (7, "BOVADA:1", "VERIFIED", "original_prebet"))
        self.assertAlmostEqual(lk["ev_placed"], ev_at_price(0.55, 0.03, -115.0))   # at the ticket's price

    def test_not_evaluated_is_missing_probability_not_against_model(self):
        r = row("A", "2026-12-09T14:00:00+00:00", ev="", original_tier="NONE", model_status="NOT_EVALUATED_BY_MODEL",
                research_ev="")
        [lk] = classify(ticket(), [r], FIRST)
        self.assertEqual((lk["attribution_class"], lk["reason_code"]), ("SHEET_SCORED_NOT_SIGNAL", "MISSING_PROBABILITY"))


class StrictSealGate(unittest.TestCase):
    """PR #73 acceptance matrix: only INTACT sealed evidence gives an original pre-bet link."""
    S = "2026-12-09T14:00:00+00:00"

    def test_only_intact_links(self):
        for seal in ("MODIFIED", "UNSEALED", "FOLDER_MISSING", "ARTIFACT_NOT_SEALED"):
            [lk] = classify(ticket(), [row("A", self.S, _seal=seal)], FIRST)
            self.assertEqual((lk["attribution_class"], lk["reason_code"], lk["archive_status"]),
                             ("NOT_ON_SHEET", "SEAL_BROKEN", seal), seal)
            self.assertIn(seal, lk["reason"])
        [lk] = classify(ticket(), [row("A", self.S)], FIRST)
        self.assertEqual(lk["attribution_class"], "SHEET_SIGNAL_EXACT")

    def test_earlier_intact_beats_later_invalid(self):
        rows = [row("A", self.S), row("B", "2026-12-09T18:00:00+00:00", _seal="UNSEALED")]
        [lk] = classify(ticket(), rows, FIRST)
        self.assertEqual((lk["run_dir"], lk["archive_status"]), ("A", "INTACT"))

    def test_after_placement_and_mismatch_still_no_link(self):
        self.assertEqual(classify(ticket(), [row("A", "2026-12-09T21:00:00+00:00")], FIRST)[0]["reason_code"],
                         "SCORED_AFTER_PLACEMENT")
        self.assertEqual(classify(ticket(direction="Home"), [row("A", self.S)], FIRST)[0]["reason_code"],
                         "MISMATCHED_LINE_OR_SIDE")

    def test_evidence_status_of_folders(self):
        import tempfile
        from pathlib import Path
        from gambling.pipeline import run_archive
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            self.assertEqual(evidence_status(d / "nope"), "FOLDER_MISSING")
            (d / "betsheet_v1.csv").write_text("a\n1\n", encoding="utf-8")
            self.assertEqual(evidence_status(d), "UNSEALED")
            (d / run_archive.ARCHIVE_INDEX).write_text(json.dumps({"files": []}), encoding="utf-8")
            self.assertEqual(evidence_status(d), "MODIFIED")             # the sheet is an unlisted (added) file
            other = d / "other"
            other.mkdir()
            (other / "manifest.json").write_text("{}", encoding="utf-8")
            import hashlib
            sha = hashlib.sha256(b"{}").hexdigest()
            (other / run_archive.ARCHIVE_INDEX).write_text(json.dumps({"files": [{"path": "manifest.json",
                                                                                  "sha256": sha}]}), encoding="utf-8")
            self.assertEqual(evidence_status(other), "ARTIFACT_NOT_SEALED")


class MovedRunFolders(unittest.TestCase):
    def test_moved_folder_is_found_by_run_id(self):
        import tempfile
        from pathlib import Path
        from gambling.accounts.sheet_links import _local_run_dir
        with tempfile.TemporaryDirectory() as d:
            moved = Path(d) / "daily/NBA/2026-12-10/20261210T135832Z/slates/2026-12-10"
            moved.mkdir(parents=True)
            rec = str(Path(d) / "old" / "daily/NBA/runs/2026-12-10/20261210T135832Z/slates/2026-12-10").replace("/", "\\")
            self.assertEqual(_local_run_dir(rec, Path(d)), moved)
            self.assertFalse(_local_run_dir(rec.replace("135832Z", "999999Z"), Path(d)).is_dir())


class ExplicitChronology(unittest.TestCase):
    """PR #79 verification: no run-start fallback; scoring at or after kickoff is not pre-bet evidence."""

    def test_missing_score_time_is_not_replaced_by_run_start(self):
        [lk] = classify(ticket(), [row("A", "2026-12-09T14:00:00+00:00", score_as_of_utc="")], FIRST)
        self.assertEqual(lk["reason_code"], "CHRONOLOGY_UNVERIFIED")

    def test_missing_kickoff_is_unverified(self):
        [lk] = classify(ticket(), [row("A", "2026-12-09T14:00:00+00:00", start_time_utc="")], FIRST)
        self.assertEqual(lk["reason_code"], "CHRONOLOGY_UNVERIFIED")

    def test_scored_after_kickoff_is_not_linked(self):
        late = row("A", "2026-12-09T14:00:00+00:00", start_time_utc="2026-12-09T13:00:00+00:00")
        [lk] = classify(ticket(), [late], FIRST)
        self.assertEqual(lk["reason_code"], "CHRONOLOGY_UNVERIFIED")
        self.assertIn("kickoff", lk["reason"])


class Expectations(unittest.TestCase):
    """PR #73 G2: unconditional and decisive-outcome probabilities stay apart; unknown push is never zero."""

    def test_unconditional_half_point(self):
        e = expectation({"p_win": "0.55", "p_push": "0", "probability_basis": "UNCONDITIONAL"}, "ORIGINAL_MODEL",
                        "NFL", "Spread", -110)
        self.assertEqual(e["expectation_status"], "AVAILABLE")
        self.assertAlmostEqual(e["ev_placed"], 0.55 * 100 / 110 - 0.45)

    def test_conditional_integer_line_has_no_cash_expectation(self):
        e = expectation({"p_win": "", "p_push": "", "p_win_given_decisive": "0.55",
                         "probability_basis": "CONDITIONAL_DECISIVE"}, "ORIGINAL_MODEL", "NFL", "Spread", -110)
        self.assertIsNone(e["ev_placed"])
        self.assertEqual(e["expectation_status"], "CONDITIONAL_ONLY_PUSH_PROBABILITY_UNKNOWN")
        self.assertAlmostEqual(e["ev_conditional_placed"], 0.55 * 100 / 110 - 0.45)     # 5.00 % conditional

    def test_known_push_gives_unconditional_ev(self):
        e = expectation({"p_win": str(0.55 * 0.92), "p_push": "0.08"}, "ORIGINAL_MODEL", "NBA", "Spread", -110)
        self.assertAlmostEqual(e["ev_placed"], 0.046, places=9)                       # 4.60 % (research example)
        self.assertAlmostEqual(e["p_win_decisive_scored"], 0.55)

    def test_malformed_probabilities_fail_closed(self):
        cases = ({"p_win": "0.7", "p_push": "0.4"}, {"p_win": "1.2", "p_push": "0"}, {"p_win": "nan", "p_push": "0"},
                 {"p_win": "0.5", "p_push": "0.1", "p_win_given_decisive": "0.7"},
                 {"p_win": "0.5", "p_push": "0", "probability_basis": "CONDITIONAL_DECISIVE"},
                 {"p_win": "", "p_win_given_decisive": "0.5", "probability_basis": "UNCONDITIONAL"},
                 {"p_win": "0.5", "p_push": "0", "probability_basis": "MADE_UP"})
        for r in cases:
            e = expectation(r, "ORIGINAL_MODEL", "NBA", "Spread", -110)
            self.assertTrue(e["expectation_status"].startswith("INVALID_PROBABILITY"), r)
            self.assertIsNone(e["ev_placed"], r)
            self.assertIsNone(e["ev_conditional_placed"], r)

    def test_unknown_push_and_nfl_moneyline_are_null(self):
        self.assertIsNone(ev_at_price(0.5, None, -110))
        e = expectation({"p_win": "0.6", "p_push": ""}, "ORIGINAL_MODEL", "NBA", "Spread", -110)
        self.assertEqual((e["ev_placed"], e["expectation_status"]), (None, "PUSH_PROBABILITY_UNKNOWN"))
        e = expectation({"p_win": "0.6", "p_push": "0"}, "ORIGINAL_MODEL", "NFL", "Moneyline", -150)
        self.assertEqual((e["ev_placed"], e["expectation_status"]), (None, "NFL_MONEYLINE_TIE_RULE_UNVERIFIED"))
        self.assertEqual(expectation({}, "NOT_EVALUATED", "NBA", "Spread", -110)["expectation_status"],
                         "NO_MODEL_PROBABILITY")


if __name__ == "__main__":
    unittest.main()
