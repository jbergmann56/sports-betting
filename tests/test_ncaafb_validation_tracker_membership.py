import unittest,tempfile
from pathlib import Path
from copy import deepcopy
import openpyxl
from scripts.research.ncaafb_validation_tracker_membership import run,extract,analyze,PATH
from scripts.research.ncaafb_2023_source_audit import read_pinned,LAYER,PINS
class TrackerMembershipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=run();w=openpyxl.load_workbook(PATH);cls.h,cls.p=extract(w);w.close()
        cls.layer=read_pinned('s2023_originals/Gambling/'+LAYER,PINS[LAYER])['rows']
    def test_membership_conserves_and_independent_sets_match(self):
        r=self.r;self.assertEqual((r['history_rows'],r['history_unique_ids']),(41,41))
        self.assertEqual(sum(x['rows'] for x in r['fold_counts']),41)
        a={x['game_id'] for x in self.h if x['fold_label']=='Training baseline'}
        b={x['game_id'] for x in self.h if x['fold_label']=='Yes'}
        self.assertEqual((len(a),len(b),len(a&b)),(15,26,0))
        self.assertEqual(r['cross_label_overlaps'][0]['shared_ids'],sorted(a&b))
    def test_2023_crosswalk_independent_note_oracle(self):
        ids={x['game_id'] for x in self.h if x['season']==2023}
        expected={x['Source Game ID']:x['Reconstruction Notes'] for x in self.layer if x['Source Game ID'] in ids}
        self.assertEqual(expected,{x['game_id']:x['layer_note'] for x in self.r['matched_2023']})
        self.assertEqual(len(expected),15);self.assertEqual(self.r['missing_2023_ids'],[])
    def test_duplicate_overlap_and_missing_layer_reported(self):
        h=deepcopy(self.h);h.append({**h[0],'fold_label':'Yes'})
        r=analyze(h,self.p,self.layer)
        self.assertEqual(r['duplicate_ids'][h[0]['game_id']],2)
        self.assertIn(h[0]['game_id'],r['cross_label_overlaps'][0]['shared_ids'])
        reduced=[x for x in self.layer if x['Source Game ID']!=h[0]['game_id']]
        self.assertIn(h[0]['game_id'],analyze(self.h,self.p,reduced)['missing_2023_ids'])
    def test_register_missing_timing_not_inferred_from_labels(self):
        r=self.r;self.assertEqual(len(r['register_rows']),4)
        self.assertEqual(r['register_verified_label_counts'],{'NO':4})
        self.assertEqual(set(r['register_timing_coverage'].values()),{0})
        self.assertFalse(r['executed_membership_verified']);self.assertFalse(r['independent_pregame_timing_verified'])
    def test_bad_hash_and_unused_outcome_private_changes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad';p.write_bytes(Path(PATH).read_bytes()+b'x')
            with self.assertRaisesRegex(ValueError,'hash'):run(p)
        w=openpyxl.load_workbook(PATH);w['History']['F5']='PRIVATE_UNUSED';w['History']['K5']='PRIVATE_UNUSED'
        h,p=extract(w);w.close();self.assertEqual((h,p),(self.h,self.p))
        self.assertNotIn('PRIVATE_UNUSED',str(analyze(h,p,self.layer)))
if __name__=='__main__':unittest.main()
