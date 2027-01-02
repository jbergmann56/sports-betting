from collections import Counter
from copy import deepcopy
from math import isclose
import unittest

import v11_features as v


def table(name):
    return v.records((v.HERE/(name+".csv")).read_bytes())


class Replay(unittest.TestCase):
    def test_result_cutoff(self):
        r=dict(date="2026-12-01",home="A",away="B",home_goals=2,away_goals=1,evidence="test")
        for cutoff in ("2026-12-01","2026-11-30"):
            with self.assertRaises(ValueError):
                v.chronology([r],cutoff)
        h=v.chronology([r],"2026-12-02")
        self.assertEqual(h["B"],[("2026-12-01",1,2,"test")])
        with self.assertRaises(ValueError):
            v.chronology([r,dict(r,away="C")],"2026-12-02")

    def test_last_ten(self):
        hist={team:[(f"2026-12-{n:02}",2,3,"source") for n in range(1,10)] for team in ("A","B")}
        g=dict(away="A",home="B",game_id="Z")
        p=dict(away="A",home="B",event_id="Z",date="2026-12-12",season_week=11,game_type="R",
               feature_cutoff_exclusive="2026-12-12")
        with self.assertRaises(ValueError):
            v.feature(g,p["date"],{},hist,p)

    def test_counterfactuals(self):
        a=[0.]*12
        b=[1.]*12
        left,right,h,l,p,hl=v.controls(a,b)
        self.assertEqual((left,right),(a,b))
        self.assertEqual(h,[1.]*10+[0.,0.])
        self.assertEqual(l,[0.]*10+[1.,0.])
        self.assertEqual(p,[0.]*11+[1.])
        self.assertEqual(hl,[1.]*11+[0.])

    def test_probability_check(self):
        rows=[]
        for side in ("Over","Under"):
            win,push=v.b.poisson(6.25,side,6)
            rows.append(dict(selection=side,model_version=v.sel.V15,line="6",expected_goals="6.25",
                             model_p_win=str(win),model_p_push=str(push),model_p_loss=str(1-win-push)))
        self.assertEqual(v.validate_prob(rows,6.25,6),0.)
        bad=deepcopy(rows)
        bad[0]["model_p_push"]="0"
        with self.assertRaises(ValueError):
            v.validate_prob(bad,6.25,6)
        with self.assertRaises(ValueError):
            v.validate_prob(rows+rows,6.25,6)

    def test_schedule(self):
        games=v.official()
        self.assertEqual(len(games),558)
        self.assertEqual(Counter(r[3] for r in games.values()),{"REG":434,"OT":80,"SO":44})
        self.assertEqual(min(r[4] for k,r in games.items() if k[0]=="2026-12-15"),"2026-12-16T00:00:00Z")

    def test_archive_coverage(self):
        entries=table("v11_features_chronology")
        self.assertEqual(Counter(r["edition"] for r in entries),{"TRANSFER":5,"SUPERSEDED":2,"DUPLICATE":1})
        missing,=[r for r in entries if int(r["omitted"])]
        self.assertEqual((missing["date"],missing["edition"],missing["omitted"]),("2026-12-16","SUPERSEDED","11"))
        self.assertTrue(all(r["through"]<r["date"] and r["last_import"]<r["started"] for r in entries))
        rows=table("v11_features_games")
        self.assertEqual(len(rows),52)
        self.assertLess(max(float(r["max_error"]) for r in rows),1e-12)
        saved=[r for r in rows if r["edition"]=="TRANSFER"]
        self.assertEqual(len({r["game"] for r in saved}),35)
        self.assertEqual(sum(int(r["user_in_20"]) for r in saved),329)

    def test_deltas(self):
        changes=table("v11_features_changes")
        self.assertEqual(len(changes),12)
        for r in changes:
            total=sum(float(r[k]) for k in ("history_first","then_line","then_price"))
            self.assertTrue(isclose(total,float(r["mean_change"]),abs_tol=1e-9))
        self.assertEqual(sum(r["features"]=="market_no_vig_over_p" for r in changes),9)
        line,=[r for r in changes if r["old_line"]!=r["new_line"]]
        self.assertEqual(line["game"],"NHL:2026-12-16:NYR@PHI")

    def test_workbook_bounds(self):
        rows=table("june_revisions")
        self.assertEqual(len(rows),13)
        verified=[r for r in rows if r["status"]=="MATCHED_MAPPED_FIELDS"]
        self.assertEqual(len(verified),3)
        self.assertTrue(all(r["missing_fields"]=="435" and r["fills"]=="0" for r in verified))
        self.assertTrue(all(not r["fills"] for r in rows if r not in verified))
