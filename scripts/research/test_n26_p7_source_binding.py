import unittest
from n26_p7_source_binding import folds, literal_grids, sha, source_fingerprints


class BindingTests(unittest.TestCase):
    def test_daily_lock_and_historical_pins_stay_separate(self):
        lf = 'x = 1\n'; crlf = sha(b'x = 1\r\n')
        r = source_fingerprints(lf, crlf, crlf, sha(b'different'))
        self.assertTrue(r['daily_match']); self.assertTrue(r['p7_lock_match'])
        self.assertFalse(r['historical_p6_match'])

    def test_existing_crlf_rejected(self):
        with self.assertRaises(ValueError):
            source_fingerprints('x\r\n')

    def test_chronology_count_and_release_corruption_rejected(self):
        import copy
        counts = {2023: 415, 2024: 443, 2025: 448}
        params = {str(y): dict(target_year=y, train_years=list(range(2023, y)), games=sum(n for yr,n in counts.items() if yr<y), version='NCAAFB_P7_JOINT_TILT_20261219_V1', production='NO', training_sha256='unverified-tuple-pin') for y in (2024,2025,2026)}
        self.assertEqual([r['games'] for r in folds(params, counts)], [415,858,1306])
        for key, value in [('train_years',[2023,2024]),('games',416),('production','YES'),('version','other')]:
            bad=copy.deepcopy(params);bad['2024'][key]=value
            with self.assertRaises(ValueError): folds(bad, counts)

    def test_grid_extraction_never_executes_code(self):
        self.assertEqual(literal_grids("raise RuntimeError('never execute')\nGRIDS = {'Moneyline':[0]}"), {'Moneyline':[0]})
        with self.assertRaises((ValueError, TypeError)):
            literal_grids('GRIDS = dangerous_call()')


if __name__ == '__main__': unittest.main()
