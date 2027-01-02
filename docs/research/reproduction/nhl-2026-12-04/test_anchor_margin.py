"""Independent margin, inference, receipt and inventory checks."""
from copy import deepcopy
from math import fsum, log, sqrt
import unittest

from scipy.optimize import brentq
from scipy.stats import t

import anchor_margin as m
import registry_dec29_2230 as reg


class Margin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = m.run()
        cls.rows,cls.tests = data["pairs"],data["comparisons"]

    def test_symmetric(self):
        for a,b in ((.5,.5),(.51,.51),(.55,.45),(.1,.58),(.95,.08)):
            p,q = m.references(a,b),m.references(b,a)
            for key in m.METHODS:
                self.assertAlmostEqual(p[key]+q[key],1)
                if a+b==1:
                    self.assertAlmostEqual(p[key],a)

    def test_invalid(self):
        for x in (0,1,-.1,float("nan"),float("inf")):
            with self.assertRaises(AssertionError):
                m.references(x,.55)
        for odds in ("0","-85","10001"):
            with self.assertRaises(AssertionError):
                m.origin.price(odds)

    def test_independent_probabilities(self):
        for r in self.rows:
            def prob(x):
                a = 100 if x=="EVEN" else int(x)
                return 1/(1+(a/100 if a>0 else 100/abs(a)))
            a,b = prob(r["american"]),prob(r["other_american"])
            k = brentq(lambda x:a**x+b**x-1,0,16,xtol=1e-14)
            self.assertAlmostEqual(k,r["exponent"],places=12)
            self.assertAlmostEqual(r["power"],a**k,places=12)
            self.assertAlmostEqual(r["additive"],(1+a-b)/2,places=12)
            self.assertAlmostEqual(r["proportional"],a/(a+b),places=12)

    def test_receipt(self):
        r = {k:v for k,v in self.rows[0].items() if k not in (*m.METHODS,"overround","exponent","residual")}
        ledger = m.am.records(m.am.local(m.am.HERE/"price_origin_ledger.csv",m.LEDGER))
        s, = [x for x in ledger if x["edition"]=="selected" and x["quote"]==r["price_id"]]
        self.assertEqual(m.match(r,s),self.rows[0])
        for field in ("quote","other_quote","capture","event","edition","home","ordered_terms"):
            with self.assertRaises(AssertionError):
                m.match(r,{**s,field:"altered"})

    def test_duplicate(self):
        with self.assertRaises(AssertionError):
            m.am.index(self.rows+self.rows[:1])

    def test_inference(self):
        for test in self.tests:
            if test["year"]==2024:
                self.assertTrue(all(test[k] is None for k in (*m.STATS,"holm27")))
                continue
            field, = [k for k,v in m.am.anchor_season.NAMES.items() if v==test["model"]]
            groups = {}
            for r in self.rows:
                if int(r["year"])!=2025 or r["market"]!=test["market"]:
                    continue
                market,model = r[test["method"]],float(r[field])
                ratio = market/model if int(r["observed"]) else (1-market)/(1-model)
                groups.setdefault(r["block"],[]).append(log(ratio))
            n,g = sum(map(len,groups.values())),len(groups)
            avg = fsum(map(fsum,groups.values()))/n
            omit = [(n*avg-fsum(x))/(n-len(x)) for x in groups.values()]
            se = sqrt(g/(g-1)*fsum(((avg-z)*(n-len(x))/n)**2 for x,z in zip(groups.values(),omit)))
            width = t.isf(.025,g-1)*se
            for k,v in zip(("mean",*m.STATS),(avg,avg-width,avg+width,min(omit),max(omit),
                                              2*t.cdf(-abs(avg/se),g-1))):
                self.assertAlmostEqual(test[k],v,places=12)

    def test_family(self):
        rows = deepcopy([x for x in self.tests if x["year"]==2025])
        self.assertEqual(len(rows),27)
        for i,x in enumerate(rows):
            x.update(p_raw=i/10000 if i<26 else None,holm27=None)
        m.adjust(rows)
        for i,x in enumerate(rows[:-1]):
            self.assertAlmostEqual(x["holm27"],max(j*(27-j)/10000 for j in range(i+1)))
        self.assertIsNone(rows[-1]["holm27"])
        with self.assertRaises(AssertionError):
            m.adjust(rows[:-1])

    def test_counts(self):
        self.assertEqual(len(self.rows),326)
        self.assertEqual(len({r["game_id"] for r in self.rows}),174)
        self.assertEqual([(r["year"],r["market"],r["method"],r["model"]) for r in self.tests
                          if r["reversal"]],[(2024,"PL","power","Anchor_probability")])

    def test_inventory_guard(self):
        rows = [("a",),("b",)]
        self.assertEqual(reg.inventory(rows),reg.inventory(rows[::-1]))
        self.assertNotEqual(reg.inventory(rows),reg.inventory(rows[:1]))
        with self.assertRaises(AssertionError):
            reg.check(self)

    def execute(self,sql,args):
        self.assertIn("registered_utc<=?",sql)
        self.assertEqual(args,(reg.CUTOFF,))
        return self

    def fetchall(self):
        return []
