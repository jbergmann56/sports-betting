import unittest
from gambling.betsheets.ncaafb.cash_segment_audit import audit

class CashSegmentAuditTests(unittest.TestCase):
    def row(self, **changes):
        return dict(production='NO', model_version='model', market='Spread',
                    segment='', tier='B provisional') | changes

    def test_tier_does_not_replace_segment(self):
        self.assertEqual(audit([self.row()])['states'], {'MISSING_STRUCTURAL_SEGMENT': 1})

    def test_complete_key_is_not_verified_attribution(self):
        result = audit([self.row(segment='Moderate')])
        self.assertEqual(result['states'], {'KEY_PRESENT_NOT_VERIFIED': 1})
        self.assertFalse(result['attribution_authorized'])

    def test_missing_identity(self):
        self.assertEqual(audit([self.row(model_version='')])['states'], {'MISSING_MODEL_OR_MARKET': 1})

    def test_production_rejected(self):
        with self.assertRaises(ValueError):
            audit([self.row(production='YES')])

    def test_reconciliation_and_immutability(self):
        rows = [self.row(), self.row(segment='Strong', model_version='other')]
        before = [dict(r) for r in rows]
        result = audit(rows)
        self.assertEqual(sum(result['states'].values()), 2)
        self.assertEqual(result['by_model']['other'], {'KEY_PRESENT_NOT_VERIFIED': 1})
        self.assertEqual(rows, before)
