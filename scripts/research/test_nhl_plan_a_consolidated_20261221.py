from pathlib import Path
import csv
import json
import unittest
from datetime import date,timedelta
import nhl_plan_a_windows_20261221 as window
import nhl_plan_a_reconcile_20261221 as pooled

ROOT = Path(__file__).resolve().parents[2]/"docs/research/results"


def sample(i, week):
    return dict(date=str(window.START+timedelta(days=7*week)), game_id=i, line=6.5, eligible=True,
                final_goals=7, **dict(zip(window.RELEASES,[(.5,0,.5),(.6,0,.4)])))


class WindowTests(unittest.TestCase):
    def closed(self, rows, ordered=True):
        return window.evaluate(rows,through=date(2027,2,14),coverage_closed=True,ordered=ordered)

    def test_weighted_block_repetition(self):
        rows = [sample(i,i) for i in range(4)]+[dict(sample(4,0),final_goals=5)]
        result = self.closed(rows)
        self.assertEqual(result["draws"],256)
        self.assertAlmostEqual(result["paired"],(-.09*4+.11)/5)
        self.assertEqual(len(result["leave_one_out"]),4)

    def test_missing_block_and_push(self):
        r = dict(sample(1,1),line=6,final_goals=6)
        r[window.RELEASES[1]] = (.4,.2,.4)
        out = self.closed([r])
        self.assertIsNone(out["interval"])
        self.assertAlmostEqual(out["paired"],-.09)
        self.assertIsNone(self.closed([])["paired"])
        with self.assertRaises(ValueError):
            self.closed([r],False)

    def test_binary(self):
        self.assertIsNone(self.closed([sample(0,0)],False)["interval"])
        x = self.closed([sample(0,0),sample(1,7)],False)
        self.assertEqual(x["draws"],10000)
        self.assertEqual(x["observed_minus_forecast"],[.5,.4])
        self.assertAlmostEqual(x["paired"],-.09)

    def test_no_interim_or_duplicates(self):
        a = sample(0,0)
        with self.assertRaises(ValueError):
            window.evaluate([a],through=date(2027,1,16),coverage_closed=True,ordered=True)
        for rows in ([a,a],[dict(a,eligible=False)],[sample(1,4)]):
            with self.assertRaises(ValueError):
                self.closed(rows)


class Audit(unittest.TestCase):
    def test_replay_and_negative_controls(self):
        base = json.loads((ROOT/"2026-12-20-nhl-plan-a-80.json").read_text())
        extra = json.loads((ROOT/"2026-12-21-nhl-plan-a-replay-input.json").read_text())
        finals = extra.pop("finals")
        result = pooled.analyze(base,extra,finals)
        archived = json.loads((ROOT/"2026-12-21-nhl-plan-a-reconciled.json").read_text())
        for key,rows in result["versus_day0"].items():
            for j,est in enumerate(rows):
                stored = archived["versus_day0"][key][j]
                self.assertAlmostEqual(est["delta"],stored["delta"],12)
                for metric in ["nominal95","omit_range"]:
                    for a,b in zip(est[metric], stored[metric]):
                        self.assertAlmostEqual(a,b,12)
        with self.assertRaises(ValueError):
            pooled.analyze(base,dict(extra,rows=extra["rows"]+[extra["rows"][0]]),finals)
        with self.assertRaises(ValueError):
            pooled.analyze(base,extra,[dict(f,state="LIVE") for f in finals])
        with self.assertRaises(ValueError):
            pooled.analyze(base,dict(extra,source=dict(preserved_utc="2026-12-22T00:00:00+00:00")),finals)

    def test_counts(self):
        base = json.loads((ROOT/"2026-12-20-nhl-plan-a-80.json").read_text())
        self.assertEqual(sum(base["prior_games_by_date"].values()),79)
        self.assertEqual(pooled.counts(base)["2026-12-19"],9)
        with self.assertRaises(ValueError):
            pooled.counts(dict(base,prior_games_by_date=pooled.counts(base)))

    def test_conservation(self):
        obj = json.loads((ROOT/"2026-12-21-nhl-plan-a-reconciled.json").read_text())
        self.assertEqual(sum(obj["games_by_date"].values()),88)
        for k,results in obj["versus_day0"].items():
            for j,v in enumerate(results):
                self.assertAlmostEqual(v["delta"],obj["scores"][k][j]-obj["scores"][k[:3]+pooled.DAY][j],12)
        for k,v in obj["totals"].items():
            self.assertAlmostEqual(v["push_log_loss"]+82/88*v["decided_log_loss"],obj["scores"][k][1],12)

    def test_manifest_and_boundary(self):
        with (ROOT/"2026-12-21-nhl-evidence-index.csv").open() as stream:
            paths = list(csv.DictReader(stream))
        self.assertEqual(len(paths),351)
        self.assertEqual(len({x["path"] for x in paths}),350)
        self.assertTrue(all(x["path"].startswith(("docs/research/","scripts/research/")) for x in paths))
        data = json.loads((ROOT/"2026-12-21-nhl-shadow-replay.json").read_text())
        self.assertIs(data["certified"],False)
        self.assertEqual(max(data["maximum_absolute_error"].values()),0)
        self.assertLess(max(data["metrics_abs_diff"].values()),1e-12)
