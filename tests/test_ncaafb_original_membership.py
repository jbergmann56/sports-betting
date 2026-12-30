import copy
import unittest
from scripts.research.ncaafb_original_membership import audit_membership


def fixtures():
    selected=[]
    for year, grade in [(2022,'L'),(2023,'W'),(2024,'L'),(2025,'W')]:
        selected.append(dict(Year=str(year),game_id=str(year*100),Week='8',Away='Away',
            Home='Home',Z='2',Provider='ESPN BET',Stage='close',AwayLine='3.5',
            Selected='True',Selection='Away',Odds='-110',Grade=grade))
    primary=[]
    for row,p in zip(selected[1:],[.5,26/51,26/52]):
        r=dict(row,FoldP=str(p),Outcome=str(int(row['Grade']=='W')))
        primary.append(r)
    features=copy.deepcopy(selected)
    return selected,primary,features,[]


class MembershipTests(unittest.TestCase):
    def test_exact_indexes_and_expanding_membership(self):
        result=audit_membership(*fixtures())
        self.assertEqual([r['train_n'] for r in result['folds']],[0,1,2])
        self.assertEqual([r['same_fold_overlap'] for r in result['folds']],[0,0,0])
        self.assertEqual(result['older_sensitivity_rows'],1)
        self.assertIsNone(result['membership'][0]['primary_csv_index0'])
        self.assertEqual(result['membership'][1]['primary_csv_index0'],0)
        self.assertEqual(result['cross_fold_test_to_later_training'][-1]['overlapping_keys'],1)

    def test_duplicate_game_cannot_inflate_calibration(self):
        s,p,f,l=fixtures();p.append(copy.deepcopy(p[0]))
        with self.assertRaisesRegex(ValueError,'duplicate'):audit_membership(s,p,f,l)

    def test_missing_member_and_changed_source_identity_rejected(self):
        s,p,f,l=fixtures()
        with self.assertRaisesRegex(ValueError,'membership'):audit_membership(s,p[:-1],f,l)
        p[0]['Selection']='Home'
        with self.assertRaisesRegex(ValueError,'source-row'):audit_membership(s,p,f,l)

    def test_older_sensitivity_probability_cannot_replace_primary_fold(self):
        s,p,f,l=fixtures();p[1]['FoldP']=str(26/52)
        with self.assertRaisesRegex(ValueError,'FoldP inconsistent'):audit_membership(s,p,f,l)

    def test_legacy_count_scope_is_checked_separately(self):
        s,p,f,l=fixtures()
        l=[dict(Year='2024',TrainW='1',TrainL='1',FrozenP=str(26/52))]
        result=audit_membership(s,p,f,l)
        self.assertEqual(result['legacy_all_season_folds'][0]['train_n'],2)
        self.assertEqual(result['folds'][1]['train_n'],1)
        l[0]['TrainL']='0'
        with self.assertRaisesRegex(ValueError,'legacy fold count'):audit_membership(s,p,f,l)


if __name__=='__main__':unittest.main()
