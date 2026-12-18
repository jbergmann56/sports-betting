import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.ncaafb.bowl_inputs import history, postseason
from gambling.betsheets.ncaafb.bowls import (
    SIDES,
    cohort,
    decision,
    enrich,
    game_coverage,
    prepare,
    render_ledger,
    stamp,
    write_csv,
)


class BowlTests(unittest.TestCase):
    def setUp(self):
        self.at = stamp("2026-12-18T19:15:00Z")
        self.start = "2026-12-18T19:30:00Z"
        self.event = dict(
            event_id="42",
            away="A",
            home="B",
            description="A @ B",
            start_utc=self.start,
            physical_game=True,
            live=False,
            provenance=dict(
                url="book",
                attempt_id="one",
                snapshot_as_of_utc="2026-12-18T19:13:00Z",
                received_utc="2026-12-18T19:14:00Z",
            ),
            quotes=[
                dict(
                    market=m,
                    side=s,
                    market_id=m,
                    outcome_id=s,
                    price_id="x",
                    line=None
                    if m == "Moneyline"
                    else 55.5
                    if m == "Total"
                    else 3.5
                    if s == "Away"
                    else -3.5,
                    quote_status="OFFERED_PREGAME",
                    odds_american=-110,
                )
                for m in SIDES
                for s in SIDES[m]
            ],
        )
        self.game = dict(
            away="b", home="a", start=self.start, espn_id="52", state="pre", status="STATUS_SCHEDULED"
        )
        self.targets = {("a", "b"): "r"}
        self.row = dict(
            matchup="A @ B",
            tip="2026-12-18 13:30 CT",
            market="Spread",
            side="Away",
            line=3.5,
            odds=-110,
            status="eligibility",
            tier="Pass",
            ev=None,
            conditional_ev=None,
            p_win=None,
        )

    def prep(self):
        return prepare([self.event], [self.game], self.targets, self.at, {("one", "42"): ""})

    def test_both_clocks_and_live_flag(self):
        self.assertEqual(self.prep()[2][0]["matchup_status"], "CONFIRMED")
        self.game["state"] = "post"
        self.assertFalse(self.prep()[0])
        self.game.update(state="pre", start=self.at.isoformat())
        self.assertFalse(self.prep()[0])
        self.game["start"] = self.start
        self.event["live"] = True
        self.assertFalse(self.prep()[0])
        self.event.update(live=False, start_utc=self.at.isoformat())
        self.assertFalse(self.prep()[0])

    def test_playoff_branch_masked_until_resolved(self):
        self.game["home"] = None
        board, links, audit = self.prep()
        self.assertIsNone(board[0]["away_line"])
        self.assertEqual(audit[0]["matchup_status"], "PENDING_PLAYOFF_OPPONENT")
        row = enrich(self.row, links, "test")
        self.assertEqual(row["numeric_score_status"], "UNSCORED")
        self.assertEqual(row["odds"], -110)
        with self.assertRaises(ValueError):
            enrich(row | {"ev": 0.05}, links, "test")

    def test_wrong_opponent_or_ambiguous_match(self):
        for games in ([], [self.game, self.game], [self.game | {"away": "c"}]):
            self.assertEqual(
                decision(self.event, games, self.targets, self.at)[0], "SCHEDULE_UNRESOLVED"
            )

    def test_unlisted_game_never_falls_back_to_original_price(self):
        (audit,) = cohort([self.event], [], [self.game], self.targets, self.at)
        self.assertEqual(audit["listing"], "NOT_LISTED")
        self.assertIsNone(audit["event_id"])
        self.assertNotIn("quotes", audit)

    def test_reject_incomplete_history_and_wrong_season(self):
        archive = {"data/feature_audit/cfb_retrospective_schedule.csv": b"game_id,week"}
        with self.assertRaisesRegex(ValueError, "week 13"):
            history(archive, {13: []})
        with self.assertRaisesRegex(ValueError, "postseason"):
            postseason([{"season": {"year": 2026, "type": 2}}], {})

    def test_total_quote_and_score_in_views(self):
        row = self.row | dict(
            production="NO",
            market="Total",
            side="Under",
            selection="Under",
            tier="Lean",
            line=55.5,
            odds=-112.0,
            ev=0.01,
            adjusted_kelly=0,
            numeric_score_status="SCORED_EV",
            model_version="EXISTING-OU-RESEARCH-UNCHANGED",
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "all.csv"
            write_csv(path, [row])
            chat, export, _ = render_ledger(path)
        self.assertEqual(chat["rows"][0]["Bet"], "A @ B Under 55.5 (-112)")
        self.assertEqual(chat["rows"][0]["_metadata"]["numeric_score_status"], "SCORED_EV")
        self.assertEqual(export["rows"][0]["Score"], "SCORED_EV")
        self.assertEqual(export["rows"][0]["Adj. Kelly"], 0)

    def test_stale_quotes_rejected(self):
        self.event["provenance"]["snapshot_as_of_utc"] = "2026-12-18T18:10:00Z"
        with self.assertRaisesRegex(ValueError, "Stale"):
            self.prep()

    def test_six_contracts_and_ten_model_rows_are_separate(self):
        _, links, _ = self.prep()
        rows = [
            enrich(self.row | dict(market=q["market"], side=q["side"], line=q["line"]), links, "test")
            for q in self.event["quotes"]
            for _ in range(3 if q["market"] == "Spread" else 1)
        ]
        (summary,) = game_coverage(rows)
        self.assertEqual(summary["Sides offered"], 6)
        self.assertEqual(summary["Pass without P"], 10)
        self.assertEqual(summary["EV rows"], 0)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            list(game_coverage(rows[:-1]))

    def test_missing_price_and_broken_line_pair(self):
        self.event["quotes"][0].update(quote_status="NOT_OFFERED", odds_american=None)
        self.event["quotes"][2].update(line=4.5)
        board, links, _ = self.prep()
        self.assertIsNone(board[0]["away_ml"])
        self.assertIsNone(board[0]["away_line"])
        self.assertEqual(enrich(self.row, links, "test")["tier"], "Unscored")

    def test_passes_with_and_without_numeric_outputs(self):
        _, links, _ = self.prep()
        for field, value, status in [
            ("ev", None, "EVALUATED_NO_PROBABILITY"),
            ("ev", 0, "SCORED_EV"),
            ("conditional_ev", -0.01, "SCORED_CONDITIONAL_EV"),
            ("tier", "Unscored", "UNSCORED"),
        ]:
            row = enrich(self.row | {field: value}, links, "test")
            self.assertEqual(row["numeric_score_status"], status)
        with self.assertRaisesRegex(ValueError, "contract"):
            enrich(self.row | {"odds": -115}, links, "test")
