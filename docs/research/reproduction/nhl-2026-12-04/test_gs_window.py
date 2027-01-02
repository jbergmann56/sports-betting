import unittest
from collections import Counter
from statistics import fmean

import gs_window as w
import v11_selection as sel


def table(name):
    return w.v.records((w.v.HERE/(name+".csv")).read_bytes())


class Windows(unittest.TestCase):
    @staticmethod
    def fixture():
        return [dict(game_id=str(i),status="TRAIN",role="development",bucket=i%5,season_end=str(2022+i//5),
                     home_goals=1+i%2,away_goals=2-i%2,margin=2*(i%2)-1) for i in range(10)]

    def test_dual_fit(self):
        rows = self.fixture()
        bins,pool,weights,sizes = w.two_year(rows,2024)
        self.assertEqual(sizes,(2,2,2,2,2))
        self.assertEqual(pool[11],.5)
        self.assertEqual(bins[4,13],.5)
        self.assertEqual(weights[4][-1],510)

    def test_chronology_and_labels(self):
        rows = self.fixture()
        for changes in (dict(season_end="2024"),dict(status="EVALUATION"),dict(role="holdout_2025"),
                        dict(game_id="2"),dict(season_end="2021")):
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                w.two_year([dict(rows[0],**changes)]+rows[1:],2024)

    def test_whole_slate(self):
        rows = [r for r in table("gs_window_dates") if r["mode"]=="stored"]
        self.assertEqual(len(rows),len({r["date"] for r in rows}))
        self.assertEqual(len(rows),536)
        self.assertTrue(all(r["training_end"]<r["date"] and r["date"] not in w.EXCLUSIONS[r["year"]] for r in rows))
        self.assertEqual(sum(int(r["games"]) for r in rows),3911)
        self.assertEqual(sum(r["source_role"]=="holdout_2025" for r in rows),178)

    def test_prior_ledger(self):
        rows = [r for r in table("gs_window_dates") if r["mode"]=="stored" and r["year"]=="2025"]
        ref = {r["date"]:r for r in table("gs_one_year_dates") if r["year"]=="2025"}
        self.assertEqual(len(rows),len(ref))
        for r in rows:
            for m in w.yr.METRICS:
                self.assertEqual(r["one_"+m],ref[r["date"]]["one_"+m])
                self.assertEqual(r["two_"+m],ref[r["date"]]["v13_"+m])

    def test_paired_scores(self):
        rows = [r for r in table("gs_window_dates") if r["mode"]=="stored"]
        tests = table("gs_window_tests")
        self.assertEqual(len(tests),9)
        adjusted = w.v.holm({i:float(t["p"]) for i,t in enumerate(tests)})
        for i,t in enumerate(tests):
            m = t["score"]
            sub = [r for r in rows if r["year"]==t["year"] and (m!="decisive_log" or int(r["margin"]))]
            self.assertEqual(len(sub),int(t["n"]))
            self.assertEqual(len(set(r["week"] for r in sub)),28)
            self.assertAlmostEqual(fmean(float(r["one_"+m])-float(r["two_"+m]) for r in sub),float(t["estimate"]),8)
            self.assertAlmostEqual(adjusted[i],float(t["holm"]),8)

    def test_diagnostics(self):
        rows = table("gs_window_diagnostics")
        self.assertEqual(Counter(r["mode"] for r in rows),{"stored":9,"rational":9,"without_reversal":9})
        self.assertEqual(sum(int(r["reversed_dates"]) for r in rows),10)
        self.assertEqual(sum(int(r["reversed_mean"]) for r in rows),0)


class Selection(unittest.TestCase):
    def test_snapshot_must_match_all_fields_and_multiplicity(self):
        a = dict(market="OU",game="A @ B",line="6",forecast_version=sel.DAY,
                 quote_status="SAVED_INPUT_UNVERIFIED",internal_ev=".02")
        rows = [a,dict(a,internal_ev="0"),dict(a,internal_ev=""),dict(a,internal_ev="-.1")]
        self.assertEqual(sel.selection(rows,[a])["A @ B","6"],[sel.DAY])
        for saved in ([],rows,[a,a],[dict(a,line="6.5")]):
            with self.assertRaises(ValueError):
                sel.selection(rows,saved)

    def test_no_duplicate_forecasts(self):
        rows = table("v11_selection_pairs")
        self.assertEqual(len(rows),35)
        self.assertEqual(len({r["game_id"] for r in rows}),35)
        self.assertEqual(Counter(r["selected_release"] for r in rows),{sel.DAY:13,sel.V15:22})
        self.assertTrue(all(r["snapshot_pair"]=="0" and r["issuance"]=="UNVERIFIED" for r in rows))

    def test_carry_forward(self):
        chain = table("v11_selection_chain")
        self.assertEqual(len(chain),4)
        self.assertEqual([r["parent"] for r in chain],[""]+[r["sha256"] for r in chain[:-1]])
        coverage = table("v11_selection_coverage")
        self.assertEqual([sum(int(r[k]) for r in coverage) for k in ("all_rows","stored_rows","gs_rows_verified")],
                         [630,110,24])
