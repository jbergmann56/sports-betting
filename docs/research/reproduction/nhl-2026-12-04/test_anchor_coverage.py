"""Independent selection arithmetic, sparse cohorts and sealed start checks."""
from collections import Counter
from math import log
from statistics import mean
import unittest

import anchor_coverage as a
import dec29_close_clock as clock


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = a.run()
        cls.games = a.records(a.local(a.HERE/"anchor_season_games.csv",a.GAMES))
        cls.keys = {(r["game_id"],r["market"]) for r in a.records(
            (a.HERE/"anchor_market_pairs.csv").read_bytes())}

    def test_eligibility(self):
        rows = [dict(game_id=str(i),date=str(i//2),week="1",market="ML",observed="0",anchor="0.6")
                for i in range(3)]
        self.assertEqual(a.partition(rows,rows[:1]),dict(matched=rows[:1],same_date=rows[1:2],
                                                         other_dates=rows[2:]))
        for k in ("date","week","market","observed","anchor"):
            with self.assertRaises(AssertionError):
                a.partition(rows,[{**rows[0],k:"changed"}])
        for one,two in ((rows+rows,rows[:1]),(rows,rows+rows)):
            with self.assertRaises(AssertionError):
                a.partition(one,two)

    def test_empty(self):
        self.assertIsNone(a.metrics([],"p")["bias"])
        self.assertEqual(a.shared_dates(dict(matched=[],same_date=[]),"p"),[])
        self.assertEqual(a.spread([]),(None,None,None))
        self.assertEqual(a.spread([2]),(2,None,None))

    def test_invalid(self):
        for y,p in (("0",0),("1",1),("2",.2),("0",float("nan"))):
            with self.assertRaises(AssertionError):
                a.metrics([dict(date="d",week="w",observed=y,p=p)],"p")

    def test_shared_equal_weight(self):
        def row(d,p):
            return dict(observed="1",date=d,week="w",p=p)
        sample = dict(matched=[row("d",.8)]*4+[row("e",.3),row("f",.2)],
                      same_date=[row("d",.2),row("e",.7)])
        dates = a.shared_dates(sample,"p")
        self.assertEqual(len(dates),2)
        avg,lo,hi = a.spread([x["bias"] for x in dates])
        for x,y in zip((avg,lo,hi),(.1,-.4,.6)):
            self.assertAlmostEqual(x,y)

    def test_groups(self):
        names = {v:k for k,v in a.NAMES.items()}
        for c in self.report["comparisons"]:
            data = [r for r in self.games if r["year"]==c["year"] and r["market"]==c["market"]]
            groups = {v:[r for r in data if ((r["game_id"],r["market"]) in self.keys)==v] for v in (0,1)}
            def nll(r):
                p = float(r[names[c["model"]]])
                return -log(p if r["observed"]=="1" else 1-p)
            self.assertEqual(len(groups[1]),c["matched"])
            self.assertAlmostEqual(mean(map(nll,groups[1]))-mean(map(nll,groups[0])),c["diff_log_loss"])
            shared = set.intersection(*[{r["date"] for r in g} for g in groups.values()])
            self.assertEqual(len(shared),c["shared_dates"])
            delta = [mean(nll(r) for r in groups[1] if r["date"]==d)-
                     mean(nll(r) for r in groups[0] if r["date"]==d) for d in shared]
            loo = [mean(delta[:i]+delta[i+1:]) for i in range(len(delta))]
            for value,k in zip((mean(delta),min(loo),max(loo)),("shared","omit_min","omit_max")):
                self.assertAlmostEqual(value,c[k+"_log_loss"],places=13)

    def test_counts(self):
        self.assertEqual(Counter((r["year"],r["market"]) for r in self.report["dates"]),
                         {(str(y),k):3*n for y,x in ((2024,(5,7,11)),(2025,(4,11,12)))
                          for k,n in zip(a.MARKETS,x)})
        self.assertEqual(sum(r["games"] for r in self.report["cohorts"] if r["group"]=="full"),2798*9)


class Pacific(unittest.TestCase):
    def test_times(self):
        for key,clock_time,sched,actual in (("2026020635","6:48","02:40","02:48"),
                                            ("2026020636","7:08","03:00","03:08")):
            raw = ("Game "+key[-4:]+"< Start "+clock_time+" PST<").encode()
            self.assertEqual(clock.pacific(key,raw,"-08:00","2026-12-30T"+sched+":00Z"),
                             "2026-12-30T"+actual+":00+00:00")

    def test_reject(self):
        raw = b"Game 0635< Start 6:48 PST<"
        for key,offset in (("2026020636","-08:00"),("2026020635","-07:00")):
            with self.assertRaises(AssertionError):
                clock.pacific(key,raw,offset,"2026-12-30T02:40:00Z")
        for text in (raw+raw,raw.replace(b"PST",b"MST")):
            with self.assertRaises(ValueError):
                clock.pacific("2026020635",text,"-08:00","2026-12-30T02:40:00Z")
