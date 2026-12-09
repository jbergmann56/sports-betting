import csv, hashlib, tempfile, unittest
from pathlib import Path
try:
    from gambling.betsheets.nfl.nfelo_guard import admit
except ModuleNotFoundError as exc:
    if exc.name != "gambling":raise
    from nfelo_guard import admit
C='a'*40
class GuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=Path(self.tmp.name)
        self.f=dict(game_key='2026_11_ARI_KC',away_team='ARI',home_team='KC',cohort='PROSPECTIVE_CAPTURE',source_commit=C,start_utc='2026-11-22T18:00:00Z',forecast_observed_utc='2026-11-18T14:00:00Z',home_line_close='-3.5',nfelo_home_probability_close='.6',nfelo_away_cover_prob_close='.55',nfelo_away_push_prob_close='0',nfelo_away_loss_prob_close='.45',nfelo_home_cover_prob_close='.45',nfelo_home_push_prob_close='0',nfelo_home_loss_prob_close='.55')
        q=dict(model='CHAMPION',event_id='123',game_key=self.f['game_key'],market='Spread',side='Away',bet='ARI +3.5',line='3.5',odds='-110',tip_ct='2026-11-22 12:00 CT',quote_observed_utc='2026-11-18T14:00:30Z',book_quote_utc='2026-11-18T14:00:29Z')
        self.q=[q,dict(q,side='Home',bet='KC -3.5',line='-3.5')]
    def save(self,p,rows):
        with p.open('w',newline='') as h:
            w=csv.DictWriter(h,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
        return hashlib.sha256(p.read_bytes()).hexdigest()
    def run_case(self,expected,fc=None,qs=None,evidence=None,**kwargs):
        f=[dict(self.f,**(fc or {}))];p=self.d/'f.csv';q=self.d/'q.csv';fh=self.save(p,f);qh=self.save(q,self.q if evidence is None else evidence)
        opts=dict(forecast_sha256=fh,quote_sha256=qh,approved_commit=C);opts.update(kwargs)
        allowed,report=admit(self.q if qs is None else qs,p,q,**opts)
        self.assertEqual(report['game_status'][self.f['game_key']],expected);self.assertEqual(len(allowed),int(expected=='ADMITTED_TO_FROZEN_JOIN'))
    def test_valid(self):self.run_case('ADMITTED_TO_FROZEN_JOIN')
    def test_commit_placeholder(self):self.run_case('UNAPPROVED_SOURCE_COMMIT',fc={'source_commit':'placeholder'})
    def test_different_commit(self):self.run_case('UNAPPROVED_SOURCE_COMMIT',fc={'source_commit':'b'*40})
    def test_half_point_push(self):self.run_case('HALF_POINT_PUSH_NONZERO',fc=dict(nfelo_away_cover_prob_close='.52',nfelo_away_push_prob_close='.06',nfelo_away_loss_prob_close='.42',nfelo_home_cover_prob_close='.42',nfelo_home_push_prob_close='.06',nfelo_home_loss_prob_close='.52'))
    def test_opposite_distribution(self):self.run_case('OPPOSITE_SIDE_INCOHERENT',fc=dict(nfelo_home_cover_prob_close='.99',nfelo_home_loss_prob_close='.01'))
    def test_wrong_selection(self):self.run_case('SELECTION_SIDE_MISMATCH',qs=[dict(self.q[0],bet='KC +3.5'),self.q[1]])
    def test_no_receipt(self):self.run_case('MISSING_QUOTE_RECEIPT',qs=[dict(self.q[0],quote_observed_utc=''),self.q[1]])
    def test_altered_receipt(self):self.run_case('QUOTE_NOT_IN_APPROVED_RECEIPT_EVIDENCE',qs=[dict(self.q[0],quote_observed_utc='2026-11-18T14:00:31Z'),self.q[1]])
    def test_altered_odds(self):self.run_case('QUOTE_NOT_IN_APPROVED_RECEIPT_EVIDENCE',qs=[dict(self.q[0],odds='-105'),self.q[1]])
    def test_wrong_bet_line(self):self.run_case('SELECTION_LINE_MISMATCH',qs=[dict(self.q[0],bet='ARI +4'),self.q[1]])
    def test_missing_side(self):self.run_case('MISSING_OPPOSITE_QUOTE',qs=self.q[:1])
    def test_duplicate_side(self):self.run_case('DUPLICATE_QUOTE_SIDE',qs=self.q+[self.q[0]])
    def test_bad_mass(self):self.run_case('INVALID_PROBABILITY_MASS',fc={'nfelo_home_loss_prob_close':'.9'})
    def test_nan(self):self.run_case('INVALID_PROBABILITY',fc={'nfelo_home_probability_close':'nan'})
    def test_postkick(self):self.run_case('POST_KICKOFF_FORECAST',fc={'forecast_observed_utc':self.f['start_utc']})
    def test_retro(self):self.run_case('NOT_PROSPECTIVE_FORECAST',fc={'cohort':'ARCHIVED_RETROSPECTIVE'})
    def test_bad_forecast_hash(self):
        with self.assertRaisesRegex(ValueError,'UNAPPROVED_INPUT_HASH'):self.run_case('',forecast_sha256='0'*64)
    def test_bad_quote_hash(self):
        with self.assertRaisesRegex(ValueError,'UNAPPROVED_INPUT_HASH'):self.run_case('',quote_sha256='0'*64)
    def test_integer_push(self):
        q=[dict(self.q[0],line='3',bet='ARI +3'),dict(self.q[1],line='-3',bet='KC -3')]
        self.run_case('ADMITTED_TO_FROZEN_JOIN',fc=dict(home_line_close='-3',nfelo_away_cover_prob_close='.52',nfelo_away_push_prob_close='.06',nfelo_away_loss_prob_close='.42',nfelo_home_cover_prob_close='.42',nfelo_home_push_prob_close='.06',nfelo_home_loss_prob_close='.52'),qs=q,evidence=q)
if __name__=='__main__':unittest.main()
