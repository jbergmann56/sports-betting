import unittest
from datetime import datetime,timezone
import numpy as np
import tie_offset as t
import october_expected as expected


class OperatingTests(unittest.TestCase):
    def test_even_only(self):
        p = t.rule(.42)
        self.assertEqual(p[0],1.)
        self.assertTrue(np.all(p[1::2]==0))
        self.assertAlmostEqual(t.rule(0.)[6],20/64)
        self.assertGreater(p[6],t.rule(0.)[6])

    def test_fit_excludes_forced_outcomes(self):
        a,n,hits = t.fit([1,3,2,3,2,3],[True,False,False,True,False,True])
        self.assertEqual((n,hits),(4,2))
        self.assertAlmostEqual(a,0.)
        with self.assertRaises(ValueError):
            t.fit([2,3],[True,False])
        with self.assertRaises(ValueError):
            t.fit([1,3,5],[True,True,True])

    def test_distribution(self):
        m = np.array([3.,5.75,7.,10.])
        _,base,probs = t.tie.distribution(m)
        _,q,p = t.distribution(m,0.)
        np.testing.assert_allclose(q,base,atol=1e-12)
        np.testing.assert_allclose(p,probs,atol=1e-12)
        r,h,adjusted = t.distribution(m,.42)
        np.testing.assert_allclose(adjusted@np.arange(81),m,atol=1e-11)
        np.testing.assert_allclose(r+h,m,atol=1e-11)
        self.assertTrue(np.all(h>q) and np.all(adjusted[:,0]==0))
        with self.assertRaises(ValueError):
            t.distribution([np.nan],0.)

    def test_release_dates(self):
        rows = t.records(t.local(t.HERE/"tie_offset_quotes.csv",
            "6f8ff4bed18945c6732d804cfc3035a8530b9aead42a72aafc547b310ed43317"))
        self.assertEqual(len({r["game_id"] for r in rows}),163)
        for r in rows:
            cap = datetime.strptime(r["capture"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertLess(datetime.fromisoformat(r["calibration_end_upper"]),cap)
            self.assertEqual(r["issuance"],"UNVERIFIED")

    def test_family(self):
        rows = t.records(t.local(t.HERE/"tie_offset_tests.csv",
            "8128d57f2aab49d30bd832bea28d9055b8f8824650a6a0c2ba9d2dcc7963cce5"))
        self.assertEqual(len(rows),6)
        self.assertEqual([r["pair"] for r in rows if float(r["holm"])<.05],["tie"])
        self.assertTrue(all(float(r["holm"])>=float(r["p_raw"]) for r in rows))

    def test_ten_prior_scores(self):
        a,b = [(99,99)]+[(4,2)]*10,[(3,4)]*10
        self.assertAlmostEqual(expected.expected(a,b),6.5)
        self.assertAlmostEqual(expected.expected(b,a),6.5)
        with self.assertRaises(ValueError):
            expected.expected(a,b[1:])

    def test_archived_features(self):
        rows = t.records(t.local(t.HERE/"october_expected_inputs.csv",
            "ae51b444e370af621ce9f235b0a7734c74cf3362e2280c8c0a747fda6b8b0a62"))
        self.assertEqual(len({r["game_id"] for r in rows}),2958)
        self.assertTrue(all(8<=int(r["week"])<=28 and r["differs"]=="1" for r in rows))

    def test_no_forecast_substitution(self):
        rows = t.records(t.local(t.HERE/"october_expected_timing.csv",
            "2773969d2cca780edce279cabe64716ec47a139901d86ac4fddc37c7ba524ca6"))
        self.assertEqual(sum(r["edition"]=="selected" and r["previous_results_complete"]=="1"
                             for r in rows),158)
        self.assertTrue(all(r["replay"]=="BLOCKED" and r["issuance"]=="UNVERIFIED" for r in rows))
