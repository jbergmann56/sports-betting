"""NHL state checkpoint contract; synthetic research rows only."""
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from gambling.betsheets.nhl import v11_state as s
from gambling.modeldata import open_store


class StateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.store = open_store(self.root / "shared.sqlite")
        self.addCleanup(self.store.con.close)
        self.source = self.root / "nhl.sqlite"
        with closing(sqlite3.connect(self.source)) as c, c:
            c.executescript(s.SCHEMA)
            c.execute("INSERT INTO games VALUES (?,?,?,?,?,?,?,?,?,?)",
                      ("2026-11-20","BOS","NYR",3,2,"REG","synthetic",None,"sha","ARCHIVED_STAGING"))
            row = {f: "" for f in s.PAPER_FIELDS}
            row.update({"Date":"2026-11-20","Game":"BOS @ NYR","Flat Stake Units":1,
                        "Flat Net Units":1,"Market":"ML","Selection":"BOS","Model":"test"})
            c.execute("INSERT INTO legacy_paper VALUES (?,?)",("synthetic",json.dumps(row)))
            c.execute("INSERT INTO snapshots VALUES (?,?,?,?,?,?)",
                      ("2026-11-21","quote","synthetic","REPLAY_RESEARCH_ONLY",None,
                       json.dumps([{"authorized_stake_usd":0,"model":"test"}])))
    
    def change(self, sql, args=()):
        with closing(sqlite3.connect(self.source)) as c, c:
            c.execute(sql,args)

    def test_roundtrip_and_duplicate(self):
        before = self.store.fetchall("SELECT * FROM model_release_status ORDER BY status_id")
        one = s.register(self.store,self.source,"test")
        two = s.register(self.store,self.source,"test")
        self.assertEqual(one["sha256"],two["sha256"])
        self.assertEqual(two["duplicates"],1)
        self.assertEqual(two["tables"]["games"]["new"],0)
        derived = s.materialize(self.store,one["sha256"],self.root/"derived.sqlite")
        self.assertEqual(s.extract(derived),s.extract(self.source))
        self.assertEqual(self.store.fetchall("SELECT * FROM model_release_status ORDER BY status_id"),before)

    def test_append_and_official_upgrade_preserve_parent(self):
        parent = s.register(self.store,self.source,"test")["sha256"]
        self.change("UPDATE games SET official_id=?, evidence=?, raw_sha=?",
                    ("123","NHL_NATIVE_HTTP_CAPTURE","official"))
        self.change("INSERT INTO games VALUES (?,?,?,?,?,?,?,?,?,?)",
                    ("2026-11-21","NYR","BOS",2,4,"REG","synthetic",None,"sha2","ARCHIVED_STAGING"))
        child = s.register(self.store,self.source,"test",parent)
        self.assertEqual(child["tables"]["games"],{"new":1,"matched":0,"evidence_upgrades":1})
        self.assertEqual(len(s.load(self.store,parent)["tables"]["games"]),1)
        self.assertEqual(len(s.load(self.store,child["sha256"])["tables"]["games"]),2)

    def test_conflicting_or_removed_history_rejected(self):
        parent = s.register(self.store,self.source,"test")["sha256"]
        self.change("UPDATE games SET ag=4")
        with self.assertRaisesRegex(ValueError,"conflicting"):
            s.register(self.store,self.source,"test",parent)
        self.change("DELETE FROM games")
        with self.assertRaisesRegex(ValueError,"removed"):
            s.register(self.store,self.source,"test",parent)
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_source_files")[0],1)

    def test_account_tables_rejected(self):
        self.change("CREATE TABLE actual_tickets(id TEXT)")
        with self.assertRaisesRegex(ValueError,"research-only"):
            s.register(self.store,self.source,"test")

    def test_wager_fields_and_authorized_forecast_rejected(self):
        for forecast in ({"authorized_stake_usd":5}, {"authorized_stake_usd":0,"ticket":"synthetic"}):
            self.change("UPDATE snapshots SET forecast_json=?",(json.dumps([forecast]),))
            with self.assertRaises(ValueError):
                s.register(self.store,self.source,"test")

    def test_grand_salami_tables_roundtrip(self):
        with closing(sqlite3.connect(self.source)) as c, c:
            c.executescript(s.GS_SCHEMA)
            c.execute("INSERT INTO gs_snapshots VALUES (?,?,?,?,?,?,?)",
                      ("2026-11-20","sha","{}",json.dumps([{"authorized_stake_usd":0}]),"synthetic","REPLAY_RESEARCH_ONLY",None))
            c.execute("INSERT INTO gs_grades VALUES (?,?,?,?,?)",
                      ("g","2026-11-20","sha","{}",None))
        digest = s.register(self.store,self.source,"test")["sha256"]
        self.assertEqual(s.extract(s.materialize(self.store,digest,self.root/"gs.sqlite")),s.extract(self.source))


if __name__ == "__main__":
    unittest.main()
