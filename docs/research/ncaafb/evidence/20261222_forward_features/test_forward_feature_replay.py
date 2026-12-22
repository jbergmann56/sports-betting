import copy,json,unittest,math
from pathlib import Path
from unittest.mock import patch
import forward_feature_replay as a
class ForwardReplay(unittest.TestCase):
    def test_original_replay(self):
        r=a.audit();self.assertEqual((r['forward_games'],r['team_week_matches'],r['prediction_cells_checked']),(31,62,186));self.assertLess(max(r['reconstructed_win_max_abs_error'].values()),1e-10)
    def test_independent_trend_and_logistic_oracle(self):
        self.assertAlmostEqual(a.trend([1,3,5,7]),2);self.assertEqual(a.predict(0,0,{'margin':[7,3],'win':[2,5]}),(0,.5))
        self.assertAlmostEqual(a.predict(1,0,{'margin':[7,3],'win':[math.log(3),0]})[1],.75)
    def test_source_corruption(self):
        original=Path.read_bytes
        def read(path):
            b=original(path);return b+b' ' if path.name=='model_input.csv' else b
        with patch.object(Path,'read_bytes',read),self.assertRaisesRegex(ValueError,'payload pin'):a.audit()
    def test_late_prior_rejected(self):
        row={'a':'a','h':'h','completed':'True','neutral_site':'True','start_date':'2030-01-01T00:00Z','away_points':'10','home_points':'7'}
        with self.assertRaisesRegex(ValueError,'prior timing'):a.ratings([row],a.dt('2026-12-15T00:00Z'))
    def test_target_leak_and_duplicate_rejected(self):
        root=Path('forward_originals');rows=a.csvrows(root/'model_input.csv')
        for mode in ['leak','duplicate']:
            panel=copy.deepcopy(rows)
            if mode=='leak':next(r for r in panel if r['week']=='16')['away_points']='10'
            else:panel.append(panel[0])
            with self.subTest(mode=mode),self.assertRaises(ValueError):a.analyze(panel,{},[],[],{}, {},a.dt('2026-12-15T22:18:26Z'))
    def test_prediction_mutation_rejected(self):
        original=a.predict
        def wrong(*args):
            m,p=original(*args);return m,p+.01
        with patch.object(a,'predict',wrong),self.assertRaisesRegex(ValueError,'prediction mismatch'):a.audit()
if __name__=='__main__':unittest.main()
