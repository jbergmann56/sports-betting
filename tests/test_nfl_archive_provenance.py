import hashlib
import json
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from research.nfl.audit_archived_provenance import audit, coherent_vectors


class ArchiveProvenanceTests(unittest.TestCase):
    def database(self,path,source):
        with closing(sqlite3.connect(path)) as c, c:
            c.execute('create table model_scores (score_id text, quote_id text, game_key text, model_role text, model_version text, scored_at_utc text, source_row_json text, sport text, quote_captured_utc text)')
            c.execute('create table market_quotes (quote_id text)')
            c.execute('create table events (event_id text)')
            for i,role in enumerate(['CHAMPION','CHALLENGER']):
                c.execute('insert into model_scores values (?,?,?,?,?,?,?,?,?)',
                          (str(i),'q','g',role,'unverified_label','2026-11-01T12:00:00Z',json.dumps(source),'NFL','2026-11-01T11:00:00Z'))

    def test_real_rows_are_read_only_and_role_pair_not_admitted(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'fixture.sqlite';self.database(p,{'champion_p':.6})
            before=hashlib.sha256(p.read_bytes()).hexdigest();r=audit(p,'fixture')
            self.assertEqual(r['role_label_paired_quote_candidates'],1)
            self.assertEqual(r['candidate_quotes_with_vectors_for_both_roles'],0)
            self.assertEqual(r['admitted_pairs_in_this_snapshot'],0)
            self.assertEqual(before,hashlib.sha256(p.read_bytes()).hexdigest())

    def test_nested_vector_discovery_still_not_certification(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'fixture.sqlite'
            self.database(p,{'Full source record':json.dumps({'P win':.55,'P push':.05,'P loss':.4})})
            r=audit(p,'fixture')
            self.assertEqual(r['candidate_quotes_with_vectors_for_both_roles'],1)
            self.assertEqual(r['admitted_pairs_in_this_snapshot'],0)
            self.assertIn('Inventory only',r['admission_basis'])

    def test_invalid_and_conditional_vectors_not_invented(self):
        for source in [{'p_win':.6},{'p_win':.6,'p_push':None,'p_loss':.4},
                       {'p_win':True,'p_push':0,'p_loss':0},
                       {'p_win':.8,'p_push':.1,'p_loss':.4}]:
            self.assertFalse(coherent_vectors(source))
        self.assertTrue(coherent_vectors({'p_win':.6,'p_push':0,'p_loss':.4}))


if __name__=='__main__':unittest.main()
