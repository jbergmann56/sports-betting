"""Phase 7 checks. The prospective test uses synthetic fixtures only in a temporary directory."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.research.ncaafb_p7 import fit, read, sha, sources, tilted
from scripts.research.ncaafb_p7_forward import FEED, final_state, lock, review, save
from scripts.research.ncaafb_p7_prices import grade, pair

EARLY = "2026-12-20T06:00:00+00:00"
START = "2026-12-21T16:00:00+00:00"
LATE = "2026-12-22T13:00:00+00:00"
LATER = "2026-12-23T13:00:00+00:00"


def event(a=24, h=17):
    return dict(id="401874407", date=START, status={"type": dict(
        name="STATUS_FINAL", completed=True, state="post")},
        competitions=[dict(competitors=[dict(id="2026", homeAway="away", score=str(a)),
                                        dict(id="2393", homeAway="home", score=str(h))])])


class Evidence(unittest.TestCase):
    row = dict(espn_id="401874407", start_utc=START, away_id="2026", home_id="2393")

    def test_holdout_and_duplicates(self):
        r = (2024, 9, "game", 0., 50., 3, 53)
        for training in ([], [r], [r, r]):
            with self.assertRaises(ValueError):
                fit(None, training, 2025 if len(training) == 2 else 2024)

    def test_pregame_final_and_clock(self):
        self.assertEqual(final_state(self.row, event(), LATE, EARLY), ("FINAL", (7, 41)))
        self.assertEqual(final_state(self.row, event(), START, EARLY)[0], "CLOCK_CONFLICT")
        self.assertEqual(final_state(self.row, event(21, 21), LATE, EARLY)[0], "INVALID_SCORE")

    def test_nonfinal(self):
        e = event()
        e["status"]["type"].update(completed=False, name="STATUS_IN_PROGRESS", state="in")
        self.assertEqual(final_state(self.row, e, LATE, EARLY), ("PENDING", None))
        self.assertEqual(final_state(self.row, None, LATE, EARLY)[0], "MISSING_EVENT")
        self.assertEqual(final_state(self.row, dict(e, date=LATE), LATE, EARLY)[0], "IDENTITY_OR_START_CHANGED")
        self.assertEqual(final_state(self.row, dict(e, id="other"), LATE, EARLY)[0], "IDENTITY_OR_START_CHANGED")

    def test_pushes_and_inversion(self):
        for market, side, line, outcome in (
                ("Moneyline", "Away", "", "WIN"), ("Moneyline", "Home", "", "LOSS"),
                ("Spread", "Away", -7, "PUSH"), ("Spread", "Home", 7, "PUSH"),
                ("Total", "Under", 41, "PUSH"), ("Total", "Over", 41.5, "LOSS")):
            r = grade(dict(market=market, side=side, line=line, odds=-110), 7, 41)
            self.assertEqual(r["result"], outcome)
            if outcome == "PUSH":
                self.assertEqual(r["unit_return"], 0)


@unittest.skipUnless(os.getenv("NCAAFB_DATA"), "Requires the sealed archives")
class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(os.environ["NCAAFB_DATA"])
        root = data / "daily/NCAAFB"
        cls.base = root / "2026-12-19/20261220T034301Z_f480a9cb"
        cls.p6 = root / "phase6_20261219_verified"
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.folder = Path(cls.temp.name)
        cls.dest = cls.folder / "lock"
        cls.info = lock(root / "research_20261218/validation", data, cls.base, cls.p6, cls.dest)
        cls.pin = sha(cls.dest / "lock.json")
        cls.rows = read(cls.dest / "forward.csv")

    def test_original_and_ledger(self):
        sources(self.p6, self.base)
        self.assertEqual(len(list(pair(self.rows))), 102)
        self.assertEqual(self.info["positive"], {"raw": 87, "cal": 80})
        old = {r["quote_id"]: r for r in read(self.p6 / "research.csv")}
        for r in self.rows:
            self.assertEqual(r["production"], "NO")
            self.assertEqual(float(r["cal_adjusted_kelly"]), 0.)
            self.assertEqual(r["odds"], old[r["quote_id"]]["odds"])
            self.assertAlmostEqual(float(r["raw_ev"]), float(old[r["quote_id"]]["ev"]))
            self.assertAlmostEqual(sum(float(r["cal_p_" + s]) for s in ("win", "loss", "push")), 1.)
        with self.assertRaises(ValueError):
            list(pair(self.rows + [self.rows[0]]))

    def test_seasons_and_support(self):
        params = json.loads((self.dest / "calibration.json").read_bytes())
        self.assertEqual([v["games"] for v in params.values()], [415, 858, 1306])
        for year, v in params.items():
            self.assertLess(max(v["train_years"]), int(year))
        self.assertEqual(len(read(self.dest / "season_tests.csv")), 1278*3)
        self.assertEqual(len(read(self.dest / "november.csv")), 322)
        self.assertEqual(len(read(self.dest / "excluded_november.csv")), 62)
        m = sources(self.p6, self.base)
        u = tilted(m, m.weights(5, 50)[0], 5, 50, params["2026"])
        v = tilted(m, m.weights(-5, 50)[0], -5, 50, params["2026"])
        self.assertAlmostEqual(float(u[m.margin > 0].sum()), float(v[m.margin < 0].sum()))

    def test_ignore_prelock(self):
        report = review(self.dest, self.pin, [self.base], self.folder / "initial")
        self.assertEqual(report["settled_sides"], 0)
        self.assertEqual(report["markets"], [])
        with self.assertRaises(ValueError):
            review(self.dest, "bad", [], self.folder / "bad")

    def snapshot(self, name, obs, score):
        dest = self.folder / name
        dest.mkdir()
        save(dest / "espn_bowls.json", dict(events=[event(score)]))
        save(dest / "sources.json", {"espn_bowls.json": dict(
            sha256=sha(dest / "espn_bowls.json"), observed=obs, url=FEED)})
        save(dest / "run_receipt.json", dict(mode="RESEARCH_REFRESH", score_utc=obs,
                                             files={f.name: sha(f) for f in dest.iterdir()}))
        return dest

    @patch("scripts.research.ncaafb_p7_forward.now", return_value=LATER)
    def test_synthetic_duplicate_and_correction(self, _):
        first = self.snapshot("first", LATE, 24)
        second = self.snapshot("second", LATER, 27)
        report = review(self.dest, self.pin, [first, first], self.folder / "final")
        self.assertEqual(report["settled_sides"], 6)
        self.assertEqual(len(report["markets"]), 3)
        self.assertEqual(sum(x["decisive"] for x in report["markets"]), 2)
        report = review(self.dest, self.pin, [first, second], self.folder / "correction")
        self.assertEqual(report["settled_sides"], 0)
        self.assertEqual(report["states"]["FINAL_CONFLICT"], 1)
        (second / "espn_bowls.json").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            review(self.dest, self.pin, [second], self.folder / "changed")
