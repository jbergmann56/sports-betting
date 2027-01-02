import unittest
from margin_coverage import build, compute, parity


def fixture():
    m = dict(season_label="2023-24",validation_role="development",game_id="g",
             date="2024-02-29",home_goals=4,away_goals=3)
    group = {}
    for k,p in (("ML",".60"),("PL",".40"),("OU",".45")):
        group[k] = dict(market=k,game_id="g",date=m["date"],week="2024-02-26",year="2024",
                        observed=str(int(k!="PL")),anchor=p,prior=p,update=p)
    quotes = {("g",k):dict(r,season=m["season_label"],role="development",fit_through="2023")
              for k,r in group.items()}
    return m, group, quotes


class MarginCoverage(unittest.TestCase):
    def test_pair_requires_both(self):
        m,g,q = fixture()
        self.assertTrue(build(m,g,q)["paired"])
        del q["g","ML"]
        self.assertFalse(build(m,g,q)["paired"])
        self.assertEqual(build(m,g,{})["cell"],1)

    def test_original_roles(self):
        m,g,q = fixture()
        for key,val in (("validation_role","holdout_2025"),("home_goals",5),("date","2024-02-28")):
            with self.assertRaises(AssertionError):
                build(dict(m,**{key:val}),g,q)

    def test_pair_reconciliation(self):
        m,g,q = fixture()
        for field in ("market","observed","anchor","prior","update","fit_through","role"):
            bad = dict(q)
            bad["g","PL"] = dict(q["g","PL"],**{field:"wrong"})
            with self.assertRaises(AssertionError):
                build(m,g,bad)

    def test_missing_market_and_wrong_week(self):
        m,g,q = fixture()
        for bad in ({k:v for k,v in g.items() if k!="ML"},dict(g,PL=dict(g["PL"],week="2024-02-19"))):
            with self.assertRaises(AssertionError):
                build(m,bad,q)

    def test_invalid_isolated(self):
        m,g,q = fixture()
        g["PL"]["anchor"] = ".70"
        g["PL"]["prior"] = ""
        g["ML"]["update"] = "NaN"
        rows, cuts = compute([build(m,g,{})])
        self.assertEqual([rows[i][k] for i,k in enumerate(("inverted","missing","invalid"))],[1,1,1])
        self.assertTrue(all(r["one_gap_pp"] is None for r in rows+cuts))

    def test_exact_partition(self):
        a = build(*fixture())
        b = dict(a,game="h",paired=False)
        c = dict(b,game="i",week="2024-03-04",cell=0)
        rows, cuts = compute([a,b,c])
        self.assertEqual([r["games"] for r in rows[:9:3]],[3,1,2])
        self.assertEqual([r["games"] for r in cuts[:2]],[1,2])
        self.assertEqual(rows[3]["empty_cuts"],1)
        self.assertAlmostEqual(rows[0]["one_gap_pp"],100*(.2-2/3))
        with self.assertRaises(AssertionError):
            compute([a,a])

    def test_prior_output_parity(self):
        rows = [dict(season="2024-25",source="anchor",omitted="",sample="paired",valid=54)]
        ref = [dict(rows[0],valid="54")]
        parity(rows,ref)
        with self.assertRaises(AssertionError):
            parity(rows,[dict(ref[0],valid="53")])
