import unittest,tempfile
from pathlib import Path
from copy import deepcopy
from decimal import Decimal
from scripts.research.ncaafb_master_2023_crosswalk import run,compare,load_pinned,SOURCES,FIELDS,numeric
class Master2023Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=run();cls.base=load_pinned(*SOURCES['layer'])[0]
    def test_saved_original_membership_and_strata_conserve(self):
        for c in self.r['comparisons'].values():
            self.assertEqual((c['matched'],c['numeric_cells_checked']),(910,7280))
            self.assertEqual((c['layer_only'],c['master_only'],c['label_conflicts']),([],[],[]))
            self.assertEqual(sum(s['n'] for s in c['note_strata']),910)
            self.assertEqual(len(set(i for s in c['note_strata'] for i in s['matched_ids'])),910)
    def test_exact_decimal_differences_independent_oracle(self):
        a={r['Source Game ID']:r for r in self.base}
        for name in ['reconstructed','authoritative']:
            b=load_pinned(*SOURCES[name])[0];expected=[]
            for r in b:
                for f in FIELDS:
                    gid=str(int(Decimal(r['Source Game ID'])));x=a[gid][f];y=r[f]
                    if (Decimal(x) if x else None)!=(Decimal(y) if y else None):expected.append((gid,f,x,y))
            actual=self.r['comparisons'][name]['numeric_conflicts']
            self.assertEqual(sorted(expected),sorted((d['id'],d['field'],d['layer'],d['master']) for d in actual))
        self.assertEqual(len(expected),293)
    def test_missing_ids_and_labels_are_explicit(self):
        subset=deepcopy(self.base[:-1]);subset[0]['Division Source']='CONTROL'
        c=compare(self.base,subset)
        self.assertEqual(c['layer_only'],[self.base[-1]['Source Game ID']]);self.assertEqual(len(c['label_conflicts']),1)
        subset[0]['Away Line']='999'
        self.assertTrue(any(d['field']=='Away Line' for d in compare(self.base,subset)['numeric_conflicts']))
    def test_bad_hash_duplicates_nonfinite_fail(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad';p.write_text('x')
            with self.assertRaisesRegex(ValueError,'hash'):load_pinned(p,SOURCES['layer'][1])
        rows=deepcopy(self.base);rows[1]['Source Game ID']=rows[0]['Source Game ID']
        with self.assertRaisesRegex(ValueError,'duplicate'):compare(self.base,rows)
        for x in ['NaN','Infinity']:
            with self.assertRaisesRegex(ValueError,'nonfinite'):numeric(x)
        self.assertEqual(numeric('0'),Decimal(0));self.assertIsNone(numeric(''))
    def test_private_outcomes_unused_and_row_order_invariant(self):
        rows=deepcopy(self.base)
        for r in rows:
            for k in ['NET $','Bet $','Away Score','Home Score','My Bet']:r[k]='DO_NOT_EXPORT'
        c=compare(self.base,rows[::-1]);self.assertEqual(c['numeric_conflicts'],[])
        self.assertNotIn('DO_NOT_EXPORT',str(c));self.assertEqual(c['matched'],910)
if __name__=='__main__':unittest.main()
