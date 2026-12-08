"""Public-safe tests for original V14 residual-CDF replay."""
import tempfile
import unittest
from datetime import date
from pathlib import Path

from gambling.models.nhl import gs_v14_replay as g


class OriginalGSTests(unittest.TestCase):
    def fixture(self):
        # Two regular-season 13+ slates and two other-size slates.
        # Deliberately exercise residual equality at a half-goal GS line.
        return [(date(2024,1,i+1),n,w,r) for i,(n,w,r) in enumerate(
                [(13,1,2),(14,.5,-1),(5,.75,0),(5,.25,4)])]

    def test_exact_raw_count_weighted_shrinkage(self):
        rows=self.fixture()
        a=g.evaluate(rows,14,85.5,87.5)
        alpha=2/52
        self.assertEqual(a["alpha"],alpha)
        self.assertAlmostEqual(a["p_over"],(1-alpha)*.25/2.5)
        self.assertAlmostEqual(a["p_under"],alpha*.5/1.5+(1-alpha)*1.25/2.5)
        self.assertAlmostEqual(a["p_push"],alpha/1.5+(1-alpha)/2.5)
        self.assertAlmostEqual(sum(a[k] for k in ("p_over","p_under","p_push")),1)
        self.assertTrue(a["half_line_push_inconsistent"])
        self.assertFalse(a["settlement_distribution_certified"])
        self.assertEqual(a["authorized_stake_usd"],0)
        self.assertIsNone(a["adjusted_kelly"])

    def test_exclude_postseason_and_reject_duplicate_regular(self):
        row=dict(date="2024-01-01",phase="regular",games="5",slate_bucket="4-6",
                 actual_goals="32",sum_individual_totals="30",daily_residual="2",mean_market_weight=".8")
        self.assertEqual(len(g.history([row,dict(row,phase="postseason")])),1)
        with self.assertRaises(ValueError):g.history([row,row])
        with self.assertRaises(ValueError):g.history([dict(row,daily_residual="3")])

    def test_wrong_source_never_read(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"wrong.zip";p.write_bytes(b"not original authority")
            with self.assertRaisesRegex(ValueError,"digest mismatch"):g.load_verified(p)

    def test_buckets(self):
        self.assertEqual([g.bucket(x) for x in (1,3,4,6,7,9,10,12,13,32)],
                         ["1-3","1-3","4-6","4-6","7-9","7-9","10-12","10-12","13+","13+"])

if __name__=="__main__":unittest.main()
