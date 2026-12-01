"""Results orchestration tests: mock only the frozen importer process."""
import hashlib
import json
import sqlite3
import subprocess
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from gambling.betsheets.nhl import results_update as ru

class ResultsUpdateTests(unittest.TestCase):
    def test_exclusive_dates(self):
        self.assertEqual(ru.dates("2026-11-29","2026-12-02"),
                         ["2026-11-29","2026-11-30","2026-12-01"])
        with self.assertRaises(ValueError):
            ru.dates("2026-11-30","2026-11-30")

    def exercise(self, root, *, pending=False, fail=False):
        source=root/"source.sqlite"
        with closing(sqlite3.connect(source)) as c, c:
            c.execute("CREATE TABLE games(date TEXT)")
            c.execute("INSERT INTO games VALUES('2026-11-28')")
        before=hashlib.sha256(source.read_bytes()).hexdigest()
        archive=root/"authority.zip";archive.touch()
        saved=root/"saved";saved.mkdir()
        for day in ("2026-11-29","2026-11-30"):
            (saved/(day+".json")).write_text("{}")
        out=root/"update"
        def simulate(cmd, **kwargs):
            day=cmd[cmd.index("--date")+1]
            db=Path(cmd[cmd.index("--db")+1])
            self.assertNotEqual(db,source)
            self.assertEqual(cmd[cmd.index("--cutoff")+1],"2026-12-01")
            self.assertEqual(cmd[cmd.index("--json")+1],str(saved/(day+".json")))
            if fail and day=="2026-11-30":
                return subprocess.CompletedProcess(cmd,2,"","conflict")
            with closing(sqlite3.connect(db)) as c, c:
                c.execute("INSERT INTO games VALUES(?)",(day,))
            return subprocess.CompletedProcess(cmd,0,json.dumps(dict(
                date=day,nonfinal_ids=[123] if pending and day=="2026-11-30" else [],
                inserted=1)), "")
        with patch.object(ru,"stage",return_value=161), patch.object(ru.subprocess,"run",side_effect=simulate):
            if pending or fail:
                with self.assertRaises((ValueError,RuntimeError)):
                    ru.update(archive,source,out,start="2026-11-29",
                              cutoff="2026-12-01",saved_dir=saved)
                self.assertFalse((out/"nhl.sqlite").exists())
                self.assertEqual(json.loads((out/"update_receipt.json").read_text())["status"],"FAILED")
            else:
                receipt=ru.update(archive,source,out,start="2026-11-29",
                                  cutoff="2026-12-01",saved_dir=saved)
                self.assertEqual(receipt["status"],"COMPLETE_STAGED")
                self.assertEqual(receipt["games_before_cutoff"],3)
                self.assertEqual(len(receipt["dates"]),2)
                with closing(sqlite3.connect(out/"nhl.sqlite")) as c, c:
                    self.assertEqual(c.execute("SELECT COUNT(*) FROM games").fetchone()[0],3)
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),before)

    def test_successful_staged_copy(self):
        with TemporaryDirectory() as d:self.exercise(Path(d))

    def test_nonfinal_date_blocks_publication(self):
        with TemporaryDirectory() as d:self.exercise(Path(d),pending=True)

    def test_import_conflict_blocks_publication(self):
        with TemporaryDirectory() as d:self.exercise(Path(d),fail=True)

    def test_missing_saved_date(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            (root/"db").touch();(root/"zip").touch()
            with self.assertRaises(FileNotFoundError):
                ru.update(root/"zip",root/"db",root/"out",start="2026-11-29",
                          cutoff="2026-11-30",saved_dir=root)
            self.assertFalse((root/"out").exists())

    def test_archived_csv_staging(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            source=root/"source.sqlite"
            with closing(sqlite3.connect(source)) as c, c:
                c.execute("CREATE TABLE games(date TEXT)")
                c.execute("INSERT INTO games VALUES('2026-11-28')")
            before=hashlib.sha256(source.read_bytes()).hexdigest()
            archive=root/"authority.zip";archive.touch()
            csv=root/"results.csv";csv.write_text("date,away,home\n2026-11-29,MIN,CHI\n")
            def simulate(cmd, **kwargs):
                self.assertIn("import-csv",cmd)
                self.assertEqual(cmd[cmd.index("--cutoff")+1],"2026-11-30")
                snapshot=Path(cmd[cmd.index("--results")+1])
                self.assertEqual(snapshot.read_bytes(),csv.read_bytes())
                with closing(sqlite3.connect(cmd[cmd.index("--db")+1])) as c, c:
                    c.execute("INSERT INTO games VALUES('2026-11-29')")
                return subprocess.CompletedProcess(cmd,0,json.dumps(dict(inserted=1,matched=0,official_id_added=0)),"")
            with patch.object(ru,"stage",return_value=161), patch.object(ru.subprocess,"run",side_effect=simulate):
                receipt=ru.update(archive,source,root/"out",start="2026-11-29",
                                  cutoff="2026-11-30",archived_csv=csv)
            self.assertEqual(receipt["evidence"],"ARCHIVED_CSV_UNVERIFIED")
            self.assertFalse(receipt["coverage_certified"])
            self.assertEqual(receipt["games_before_cutoff"],2)
            self.assertEqual(receipt["archived_csv_sha256"],hashlib.sha256(csv.read_bytes()).hexdigest())
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),before)

    def test_archived_csv_cutoff_rejection(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            (root/"db").touch();(root/"zip").touch()
            csv=root/"results.csv";csv.write_text("date\n2026-11-30\n")
            with self.assertRaises(ValueError):
                ru.update(root/"zip",root/"db",root/"out",start="2026-11-29",
                          cutoff="2026-11-30",archived_csv=csv)
            self.assertFalse((root/"out").exists())
