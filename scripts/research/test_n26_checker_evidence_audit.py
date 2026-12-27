import unittest
from n26_checker_evidence_audit import support_summary, reported_scalar_checks, coverage, checked
from tempfile import TemporaryDirectory
from pathlib import Path

class EvidenceTests(unittest.TestCase):
    def test_hash_corruption_rejected(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'x';p.write_bytes(b'changed')
            with self.assertRaises(ValueError):checked(p,'0'*64)
    def test_support_identity_and_duplicate_rejected(self):
        row=[2022,8,'a',1,50,7,47];m=dict(release='NCAAFB_JOINT_ANALOG_P6_20261219_V1',production='NO',support=[row])
        self.assertEqual(support_summary(m)['n'],1)
        m['support']=[row,row]
        with self.assertRaises(ValueError):support_summary(m)
    def test_reported_tolerance_is_explicitly_enforced(self):
        r={str(y):dict(gradient_norm=1e-6,parameter_error_bound=1e-6/25,max_metric_error=1e-15) for y in (2024,2025,2026)}
        self.assertEqual(len(reported_scalar_checks(r)),3)
        r['2024']['max_metric_error']=1e-10
        with self.assertRaises(ValueError):reported_scalar_checks(r)
    def test_reported_bound_inconsistency_rejected(self):
        r={str(y):dict(gradient_norm=1e-6,parameter_error_bound=1e-8,max_metric_error=1e-15) for y in (2024,2025,2026)}
        with self.assertRaises(ValueError):reported_scalar_checks(r)
    def test_missing_and_duplicate_markets_rejected(self):
        rows=[dict(year=str(y),event=str(y),market=m) for y in (2024,2025,2026) for m in ('Moneyline','Spread','Total')]
        self.assertEqual(coverage(rows)['2024']['targets'],1)
        with self.assertRaises(ValueError):coverage(rows[:-1])
        with self.assertRaises(ValueError):coverage(rows+[rows[0]])
if __name__=='__main__':unittest.main()
