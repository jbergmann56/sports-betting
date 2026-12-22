"""New NFL reporting contract, with legacy archive controls."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from gambling.core.quotes import QuoteSide
from gambling.models.base import binary_probability_row, push_possible, QUALIFIED
from gambling.models.nfl import live
from gambling.models.nfl.rev2_legacy import adapt_dual_sheet, CHAMPION_SLATE
from gambling.pipeline import nfl_v1 as v1
from gambling.pipeline.nfl import RUN_MAPPINGS
from gambling.scoring.sheet import Authority, assemble
from tests.test_nba_adapter import MODEL_ENV


def sheet(legacy=False):
    quotes = [QuoteSide("NFL", "G", "2026-12-20T21:00:00Z", "A", "H", "Moneyline", side, team,
                        None, odds, team, "2026-12-18T12:00:00Z", "OFFERED_PREGAME")
              for side, team, odds in [("Away", "A", 200), ("Home", "H", -240)]]
    record = dict(away="A", home="H", market="Moneyline", champion_tier="A", champion_signal="x",
                  challenger_rule="rule")
    for prefix, action in [("champion", "POSITIVE EV"), ("challenger", "SHADOW POSITIVE EV")]:
        for field, value in dict(selection="A", action=action, p=.4, ev=.2, full_kelly=.1,
                                 line="", odds=200).items():
            record[prefix + "_" + field] = value
    mapping = RUN_MAPPINGS[live.CUTOFF_SLATE]
    authority = Authority([dict(release_id=rid, role=role, scoring_authority=role == "CHAMPION",
                                wagering_authorized=role == "CHAMPION", effective_from_utc="2026-12-08")
                           for rid, _, role in mapping])
    kwargs = {"legacy_replay": True} if legacy else {}
    scores = adapt_dual_sheet([record], quotes, None, "fixture", mapping=mapping, **kwargs)
    return assemble(quotes, scores, authority)


class Reporting(unittest.TestCase):
    def test_refunded_tie_and_both_complements(self):
        for r in sheet():
            self.assertNotEqual(r["status"], "PRODUCTION_QUALIFIED")
            self.assertTrue(all(r[f] is None for f in ("p_push", "p_loss", "p_win", "derived_p_win",
                                                       "derived_p_loss", "derived_p_push", "adjusted_kelly")))
            if r["side"] == "Home":
                self.assertAlmostEqual(r["derived_p_win_given_decisive"], .6)
                self.assertIsNone(r["ev"])
                continue
            self.assertEqual(r["push_probability_status"], "UNKNOWN")
            self.assertEqual(r["p_win_given_decisive"], .4)
            self.assertEqual(r["ev_basis"], "CONDITIONAL_DECISIVE")
            self.assertEqual(r["full_kelly_basis"], "CONDITIONAL_SINGLE_BET_DIAGNOSTIC")
            self.assertAlmostEqual(r["ev"], .2)
            self.assertAlmostEqual(r["full_kelly"], .1)
            if r["model_release_id"] == CHAMPION_SLATE:
                self.assertTrue(r["release_wager_authorized"])
                self.assertEqual(r["action_class"], QUALIFIED)
                self.assertEqual(r["status"], "QUALIFIED_NOT_WAGER_AUTHORIZED")
                self.assertIn("TIE", r["status_reason"])

    def test_legacy_replay_and_non_nfl_isolation(self):
        old = next(r for r in sheet(True) if r["status"] == "PRODUCTION_QUALIFIED")
        self.assertEqual((old["p_win"], old["p_push"], old["ev_basis"]), (.4, 0, "UNCONDITIONAL"))
        self.assertFalse(push_possible("Moneyline", None))
        for sport, market, line in [("NBA", "Moneyline", None), ("NFL", "Spread", 3)]:
            q = QuoteSide(sport, "G", "", "A", "H", market, "Away", "A", line, 200, "q",
                          "2026-12-18", "OFFERED_PREGAME")
            s = binary_probability_row(release_id="X", quote_id="q", p_win=.4,
                                       push_possible=push_possible(market, line), action_class=QUALIFIED)
            auth = Authority([dict(release_id="X", role="CHAMPION", effective_from_utc="2026-01-01",
                                   scoring_authority=True, wagering_authorized=True)])
            self.assertEqual(assemble([q], [s], auth)[0]["status"], "PRODUCTION_QUALIFIED")

    def test_contract_id_tracks_terms_across_prices_and_releases(self):
        r = sheet()[0]
        ident = v1.contract_id(r)
        self.assertTrue(ident)
        self.assertEqual(ident, v1.contract_id(dict(r, model_release_id="other", quote_id="other",
                                                     american_odds="+200.00", quote_as_of_utc="later")))
        for field, val in [("event_id", "G2"), ("market", "Spread"), ("side", "Home"),
                           ("line", 3), ("american_odds", 205), ("bookmaker", "other")]:
            self.assertNotEqual(ident, v1.contract_id(dict(r, **{field: val})))

    def test_short_sheet_and_export_preserve_identity_and_basis(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            result = v1.write_v1(p, sheet(), board=dict(source_kind="PUBLIC_FEED_CAPTURE"), run_id="R",
                                 week=15, slate_boundary="2026-12-17", pairs={}, slate_releases=set())
            with (p / "master_betsheet_pos_ev.csv").open(encoding="utf-8-sig") as f:
                short = list(csv.DictReader(f))
            data = json.loads((p / "betsheet_v1.json").read_text())["rows"]
            self.assertEqual(len({r["contract_id"] for r in data}), 2)
            self.assertEqual(result["positive_ev_contracts"], 1)
            self.assertEqual({r["Qualification"] for r in short}, {"Research", "Challenger"})
            self.assertEqual({r["Contract ID"] for r in short}, {v1.contract_id(sheet()[0])})
            for r in short:
                self.assertIn("Conditional", r["EV Basis"])
                self.assertIn("Uncalibrated shadow", r["Adjusted Kelly Basis"])
                self.assertEqual(r["Release Adjusted Kelly"], v1.DASH)
                self.assertEqual(float(r["Odds"]), 200)


@unittest.skipUnless(MODEL_ENV, "requires model dependencies")
class Cutoffs(unittest.TestCase):
    def test_endpoints_and_legacy_driver(self):
        fix = Path(__file__).parent / "fixtures/chatgpt_nfl_authority_v1"
        history = fix / "history.csv"
        wi = live.week_inputs(live.read_games(history), 12)
        with tempfile.TemporaryDirectory() as d:
            for mode, through in [(live.CUTOFF_SLATE, 11), (live.CUTOFF_FROZEN, 7)]:
                work = Path(d) / mode
                run = live.run_week_scorer(work, fix / "w12_board.json", history, 12, wi["cutoff"],
                                           wi["prev_games"], feature_cutoff=mode)
                self.assertEqual(run["metadata"]["feature_cutoff_week"], through)
                self.assertTrue(run["metadata"]["checks"]["no_scoring_week_inputs"])
                with (work / "scoring/both_side_inputs.csv").open(encoding="utf-8") as f:
                    self.assertEqual({r["feature_cutoff_week"] for r in csv.DictReader(f)}, {str(through)})
                self.assertNotIn("week9_complete", run["metadata"])
                self.assertIn("board.json", run["metadata"]["source_prices"])
            old = live.run_week_scorer(Path(d) / "legacy", fix / "w12_board.json", history, 12,
                                       wi["cutoff"], wi["prev_games"], legacy_replay=True)
            self.assertIn("week9_complete", old["metadata"])
            self.assertEqual(old["sheet_bytes"], run["sheet_bytes"])
