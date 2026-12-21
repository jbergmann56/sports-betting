"""Test decision-only metrics without adding observations to either cohort."""
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import ncaafb_p7_matched as audit
from .ncaafb_p7_prices import grade, results


def example():
    away = dict(market="Spread", espn_id="x", event_id="book", start_utc="t", quote_as_of_utc="q",
                odds=150, line=-7, side="Away", raw_p_win=.45, raw_p_loss=.30, raw_p_push=.25,
                cal_p_win=.375, cal_p_loss=.375, cal_p_push=.25, raw_ev=.375, cal_ev=.1875)
    home = dict(away, line=7, odds=-150, side="Home", raw_p_win=.30, raw_p_loss=.45,
                raw_ev=-.25, cal_ev=-.125)
    return [away, home]


class DecisionTests(unittest.TestCase):
    def test_paired_push_and_loss(self):
        scored = [grade(r, 9, 43) for r in example()]
        scored += [grade(dict(r, espn_id="y"), 7, 41) for r in example()]
        s = audit.summarize(scored, list(results(scored)))["Spread"]
        self.assertEqual((s["games"], s["pushes"], s["decisions"]), (2, 1, 1))
        for role, p in (("book", .4), ("raw", .6), ("cal", .5)):
            self.assertAlmostEqual(s["estimates"][role]["log_loss"], -math.log(p))
            self.assertAlmostEqual(s["estimates"][role]["brier"], (1-p)**2)
            self.assertAlmostEqual(s["estimates"][role]["calibration_gap"], p-1)
        self.assertIsNone(s["differences"]["cal_minus_raw"]["brier"]["paired_95"])

    def test_empty_and_push_only(self):
        self.assertIsNone(audit.summarize([], [])["Total"]["estimates"])
        rows = [grade(r, 7, 41) for r in example()]
        self.assertIsNone(audit.summarize(rows, list(results(rows)))["Spread"]["differences"])

    def test_refuse_wrong_grade_and_duplicate(self):
        rows = [grade(r, 9, 43) for r in example()]
        ref = list(results(rows))
        with self.assertRaises(ValueError):
            audit.summarize(rows * 2, ref)
        with self.assertRaises(ValueError):
            audit.summarize([rows[0], dict(rows[1], result="WIN")], ref)

    def test_paired_intervals(self):
        rows = [grade(dict(r, espn_id=str(i)), m, 43) for i, m in enumerate([9, 5]) for r in example()]
        report = audit.summarize(rows, list(results(rows)))["Spread"]
        diff = report["differences"]["cal_minus_raw"]["brier"]
        self.assertAlmostEqual(diff["change"], -.01)
        for v, expected in zip(diff["paired_95"], [-.11, .09], strict=True):
            self.assertAlmostEqual(v, expected)

    @unittest.skipUnless(os.environ.get("NCAAFB_DATA"), "private frozen archive")
    def test_complete_synthetic_cohort_in_temp_only(self):
        real = Path(os.environ["NCAAFB_DATA"]) / "daily/NCAAFB"
        folder = real / "phase7_20261219/commitment"
        rows = audit.read(folder / "forward.csv")
        with TemporaryDirectory() as tmp:
            t = Path(tmp)
            from .ncaafb_p7_forward import FEED, save
            run = t / "run"
            run.mkdir()
            events = []
            for game in {r["espn_id"]: r for r in rows}.values():
                teams = [dict(homeAway=k, id=game[k+"_id"], score=s) for k,s in (("away","24"),("home","17"))]
                events.append(dict(id=game["espn_id"], date=game["start_utc"],
                                   status={"type":dict(name="STATUS_FINAL", state="post", completed=True)},
                                   competitions=[dict(competitors=teams)]))
            save(run/"espn_bowls.json", dict(events=events))
            save(run/"sources.json", {"espn_bowls.json":dict(sha256=audit.sha(run/"espn_bowls.json"),
                 observed="2027-01-05T00:00:00Z", url=FEED)})
            save(run/"run_receipt.json", dict(mode="RESEARCH_REFRESH", score_utc="2027-01-05T00:01:00Z",
                 files={k:audit.sha(run/k) for k in ("sources.json","espn_bowls.json")}))
            with patch.object(Path, "glob", return_value=[run/"run_receipt.json"]), \
                    patch("scripts.research.ncaafb_p7_forward.now", return_value="2027-01-05T00:02:00Z"):
                output = audit.assess(real, t/"simulation")
                checked = audit.verify_review(real, t/"simulation", t/"supplement.json")
                self.assertEqual(checked["forward"], output["forward"])
                with self.assertRaises(FileExistsError):
                    audit.verify_review(real, t/"simulation", t/"supplement.json")
            self.assertTrue(output["all_graded"])
            self.assertEqual(output["settled_sides"], 204)
            for v in output["forward"].values():
                self.assertEqual(v["decisions"] + v["pushes"], 34)
            self.assertEqual(json.loads((t/"simulation/matched.json").read_bytes()), output)

    def test_prior_time_conflict(self):
        from .test_ncaafb_p7 import event, START, EARLY, LATE
        row = dict(espn_id="401874407", start_utc=START, away_id="2026", home_id="2393")
        with TemporaryDirectory() as tmp:
            run = Path(tmp)
            p = run / "espn_bowls.json"
            p.write_text(json.dumps({"events": [dict(event(), date=LATE)]}))
            proof = dict(run=run.name, observed=LATE, sha256=audit.sha(p))
            with self.assertRaisesRegex(ValueError, "IDENTITY_OR_START_CHANGED"):
                audit.check_history([run], [proof], [row], EARLY)

    def test_reject_unmatched_or_corrupt_review(self):
        with TemporaryDirectory() as tmp:
            run = Path(tmp)
            path = run / "review.json"
            games = run / "games.csv"
            games.write_text("real")
            original = dict(checked="original", states={"PENDING":34}, hashes={"games.csv":audit.sha(games)})
            path.write_text(json.dumps(original))
            def replay(root, dest):
                dest.mkdir()
                (dest / "review.json").write_text(json.dumps(dict(original, checked="replay")))
                return {"checked": "replay"}
            with patch.object(audit, "assess", side_effect=replay):
                games.write_text("changed")
                with self.assertRaisesRegex(ValueError, "Changed review evidence"):
                    audit.verify_review(run, run, run/"extra.json")
                path.write_text(json.dumps(dict(original, states={"FINAL":34})))
                with self.assertRaisesRegex(ValueError, "differs"):
                    audit.verify_review(run, run, run/"extra.json")
                self.assertFalse((run/"extra.json").exists())
