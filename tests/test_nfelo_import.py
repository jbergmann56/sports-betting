import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
from gambling.betsheets.nfl.nfelo_import import normalize

class ImportTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.f=dict(game_id='2026_12_OAK_CLE',season='2026',week='12',away_team='OAK',home_team='CLE',nfelo_version='4.4.0',home_closing_line_rounded_nfelo='-1.5',home_line_close='-3',home_probability_nfelo='.65',home_cover_prob='.5',home_push_prob='.1',home_loss_prob='.4',away_cover_prob='.4',away_push_prob='.1',away_loss_prob='.5')
        self.s=dict(game_key='2026_12_LV_CLE',start_utc='2026-11-30T18:00:00Z',home_score='',away_score='')
    def write(self,name,rows):
        p=self.root/name
        with p.open('w',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        return p,hashlib.sha256(p.read_bytes()).hexdigest()
    def run_case(self,fs=None,ss=None,**kwargs):
        f,fh=self.write('source.csv',[self.f] if fs is None else fs)
        s,sh=self.write('schedule.csv',[self.s] if ss is None else ss)
        opts=dict(source_sha256=fh,schedule_sha256=sh,commit='a'*40,published_utc='2026-11-30T15:00:00Z',retrieved_utc='2026-11-30T16:00:00Z',season=2026)
        opts.update(kwargs)
        return normalize(f,s,**opts)
    def test_alias_and_provenance(self):
        rows,audit=self.run_case()
        self.assertEqual(audit['accepted'],1)
        r=rows[0]
        self.assertEqual(r['game_key'],'2026_12_LV_CLE')
        self.assertEqual(r['source_game_id'],'2026_12_OAK_CLE')
        self.assertEqual(r['source_generated_utc'],'')
        self.assertNotEqual(r['source_published_utc'],r['forecast_observed_utc'])
        self.assertEqual(r['forecast_observed_utc'],r['source_retrieved_utc'])
    def reject(self,reason,**kwargs):
        rows,audit=self.run_case(**kwargs)
        self.assertEqual(rows,[])
        self.assertEqual(audit['reason_counts'],{reason:1})
    def test_kickoff(self):self.reject('NOT_OBSERVED_PREGAME',retrieved_utc='2026-11-30T18:00:00Z')
    def test_postgame(self):self.reject('NOT_OBSERVED_PREGAME',retrieved_utc='2026-12-01T18:00:00Z')
    def test_final(self):self.reject('FINAL_SCORE_PRESENT',ss=[dict(self.s,home_score='0')])
    def test_missing_game(self):self.reject('NO_SCHEDULE_MATCH',ss=[dict(self.s,game_key='2026_12_LV_DEN')])
    def test_source_mismatch(self):self.reject('SOURCE_IDENTITY_MISMATCH',fs=[dict(self.f,away_team='DEN')])
    def test_version(self):self.reject('MISSING_VERSION',fs=[dict(self.f,nfelo_version='')])
    def test_half_point_push(self):self.reject('HALF_POINT_PUSH_NONZERO',fs=[dict(self.f,home_line_close='-3.5')])
    def test_market_not_model_handicap(self):
        rows,_=self.run_case()
        self.assertEqual(rows[0]['home_line_close'],'-3')
    def test_missing_market_handicap(self):self.reject('MARKET_HANDICAP_UNAVAILABLE',fs=[dict(self.f,home_line_close='')])
    def test_full_source_schema(self):
        row=dict(game_id=self.f['game_id'],nfelo_home_line_close='-1.5',home_line_close='-3',nfelo_home_probability_close='.65')
        for side in ('home','away'):
            for outcome in ('cover','push','loss'):
                row['nfelo_'+side+'_'+outcome+'_prob_close']=self.f[side+'_'+outcome+'_prob']
        rows,audit=self.run_case(fs=[row])
        self.assertEqual(audit['accepted'],1)
        self.assertEqual(rows[0]['home_line_close'],'-3')
        self.assertEqual(rows[0]['nfelo_version'],'')
    def test_bad_mass(self):self.reject('INVALID_PROBABILITY_MASS',fs=[dict(self.f,home_cover_prob='.9')])
    def test_bad_hash(self):
        with self.assertRaisesRegex(ValueError,'UNAPPROVED_INPUT_HASH'):self.run_case(source_sha256='b'*64)
    def test_schedule_hash(self):
        with self.assertRaisesRegex(ValueError,'UNAPPROVED_INPUT_HASH'):self.run_case(schedule_sha256='b'*64)
    def test_duplicate_source(self):
        with self.assertRaisesRegex(ValueError,'DUPLICATE_SOURCE_IDENTITY'):self.run_case(fs=[self.f,dict(self.f,game_id='2026_12_LV_CLE',away_team='LV')])
    def test_duplicate_schedule(self):
        with self.assertRaisesRegex(ValueError,'DUPLICATE_SCHEDULE_IDENTITY'):self.run_case(ss=[self.s,dict(self.s,game_key='2026_12_OAK_CLE')])
    def test_publication_order(self):
        with self.assertRaisesRegex(ValueError,'PUBLICATION_AFTER_RETRIEVAL'):self.run_case(published_utc='2026-11-30T17:00:00Z')
    def test_commit(self):
        with self.assertRaisesRegex(ValueError,'INVALID_COMMIT'):self.run_case(commit='invalid')

if __name__=='__main__':unittest.main()
