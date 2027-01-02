"""Dated release snapshot tests with no dependence on the live database."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
import sqlite3
import unittest

import release_snapshot_20261229 as snap
from count_forward import HERE,local,records


class ReleaseEvidence(unittest.TestCase):
    def test_ledger(self):
        rows = records(local(HERE/"release_snapshot_20261229_releases.csv",
            "d03b064ee9291da7a476e9d0b5f89ec5974cacaaa5f7c3180a6b5f8671245eeb"))
        sources = records(local(HERE/"release_snapshot_20261229_sources.csv",
            "4c97a203cf25e8e591f245b41aeda22e5851e3f05d8c96f17e0933652b59fae5"))
        snap.verify(rows,sources)
        self.assertEqual(Counter(r["role"] for r in rows),{"CHAMPION":3,"CHALLENGER":4,"RESEARCH":1})
        self.assertEqual({r["release"] for r in rows if int(r["scoring"])},
                         {f"NHL_{m}_DAY0_V1_20261025" for m in ("ML","PL","OU")})
        self.assertEqual(sum(int(r["golden_links"]) for r in rows),6)
        self.assertEqual(sum(int(r["research_links"]) for r in rows),16)
        self.assertEqual(sum(len(r["aliases"].split("|")) for r in rows if r["aliases"]),8)
        self.assertEqual([int(sources[0][k]) for k in ("model_files","public_market","selected","total_bytes")],
                         [360,51,411,36487226])
        with self.assertRaises(AssertionError):
            snap.verify([dict(rows[0],marker_hits="v0.1"),*rows[1:]],sources)

    def test_metadata_digest(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.row_factory = sqlite3.Row
            data = db.execute("select 'FF',2,'MODEL_INTERNAL' union all select 'aa',3,'PUBLIC_MARKET'").fetchall()
            expected = sha256(b"aa\nff\n").hexdigest()
            self.assertEqual(snap.digest(data),expected)
            self.assertEqual(snap.digest(data[::-1]),expected)
            self.assertNotEqual(snap.digest(data[:1]),expected)

    def test_authority_files(self):
        for location,h in snap.PINS.items():
            role = "CODE" if location==snap.CODE else "AUTHORITY"
            p = snap.ROOT/location
            entry = dict(artifact_role=role,location=location,bytes=p.stat().st_size,sha256=h)
            self.assertEqual(snap.artifact(snap.ROOT,entry),p.read_bytes())
            with self.assertRaises(AssertionError):
                snap.artifact(snap.ROOT,dict(entry,sha256="0"*64))
