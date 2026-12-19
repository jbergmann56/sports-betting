import hashlib
import io
from pathlib import Path
import tempfile
import unittest
import zipfile
from lineage_archive_audit import member_matches, require_digest, summarize


class SourceAuditTest(unittest.TestCase):
    def test_member_bytes_not_filename(self):
        b = io.BytesIO()
        h = hashlib.sha256(b'original').hexdigest()
        with zipfile.ZipFile(b,'w') as z:
            z.writestr('renamed.csv',b'original')
            z.writestr('expected.csv',b'changed')
            z.writestr('account.csv',b'original')
        with zipfile.ZipFile(b) as z:
            matches,n = member_matches(z,{h})
        self.assertEqual((matches[h],n),(1,2))

    def test_duplicate_member_content(self):
        b = io.BytesIO()
        h = hashlib.sha256(b'same').hexdigest()
        with zipfile.ZipFile(b,'w') as z:
            z.writestr('a',b'same')
            z.writestr('b',b'same')
        with zipfile.ZipFile(b) as z:
            matches,_ = member_matches(z,{h})
        row=('d','s','g','id','m','t',None,h)
        result=summarize([row,row],matches)
        self.assertEqual((result['scores'],result['rows_with_matching_source_bytes'],
                          result['rows_with_unique_source_member']),(1,1,0))

    def test_ambiguous_score_id(self):
        a=('d','s','g','id','m','t',None,'a')
        with self.assertRaises(ValueError):
            summarize([a,a[:-1]+('b',)],{})

    def test_missing_source_or_asof(self):
        a=('d','s','g','id','m','t',None,None)
        r=summarize([a],{})
        self.assertEqual((r['source_hash_present'],r['probability_asof_present'],
                          r['rows_with_matching_source_bytes']),(0,0,0))

    def test_digest_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source'; p.write_bytes(b'a')
            require_digest(p,hashlib.sha256(b'a').hexdigest())
            with self.assertRaises(ValueError):
                require_digest(p,hashlib.sha256(b'b').hexdigest())
