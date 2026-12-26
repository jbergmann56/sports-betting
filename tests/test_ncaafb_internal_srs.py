import csv, os, tempfile, unittest
from pathlib import Path
try:
    import numpy as np
except ImportError:  # offline CI has no research stack
    raise unittest.SkipTest('numpy not installed')
from gambling.betsheets.ncaafb import internal_srs as s

HEAD = "game_id,season,week,start_date,completed,neutral_site,away_points,home_points,a,h,season_type,away_division,home_division"
def sched(rows):
    d = Path(tempfile.mkdtemp()) / "s.csv"
    d.write_text(HEAD + "\n" + "\n".join(rows) + "\n")
    return d

class Engine(unittest.TestCase):
    def test_exact_two_team_solution_and_hfa(self):
        # A beats B by 10 at A's... away win: away margin 10 + 2.5 hfa credit => A-B = 12.5, mean zero
        g = [(w, "a", "b", 30.0, 20.0, False) for w in range(1, 6)]
        r = s.weekly_ratings(g)[5]
        self.assertAlmostEqual(r["a"] - r["b"], 12.5, places=9)
        self.assertAlmostEqual(r["a"] + r["b"], 0, places=9)
        n = [(w, "a", "b", 30.0, 20.0, True) for w in range(1, 6)]
        self.assertAlmostEqual(s.weekly_ratings(n)[5]["a"] - s.weekly_ratings(n)[5]["b"], 10.0, places=9)

    def test_only_completed_fbs_regular(self):
        p = sched(["1,2026,1,x,True,False,30,20,a,b,regular,fbs,fbs",
                   "2,2026,2,x,False,False,,,a,b,regular,fbs,fbs",
                   "3,2026,3,x,True,False,50,0,a,c,regular,fcs,fbs",
                   "4,2026,4,x,True,False,50,0,a,c,postseason,fbs,fbs"])
        self.assertEqual(len(s.load_games(p)), 1)
        with self.assertRaises(ValueError):
            s.load_games(sched(["1,2026,1,x,False,False,,,a,b,regular,fbs,fbs"]))

    def test_future_week_does_not_change_earlier_rating(self):
        base = [(w, "a", "b", 30.0, 20.0, False) for w in range(1, 6)]
        extra = base + [(6, "a", "b", 0.0, 99.0, False)]
        self.assertEqual(s.weekly_ratings(base)[5], s.weekly_ratings(extra, teams=["a", "b"])[5])

@unittest.skipUnless(os.environ.get("NCAAFB_RUN_DIR"), "needs a private NCAAFB run directory")
class EngineParity(unittest.TestCase):
    def test_reproduces_frozen_slope_features(self):
        run = Path(os.environ["NCAAFB_RUN_DIR"])
        games = s.load_games(run / "model_input.csv")
        rat = s.weekly_ratings(games)
        feats = list(csv.DictReader((run / "features.csv").open()))
        self.assertTrue(feats)
        worst = 0.0
        for f in feats:
            wk = int(f["week"])
            w = np.array([-1.5, -.5, .5, 1.5])
            slope = lambda t: float(w @ np.array([rat[k][t] for k in range(wk - 4, wk)])) / 5
            worst = max(worst, abs(slope(f["a"]) - slope(f["h"]) - float(f["slope_diff"])))
        self.assertLess(worst, 1e-9)
