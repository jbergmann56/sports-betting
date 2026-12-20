import json
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.ncaafb import bowl_tracking as tracker
from gambling.betsheets.ncaafb.bowl_cash import (
    apply_links,
    reviewed_matches,
    split_wallet,
)
from gambling.betsheets.ncaafb.bowl_inputs import PLAYOFF_IDS, extend_bracket, stamp
from gambling.betsheets.ncaafb.bowl_spplus import compare
from gambling.betsheets.ncaafb.bowls import decision

TIP = "2027-01-15T00:30:00Z"
QUOTE = "2027-01-10T10:00:00Z"
SCORE = "2027-01-10T10:01:00Z"
AFTER = "2027-01-15T00:31:00Z"


class Tracking(unittest.TestCase):
    def setUp(self):
        self.row = dict(
            event_id="1",
            quote_id="2",
            matchup="A @ B",
            espn_id="401874300",
            matchup_status="CONFIRMED",
            quote_as_of_utc=QUOTE,
            score_utc=SCORE,
            start_utc=TIP,
            market="Spread",
            side="Away",
            line="+3",
            odds="-110",
            ev=".01",
            run="sample",
            tier="Lean",
            model_version="test",
            segment="M",
            full_kelly=".05",
            adjusted_kelly="",
            p_win=".52",
            p_push=".01",
            tip="2027-01-14 18:30 CT",
            ledger_sha256="digest",
        )
        self.game = dict(
            away="b",
            home="a",
            away_points=13,
            home_points=10,
            espn_id="401874300",
            status="STATUS_FINAL",
            start=TIP,
        )
        self.ticket = dict(
            legs_json=json.dumps([dict(event_id=1, period="Game", event_date=TIP)]),
            market="Spread",
            direction="Away",
            price_american=-110,
            selection="A +3",
            placed_utc="2027-01-10T12:00:00Z",
        )
        self.link = dict(
            run="sample",
            quote_id="2",
            model_version="test",
            reviewer="Reviewer",
            reviewed=True,
            reviewed_utc=AFTER,
            ledger_sha256="digest",
            bovada_reference="t",
            evidence_reference="review receipt",
        )

    def test_grade_respects_reversed_teams_and_pushes(self):
        self.assertEqual(tracker.grade(self.row, self.game), ("PUSH", 0.0))
        win = self.row | dict(line="3.5")
        self.assertAlmostEqual(tracker.grade(win, self.game)[1], 100 / 110)
        self.assertEqual(tracker.grade(self.row | dict(line="2"), self.game), ("LOSS", -1.0))
        self.assertEqual(
            tracker.grade(self.row | dict(side="Home", market="Moneyline"), self.game)[0], "WIN"
        )
        self.assertEqual(
            tracker.grade(self.row | dict(side="Under", line=24, market="Total"), self.game)[0], "WIN"
        )
        with self.assertRaises(ValueError):
            tracker.grade(win, self.game | {"away": "other"})

    def test_single_last_valid_quote_and_no_lookahead(self):
        updated = self.row | dict(quote_id="new", score_utc="2027-01-11T00:00:00Z")
        settled = list(
            tracker.settlements([updated, self.row, self.row | dict(score_utc=TIP)], [self.game])
        )
        self.assertEqual([r["quote_id"] for r in settled], ["new"])
        for patch in (
            dict(score_utc=TIP),
            dict(quote_as_of_utc=TIP),
            dict(matchup_status="PENDING"),
            dict(espn_id="unknown"),
            dict(quote_id=""),
        ):
            self.assertEqual(list(tracker.settlements([self.row | patch], [self.game])), [])
        self.assertFalse(
            list(tracker.settlements([self.row], [self.game | dict(status="STATUS_IN_PROGRESS")]))
        )

    def test_paper_return_and_calibration(self):
        settled = list(tracker.settlements([self.row | dict(line=2)], [self.game]))
        all_rows, positives = tracker.performance(settled)
        self.assertEqual(positives["flat_roi"], -1.0)
        self.assertEqual(all_rows["mean_full_kelly_return"], -0.05)
        self.assertIsNone(all_rows["mean_adj_kelly_return"])
        self.assertAlmostEqual(all_rows["win_brier"], 0.52**2)
        self.assertNotIn("cash_pnl", positives)

    def test_conditional_push_excluded(self):
        r = self.row | dict(ev="", conditional_ev=".05", conditional_probability=".56")
        self.assertFalse(list(tracker.settlements([r], [self.game])))
        (one,) = tracker.settlements([r | dict(line="4")], [self.game])
        self.assertIn("decisive", one["segment"])

    def test_movement_and_signal_separate(self):
        a = self.row | dict(ev="-.01")
        for patch, change in [(dict(line=4), "LINE"), (dict(odds=120), "PRICE"), (dict(), "UNCHANGED")]:
            (delta,) = tracker.movements([a], [self.row | patch])
            self.assertEqual(delta["change"], change)
            self.assertEqual(delta["signal"], "NEW_POSITIVE")
        (removed,) = tracker.movements([self.row], [])
        self.assertEqual(removed["signal"], "DROPPED_POSITIVE")

    def test_all_playoff_ids_confirmed_only(self):
        event = dict(away="A", home="B", physical_game=True, start_utc=TIP, live=False)
        for gid in PLAYOFF_IDS:
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp)
                (out / "model_input.csv").write_text(
                    "game_id,season,week,start_date,completed,a,h,actual_phase,season_type,away_division,home_division\noriginal,2026,16,x,False,c,d,postseason,regular,fbs,fbs\n"
                )
                game = self.game | dict(espn_id=gid, status="STATUS_SCHEDULED", state="pre")
                targets = {}
                self.assertFalse(extend_bracket([event], [game | dict(away=None)], targets, out))
                self.assertEqual(extend_bracket([event], [game], targets, out), ["CFP_" + gid])
                self.assertEqual(decision(event, [game], targets, stamp(SCORE))[0], "CONFIRMED")
                self.assertNotIn("CFP_", (out / "model_input.csv").read_text())
                self.assertIn("CFP_" + gid, (out / "playoff_input.csv").read_text())

    def test_published_probability_reversal_and_nulls(self):
        source = dict(
            team1="B",
            team2="A",
            winner="A",
            winner_probability=0.6,
            margin=5,
            kickoff=TIP,
            source_reference="sample",
        )
        r = self.row | dict(market="Moneyline", odds=110, matchup="A (#1) @ B")
        (result,) = compare([r], [source])
        self.assertAlmostEqual(result["published_spplus_ml_ev_research"], 0.26)
        self.assertEqual(result["ev"], r["ev"])
        for sources in ([], [source, source], [source | dict(kickoff=AFTER)]):
            self.assertIsNone(compare([r], sources)[0]["published_spplus_ml_ev_research"])
        self.assertIsNone(
            compare([r | dict(matchup_status="PENDING")], [source])[0][
                "published_spplus_ml_ev_research"
            ]
        )
        self.assertIsNone(compare([self.row], [source])[0]["published_spplus_ml_ev_research"])

    def test_wallet_conservation_and_unknown_funds(self):
        def item(parts):
            return {
                "aggregate": {
                    "wallet": {
                        "delta": {
                            "byType": {k: {"total": v} for k, v in parts.items()},
                            "total": sum(parts.values()),
                        }
                    }
                }
            }

        items = [item({"LockedFunds": -10, "BonusFunds": -2}), item({"UnlockedFunds": 22}), item({})]
        self.assertEqual(split_wallet(items, 1000), (1200, -200))
        with self.assertRaises(ValueError):
            split_wallet(items, 999)
        with self.assertRaises(ValueError):
            split_wallet([item({"Unknown": 1})], 100)

    def test_explicit_review_exact_contract_and_timing(self):
        tickets = {"t": (self.ticket, -100)}
        self.assertEqual(reviewed_matches([], [self.row], tickets), [])
        links = reviewed_matches([self.link], [self.row], tickets)
        other = self.row | dict(segment="different")
        apply_links([self.row, other], dict(links=links))
        self.assertEqual(self.row["cash_pnl"], -1.0)
        self.assertNotIn("cash_pnl", other)
        for change in (
            dict(score_utc=TIP),
            dict(line=2),
            dict(odds=120),
            dict(ledger_sha256="other"),
            dict(event_id="other"),
            dict(segment=""),
        ):
            with self.assertRaises(ValueError):
                reviewed_matches([self.link], [self.row | change], tickets)
        with self.assertRaises(ValueError):
            reviewed_matches([self.link, self.link], [self.row], tickets)


class Research(unittest.TestCase):
    def test_holdout_overlap_fails(self):
        try:
            import pandas as pd

            from scripts.research.bowl_candidates import evaluate, fit
        except ImportError:
            self.skipTest("Model dependencies required")
        with self.assertRaises(ValueError):
            fit(pd.DataFrame({"year": [2023]}))
        with self.assertRaises(ValueError):
            evaluate(pd.DataFrame({"year": [2023]}), {"years": [2023]})
