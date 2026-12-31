"""Source-bound checks require the three immutable Library downloads; no fitting."""
import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from scripts.research.ncaafb_2023_source_audit import (
    RAW, LAYER, SCHEDULE, PINS, read_pinned, index, game_id, analyze, add_schedule)


class SourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = read_pinned(Path('s2023_originals/Gambling')/RAW, PINS[RAW])['rows']
        cls.layer = read_pinned(Path('s2023_originals/Gambling')/LAYER, PINS[LAYER])['rows']
        cls.schedule = read_pinned(Path('s2023_schedule/Gambling')/SCHEDULE, PINS[SCHEDULE])

    def test_hash_and_identity_corruption_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'altered.csv'
            path.write_bytes(b'changed source')
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                read_pinned(path, PINS[RAW])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            index([{'id': '401551470'}, {'id': '401551470.0'}], 'id')
        for invalid in ['401551470.5', 'NaN', '-1']:
            with self.assertRaises(ValueError):
                game_id(invalid)

    def test_actual_market_identity_and_conservation(self):
        result = analyze(self.raw, self.layer)
        self.assertEqual((result['raw_rows'], result['layer_rows'], result['matched_ids']), (911, 910, 910))
        self.assertEqual(result['raw_only_ids'], ['401551470'])
        self.assertEqual(result['layer_only_ids'], [])
        self.assertEqual((result['spread_checks'], result['ou_checks']), (881, 881))
        self.assertEqual((result['spread_conflicts'], result['ou_conflicts']), (0, 0))
        self.assertEqual(sum(result['divisions'].values()), 910)

    def test_corrupted_market_values_detected_without_filling_blanks(self):
        layer = deepcopy(self.layer)
        row = next(r for r in layer if r['Away Line'] and r['Over Under'])
        row['Away Line'] = str(float(row['Away Line'])+0.5)
        row['Over Under'] = str(float(row['Over Under'])+0.5)
        result = analyze(self.raw, layer)
        self.assertEqual((result['spread_conflicts'], result['ou_conflicts']), (1, 1))
        row['Away Line'] = row['Over Under'] = ''
        result = analyze(self.raw, layer)
        self.assertEqual((result['spread_checks'], result['ou_checks']), (880, 880))
        self.assertEqual((result['spread_conflicts'], result['ou_conflicts']), (0, 0))

    def test_schedule_explains_omission_and_all_postseason_relabels(self):
        result = add_schedule(analyze(self.raw, self.layer), self.raw, self.layer, self.schedule)
        self.assertEqual(result['schedule']['raw_ids_in_schedule'], 911)
        omitted = result['omitted_schedule_records'][0]
        self.assertEqual((omitted['home_division'], omitted['away_division']), ('fcs', 'fcs'))
        self.assertEqual((omitted['home_team'], omitted['away_team']), ('Florida A&M', 'Howard'))
        transitions = result['raw_to_layer_week_transitions']
        self.assertEqual(transitions['1→90'], 42)
        self.assertEqual(sum(v for k, v in transitions.items() if k.split('→')[0] != k.split('→')[1]), 42)
        self.assertEqual(result['layer_week90_schedule_types'], {'postseason': 42})

    def test_missing_features_and_private_columns_cannot_create_authority(self):
        layer = deepcopy(self.layer)
        for row in layer:
            row['Unrelated private field'] = 'DO_NOT_EXPORT_TEST_SENTINEL'
        result = analyze(self.raw, layer)
        self.assertNotIn('DO_NOT_EXPORT_TEST_SENTINEL', json.dumps(result))
        self.assertTrue(all(result['layer_field_nonblank'][k] == 0 for k in
                            ['Away Odds', 'Home Odds', 'Away Slope', 'Home Slope', 'Away Est %', 'Away % Diff']))
        self.assertEqual(result['reconstruction_flags'], {'Yes': 910})
        self.assertEqual(result['timing_columns_present'], [])
        self.assertFalse(result['original_training_receipt_verified'])
        self.assertFalse(result['modeldata_import_claim'])
        self.assertFalse(result['authority_changed'])


if __name__ == '__main__':
    unittest.main()
