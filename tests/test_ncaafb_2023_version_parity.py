import csv,unittest
from copy import deepcopy
from pathlib import Path
import pandas as pd
from scripts.research.ncaafb_2023_version_parity import compare

class VersionParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path('n31_originals/Gambling')
        cls.a=list(csv.DictReader((p/'betting_2023(1).csv').read_text().splitlines()))
        cls.b=pd.read_parquet(p/'betting_2023.parquet').to_dict('records')
    def test_original_all_fields_and_nulls_agree(self):
        r=compare(self.a,self.b)
        self.assertEqual((r['matched_ids'],r['compared_cells']),(911,8199))
        self.assertEqual(sum(r['conflicts_by_column'].values()),0)
        self.assertEqual(r['csv_nulls'],r['parquet_nulls'])
        self.assertEqual(r['available_flag_true_but_spread_missing'],29)
        self.assertEqual(r['csv_false_booleans'],r['parquet_false_booleans'])
    def test_duplicate_or_missing_identity_rejected(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):compare(self.a,self.b+[self.b[0]])
        b=deepcopy(self.b);b[0]['game_id']=None
        with self.assertRaisesRegex(ValueError,'missing'):compare(self.a,b)
    def test_numeric_null_and_boolean_mutations_detected(self):
        b=deepcopy(self.b);r=next(x for x in b if pd.notna(x['game_spread']))
        r['game_spread']+=.5;r['home_favorite']=not r['home_favorite'];r['over_under']=None
        out=compare(self.a,b)
        self.assertEqual({k:v for k,v in out['conflicts_by_column'].items() if v},{'game_spread':1,'over_under':1,'home_favorite':1})
    def test_reordering_safe_but_schema_and_invalid_boolean_rejected(self):
        self.assertEqual(compare(self.a,self.b),compare(list(reversed(self.a)),list(reversed(self.b))))
        b=deepcopy(self.b);b[0].pop('odds_source')
        with self.assertRaisesRegex(ValueError,'schema'):compare(self.a,b)
        b=deepcopy(self.b);b[0]['home_favorite']='unknown'
        with self.assertRaisesRegex(ValueError,'boolean'):compare(self.a,b)

if __name__=='__main__':unittest.main()
