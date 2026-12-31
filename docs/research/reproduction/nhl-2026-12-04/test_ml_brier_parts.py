import unittest
from ml_brier_parts import terms, compare, compute, reconcile
from test_ml_pair_coverage import fixture


class BrierParts(unittest.TestCase):
    def test_constant(self):
        r = terms([.75,.75],[0,1])
        self.assertEqual(r["bias"],.25)
        self.assertEqual(r["centered"],.25)
        self.assertEqual(r["brier"],.3125)
        self.assertEqual((r["variance"],r["covariance"]),(0,0))

    def test_alignment_and_sign(self):
        games = [dict(g,anchor=float(g["won"])) for g in fixture()[:2]]
        r = compare(games,"anchor")
        self.assertEqual((r["gap"],r["mean_term"]),(-.25,0))
        self.assertEqual((r["variance_term"],r["covariance_term"]),(.25,-.5))
        reverse = compare([dict(g,anchor=1-g["won"]) for g in games],"anchor")
        self.assertEqual((reverse["gap"],reverse["covariance_term"]),(.75,.5))

    def test_boundary(self):
        row = terms([0,1],[1,0])
        self.assertEqual((row["brier"],row["centered"]),(1,1))
        self.assertEqual(terms([1],[1])["brier"],0)

    def test_bad_inputs(self):
        for p,y in (([],[]),([.1],[]),([.1],[2]),([1.1],[1]),([float("nan")],[0])):
            with self.assertRaises(AssertionError):
                terms(p,y)

    def test_linked_cuts(self):
        g = [dict(x,paired=(x["game"][1]%2==0)) for x in fixture()]
        rows,cuts = compute(g)
        self.assertEqual((len(rows),len(cuts)),(18,54))
        self.assertEqual([r["n"] for r in rows[:3]],[5,3,2])
        self.assertEqual([r["unchanged"] for r in rows[:3]],[0,0,1])
        self.assertEqual([r["n"] for r in cuts[:3]],[3,3,4])
        for r in rows+cuts:
            self.assertAlmostEqual(r["gap"],r["mean_term"]+r["variance_term"]+r["covariance_term"])

    def test_mismatched_reference(self):
        g = [dict(x,paired=(x["game"][1]%2==0)) for x in fixture()]
        rows,cuts = compute(g)
        reconcile(cuts,cuts)
        with self.assertRaises(AssertionError):
            reconcile(rows,[dict(rows[0],home_wins=99)]+rows[1:])
        with self.assertRaises(AssertionError):
            compute(g+[g[0]])

    def test_empty_after_omission_rejected(self):
        with self.assertRaises(AssertionError):
            compute(fixture())
