"""Independent checks of quote selection, exact price arithmetic and linked omissions."""
from collections import Counter
from datetime import datetime,timedelta
from fractions import Fraction
from math import log
from statistics import mean
import unittest

import capture_sensitivity_lock as lock
import capture_sensitivity as score
import capture_sensitivity_cleanup as cleanup
from count_forward import HERE,records


def read(name):
    return records((HERE/(name+".csv")).read_bytes())


def key(q):
    return q["game_id"],q["market"]


def probability(r,prefix):
    def decimal(k):
        s = r[prefix+k]
        n = int(s) if s!="EVEN" else 100
        return 1+(Fraction(n,100) if n>0 else Fraction(-100,n))
    return decimal("other_american")/(decimal("american")+decimal("other_american"))


class TestCaptureSensitivity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read("edition_market_pairs")
        cls.times = {key(t):t for t in read("anchor_quote_clock")}
        cls.choices = {key(t):t for t in read("capture_sensitivity_lock")}
        cls.selected = {key(t):t for t in cls.rows if t["edition"]=="selected"}
        cls.pairs = read("capture_sensitivity_pairs")

    def test_reproducible_selection(self):
        files = lock.freeze(self.rows[::-1],list(self.times.values()),read("edition_blocks_receipts"))
        for suffix,body in {**files,**score.reports()}.items():
            self.assertEqual(body,(HERE/f"capture_sensitivity_{suffix}.csv").read_text(encoding="utf8"))
        statuses = Counter(r["status"] for r in read("capture_sensitivity_decisions"))
        self.assertEqual(statuses,dict(REPLACED_EVENT=12,LINE_CHANGE=8,TEAM_TIME=2,LEAGUE_TIME=4,
                                       EARLIEST=45,LATER_ELIGIBLE=17,OUTSIDE_SAMPLE=50))
        self.assertEqual(len({k[0] for k in self.choices}),25)
        self.assertTrue(all(r["replay"]=="BLOCKED" and r["issuance"]=="UNVERIFIED" for r in self.pairs))

    def test_earliest_independent(self):
        fields = ("event_id","market_id","outcome_id","other_outcome_id","side","other","handicap","other_handicap")
        for k,t in self.times.items():
            s = self.selected[k]
            acceptable = [r for r in self.rows if key(r)==k and r["capture_utc"]<s["capture_utc"]
                and r["structural_candidate"]=="1" and all(s[f]==r[f] for f in fields)
                and lock.utc(r["capture_utc"])>datetime.fromisoformat(t["latest_input_start_utc"])+timedelta(days=1)]
            self.assertEqual(bool(acceptable),k in self.choices)
            if acceptable:
                earliest = min(acceptable,key=lambda r:r["capture_utc"])
                for f in lock.FIELDS:
                    self.assertEqual(earliest[f],self.choices[k]["early_"+f])
                self.assertNotEqual(earliest["response_sha256"],s["response_sha256"])
                self.assertNotEqual(earliest["season"],"2022-23")

    def test_boundaries(self):
        k = next(iter(self.choices))
        s,t = self.selected[k],self.times[k]
        q, = [r for r in self.rows if key(r)==k and r["capture_utc"]==self.choices[k]["early_capture_utc"]]
        for seconds,state in [(86400,"CALIBRATION_TIME"),(86401,"ELIGIBLE")]:
            stamp = lock.utc(q["capture_utc"])-timedelta(seconds=seconds)
            self.assertEqual(lock.classify(q,s,dict(t,latest_input_start_utc=stamp.isoformat()))[0],state)
        for field in ("market_id","other_outcome_id","outcome_id"):
            changed = dict(q,id_comparison="CONTRACT_ID_CHANGED",**{field:"other"})
            self.assertEqual(lock.classify(changed,s,t)[0],"DIFFERENT_IDS")
        with self.assertRaises(AssertionError):
            lock.classify(dict(q,capture_utc=s["capture_utc"]),s,t)
        with self.assertRaises(AssertionError):
            lock.classify(dict(q,cutoff_utc=lock.utc(q["capture_utc"]).isoformat()),s,t)

    def test_paired_probabilities(self):
        original = {key(r):r for r in read("anchor_market_pairs")}
        for r in self.pairs:
            q = self.choices[key(r)]
            a,b = (probability(q,prefix) for prefix in ("early_","selected_"))
            y = int(original[key(r)]["observed"])
            self.assertAlmostEqual(float(r["move"]),float(b-a),14)
            self.assertAlmostEqual(float(r["market_change"]),log(float(a/b if y else (1-a)/(1-b))),14)
            for m in score.MODELS:
                self.assertEqual(r[m],original[key(r)][m])
                p = Fraction(r[m])
                self.assertEqual(int(r[m+"_cross"]),min(a,b)<p<max(a,b))
                self.assertEqual(int(r[m+"_equal"]),p in (a,b))
                self.assertAlmostEqual(float(r[m+"_change"]),-float(r["market_change"]),14)
        q = next(iter(self.choices.values()))
        exact = dict(original[key(q)],anchor=str(probability(q,"early_")))
        out = score.paired(q,exact)
        self.assertEqual((out["anchor_cross"],out["anchor_equal"]),(0,1))

    def test_linked_groups(self):
        for r in read("capture_sensitivity_summary"):
            rows = [q for q in self.pairs if q["season"]==r["season"] and q["market"]==r["market"]]
            groups = {q["block"] for q in rows}
            self.assertEqual(len(groups),int(r["groups"]))
            self.assertEqual(len(rows),int(r["games"]))
            for f in ("market_change","move","absolute","anchor_vs_selected","prior_vs_early","update_change"):
                self.assertAlmostEqual(float(r[f]),mean(float(q[f]) for q in rows),14)
                if len(groups)<3:
                    self.assertEqual((r[f+"_min"],r[f+"_max"]),("",""))
                else:
                    omissions = [mean(float(q[f]) for q in rows if q["block"]!=b) for b in groups]
                    self.assertAlmostEqual(float(r[f+"_min"]),min(omissions),14)
                    self.assertAlmostEqual(float(r[f+"_max"]),max(omissions),14)
        self.assertIsNone(score.summarize([],"2023-24","ML")["market_change"])

    def test_original_cutoffs_and_outcomes(self):
        for m in score.MARKETS:
            r = next(q for q in read("anchor_market_pairs") if q["market"]==m)
            h = {v:r[k] for k,v in cleanup.COLUMNS.items()}
            # A 5-2 home final satisfies each fixed outcome.
            h.update(game_id=r["game_id"],season_end=r["year"],away_history_through="",home_history_through="",
                     away_goals="2",home_goals="5",ml_source="SBR",ml_snapshot="opening",pl_source="",
                     pl_snapshot="",total_source="Workbook",total_snapshot="unknown")
            r = dict(r,observed="1")
            self.assertEqual(cleanup.verify(r,h)[0],{"ML":"SBR","PL":"UNAVAILABLE","OU":"Workbook"}[m])
            for bad in (dict(h,home_goals="1"),dict(h,validation_role="other"),
                        dict(h,home_history_through=r["date"]),dict(h,season_end=r["fit_through"])):
                with self.assertRaises(AssertionError):
                    cleanup.verify(r,bad)
        summary = read("capture_sensitivity_cleanup")
        self.assertEqual(sum(int(r["contracts"]) for r in summary),326)
        self.assertEqual(sum(int(r["contracts"]) for r in summary if r["sensitivity"]=="matched"),45)
        self.assertTrue(all(r["cleanup_price_used"]=="0" for r in summary))
