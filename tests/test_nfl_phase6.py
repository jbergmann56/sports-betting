"""Phase 6 offline tests with synthetic scores. Private databases are never required."""
from pathlib import Path
from types import SimpleNamespace
import json
import unittest

try:
    import numpy as np
    import pandas as pd
except ImportError:
    pd = None


class Phase6Evidence(unittest.TestCase):
    def test_snapshot_accounting(self):
        path = Path(__file__).resolve().parents[1]/"docs/research/nfl/2026-12-18-phase6.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(record["scope"], "RESEARCH_ONLY")
        live = record["observed"]
        counts = live["counts"]
        self.assertEqual(counts["ledger"], sum(counts[k] for k in
                                               ("manual", "shadow", "no_probability", "numerical")))
        self.assertEqual(len(live["sources"]), 17)
        self.assertEqual(live["shared_same_quote"], 0)
        self.assertEqual(live["shared_sides"], 1)
        self.assertEqual(sum(x["selected"] for x in live["vs_market"].values()), 22)
        self.assertEqual(sum(x.get("n", 0) for x in live["vs_market"].values()), 11)
        self.assertEqual(len(record["historical"]["rules"]), 77)
        self.assertEqual(record["joint"]["zero_support"], 3)
        self.assertEqual(record["season_2026"]["refunds"]["Total"]["status"], "NO_ELIGIBLE_LINES")


@unittest.skipIf(pd is None, "requires pandas and numpy")
class Phase6Methods(unittest.TestCase):
    def setUp(self):
        from scripts.research import nfl_phase6
        self.m = nfl_phase6

    def test_refunds_and_outcomes(self):
        game = SimpleNamespace(total=44, result=2)
        for market, side, line, expected in [
            ("Total", "Over", 44, 0), ("Total", "Under", 44.5, 1), ("Spread", "Home", -2, 0),
            ("Spread", "Away", 1.5, -1), ("Moneyline", "Away", None, -1)]:
            self.assertEqual(self.m.score_result(dict(market=market, side=side, line=line), game), expected)
        self.assertEqual(self.m.score_result(dict(market="Moneyline", side="Home"),
                                             SimpleNamespace(result=0, total=20)), 0)
        self.assertIsNone(self.m.score_result({}, SimpleNamespace(result=np.nan, total=np.nan)))
        with self.assertRaises(ValueError):
            self.m.score_result(dict(market="Spread", side="Over"), game)

    def test_pregame_freeze(self):
        a = dict(game="G", market="Spread", role="CHAMPION", time="2026-12-19T10:00:00-06:00")
        b = dict(a, time="2026-12-19T15:30:00Z")
        c = dict(a, role="CHALLENGER")
        self.assertEqual(self.m.first_forecasts([a, c, b]), [b, c])
        with self.assertRaises(ValueError):
            self.m.instant("2026-12-19T02:00:00")

    def test_prior_only(self):
        df = pd.DataFrame(dict(season=[2019, 2020, 2021]))
        self.assertEqual(self.m.earlier(df, 2020).season.tolist(), [2019])
        with self.assertRaises(ValueError):
            self.m.earlier(df, 2018)

    def test_prices(self):
        self.assertAlmostEqual(self.m.normalized(-110, -110), .5)
        self.assertAlmostEqual(self.m.normalized(200, -200), 1/3)
        with self.assertRaises(ValueError):
            self.m.normalized(0, -110)

    def test_match_and_half_lines(self):
        df = pd.DataFrame([dict(season=y, week=9, spread_line=3.5, total_line=40.5,
                                total=40, result=4, game_id=str(y)) for y in (2019, 2020)])
        joint, rates = self.m.joint_and_refunds(df, [2020])
        self.assertEqual(joint["mean_logloss"], 0)
        self.assertEqual(rates["Spread"]["n"], 0)
        self.assertEqual(rates["Total"]["n"], 0)
        self.assertEqual(rates["ML"]["n"], 1)
        df.loc[1, "total_line"] = 40.25
        with self.assertRaises(ValueError):
            self.m.joint_and_refunds(df, [2020])

    def test_paired_blocks(self):
        d = self.m.compare([1, 0], [.7, .3], [.5, .5], ["week", "week"])
        self.assertAlmostEqual(d["delta_brier"]["mean"], -.16)
        self.assertNotIn("interval", d["delta_brier"])
        with self.assertRaises(ValueError):
            self.m.losses([1], [1.2])

    def test_recombined_scores(self):
        from scripts.research.nfl_phase6_support import predict, index
        train = pd.DataFrame(dict(home_score=[17, 24], away_score=[24, 17],
                                  spread_line=[3, 3], total_line=[34, 34]))
        paired, mixed = predict(train, 3, 34)
        tie_push = index(0, 34, 3, 34)
        self.assertEqual(tie_push, 10)
        self.assertEqual(paired[tie_push], 0)
        self.assertAlmostEqual(mixed[tie_push], .0025)
        self.assertAlmostEqual(mixed.sum(), 1)
        self.assertTrue((mixed >= .99*paired).all())
        self.assertEqual(mixed.reshape(3, 3, 3)[0, 2].sum(), 0)
        self.assertEqual(predict(train, 3.5, 34.5)[1].reshape(3, 3, 3)[:, 1].sum(), 0)
        train.loc[0, "away_score"] = np.nan
        with self.assertRaises(ValueError):
            predict(train, 3, 34)

    def test_support_excludes_test_season(self):
        from scripts.research.nfl_phase6_support import review
        games = pd.DataFrame(dict(season=[2019, 2020, 2020], week=[9]*3,
                                  home_score=[21, 21, 17], away_score=[14, 14, 17],
                                  spread_line=[3]*3, total_line=[34]*3, game_id=["a","b","c"],
                                  result=[7, 7, 0], total=[35, 35, 34]))
        result = review(games, [2020])
        self.assertEqual(result["remaining"], 1)
        self.assertIsNone(result["mean_unfloored_loss"])
        self.assertEqual(result["misses"], [dict(game="c", revised=0.)])

    def test_december_coverage(self):
        m = self.m
        a = dict(event_id="E", market="Spread", quote_status="OFFERED_PREGAME",
                 away="A", home="B", side="Home", line="-3", american_odds="-110",
                 quote_id="Q", quote_as_of_utc="2026-12-18T17:00:00Z",
                 score_as_of_utc="2026-12-18T17:01:00Z", start_time_utc="2026-12-18T18:00:00Z",
                 release_role="CHAMPION", model_release_id=m.ID["CHAMPION"],
                 p_win="", p_win_given_decisive=".51")
        b = dict(a, release_role="CHALLENGER", model_release_id=m.ID["CHALLENGER"])
        result = m.december_coverage([[a,b],[a,dict(b, side="Away", line="3", quote_id="X")],
                                     [a,dict(b, american_odds="-115")],
                                     [a,dict(b, p_win_given_decisive="", derived_p_win_given_decisive=".49")]])
        self.assertEqual(result["same_contract"], 1)
        self.assertFalse(result["prospective_admission"])
        self.assertEqual(result["counts"], {"Spread/same_contract":1, "Spread/opposite_sides":1,
                                            "Spread/different_contract":1, "Spread/champion_only":1})
        for rows in ([a], [a,b,b], [a,dict(b,model_release_id="NFL_W8_FULL_SLOPE_20261026")]):
            with self.assertRaises(ValueError):
                m.december_coverage([rows])
