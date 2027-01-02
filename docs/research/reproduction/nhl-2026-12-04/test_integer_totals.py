"""Replay pinned inputs, independently check historical conditional and unconditional probability tests."""
from collections import Counter,defaultdict
import math
import sys
import unittest
from scipy.stats import t

from count_forward import records,table
import integer_totals as trial
import november_day0 as frozen
import november_day0_sources as source


def rows(name):
    return records((frozen.HERE/(name+".csv")).read_bytes())


class TestNovemberRelease(unittest.TestCase):
    def test_frozen_exports(self):
        summary,m,recovered = frozen.build("native" if sys.version_info>=(3,12) else "accurate")
        self.assertEqual(table(summary),(frozen.HERE/"november_day0_exports.csv").read_text())
        self.assertEqual(table(source.contrasts(m)),(frozen.HERE/"november_day0_differences.csv").read_text())
        self.assertEqual(sum(r["rows"] for r in summary),552)
        self.assertEqual(sum(r["sequential_changed"] for r in summary),90)
        score,board = recovered[frozen.LAST]
        self.assertEqual(frozen.digest(score),"8f089e621158460a37e78e80a9e23c0b3942de0530cc89eacb1d9b9e767fce84")
        self.assertEqual(frozen.digest(board),"a34acf3df2faf659500940ac46819143b5526effd5f67ade64113e5e1af6f10f")
        self.assertIsNone(recovered[frozen.RETRY][1])
        with self.assertRaises(ValueError):
            frozen.verify(score[:-1],frozen.digest(score))

    def test_preserve_clocks(self):
        sides = rows("november_day0_nov6")
        self.assertEqual(len(sides),78)
        for field,n in (("market_id",39),("quote_id",78),("outcome_id",78),("price_id",78),("nhl_id",13)):
            self.assertEqual(len({r[field] for r in sides}),n)
        self.assertTrue(all(r["feed_url"]=="UNVERIFIED" and r["clock"]=="FILE_MTIME" and
                            r["enrollment"]=="BLOCKED" for r in sides))

    def test_original_push_denominators(self):
        training = rows("november_day0_pushes")
        self.assertEqual(sum(int(r["games"]) for r in training),1635)
        for r in training:
            same = [a for a in training if a["band"]==r["band"]]
            n = sum(int(a["games"]) for a in same)
            pushes = sum(int(a["exact_pushes"]) for a in same)
            self.assertEqual((int(r["band_games"]),int(r["band_pushes"])),(n,pushes))
            self.assertEqual(float(r["frozen_rate"]),pushes/n if float(r["line"]).is_integer() else 0.)
        seven, = [r for r in training if r["line"]=="7.0"]
        self.assertEqual((seven["exact_pushes"],seven["games"],seven["band_games"]),("10","27","477"))


class TestIntegerTotals(unittest.TestCase):
    def test_earlier_seasons_and_prices(self):
        _,controls,*_ = frozen.inputs()
        training = records(controls.read_bytes())
        pred = rows("integer_totals_predictions")
        self.assertEqual(len({r["game_id"] for r in pred}),175)
        self.assertEqual(Counter(r["year"] for r in pred),{"2023":12,"2024":73,"2025":90})
        for year in ("2023","2024","2025"):
            sample = [r for r in pred if r["year"]==year]
            groups = defaultdict(list)
            for r in training:
                if r["year"]<year and r["market"]=="OU":
                    self.assertLess(r["date"],sample[0]["date"])
                    groups[r["side"],r["segment"]].append(r)
            for r in sample:
                self.assertEqual(r["issuance"],"UNVERIFIED")
                line = float(r["line"])
                label = "high_ge6.5" if line>=6.5 else "six" if line==6 else "low_le5.5"
                raw = []
                for side,q in (("over",float(r["market"])),("under",1-float(r["market"]))):
                    bucket = groups[side,side+"_"+label]
                    valid = [a for a in bucket if a["push"]=="0"]
                    self.assertTrue(valid)
                    delta = math.fsum(float(a["outcome"])-float(a["p_market"]) for a in valid)/(len(valid)+200)
                    raw.append(q+delta)
                    self.assertAlmostEqual(float(r["DAY0_push"]),1-len(valid)/len(bucket) if line.is_integer() else 0.)
                self.assertAlmostEqual(float(r["DAY0"]),raw[0]/sum(raw))

    def test_malformed_or_untrained(self):
        with self.assertRaises(AssertionError):
            trial.estimate(source.router(),{},7.,[-110,-110])
        with self.assertRaises(AssertionError):
            trial.losses([dict(goals=5,line=6.5,x=.5,x_under=.45,x_over=.45,x_push=.1)],"x")

    def test_seven_tests_and_block_errors(self):
        pred = [r for r in rows("integer_totals_predictions") if int(r["year"])>=2024]
        tests = rows("integer_totals_tests")
        self.assertEqual(len({r["test"] for r in tests}),7)
        previous = 0.
        for i,stat in enumerate(sorted(tests,key=lambda s:float(s["p_raw"]))):
            score,other = stat["test"].split("_DAY0-")
            blocks = defaultdict(list)
            for r in pred:
                line,y = float(r["line"]),int(r["goals"])
                if score=="binary" and line==y or score=="push" and not line.is_integer():
                    continue
                def probability(k):
                    if score=="binary":
                        return float(r[k]) if y>line else 1-float(r[k])
                    if score=="push":
                        return float(r[k+"_push"]) if y==line else 1-float(r[k+"_push"])
                    return float(r[k+("_over" if y>line else "_under" if y<line else "_push")])
                blocks[r["week"]].append(math.log(probability(other)/probability("DAY0")))
            g,n = len(blocks),sum(map(len,blocks.values()))
            mu = sum(map(sum,blocks.values()))/n
            se = math.sqrt(g/(g-1)*sum((sum(v)-mu*len(v))**2 for v in blocks.values()))/n
            self.assertEqual((g,n),(int(stat["weeks"]),int(stat["n"])))
            self.assertAlmostEqual(mu,float(stat["mean"]))
            self.assertAlmostEqual(mu+t.ppf(.975,g-1)*se,float(stat["high"]))
            p = 2*t.sf(abs(mu/se),g-1)
            self.assertAlmostEqual(p,float(stat["p_raw"]))
            previous = max(previous,min(1.,(7-i)*p))
            self.assertAlmostEqual(previous,float(stat["holm"]))


if __name__=="__main__":
    unittest.main()
