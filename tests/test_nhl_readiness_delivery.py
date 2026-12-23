"""Exercise readiness publication against the real delivery manifest."""
import csv
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from gambling.betsheets.nhl import delivery as d, inline_export as ie, readiness as r
from gambling.betsheets.nhl import run_paste as rp, display_delivery as dd


class ReadinessDeliveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = root = Path(temp.name)
        for folder in ("native/run/scored","native/intake","native/state_snapshot","paste_intake"):
            (root/folder).mkdir(parents=True)
        for name,value in (("native/intake/board.json","[]"),("paste_intake/board.json","[]"),
                           ("paste_intake/raw.txt","synthetic"),("paste_intake/schedule.json","{}")):
            (root/name).write_text(value)
        self.score = root/"native/run/scored/all_scored_with_pnl.csv"
        fields = [key for _,key in ie.FIELDS]
        base = dict.fromkeys(fields,"")
        base.update(game="A @ B",market="ML",start_utc="2026-12-04T21:00:00Z",
                    model="Test",tier="Lean",authorized_stake_usd="0",scoring_status="RESEARCH",
                    actual_cutoff="2026-11-10")
        with self.score.open("w",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=fields)
            writer.writeheader()
            writer.writerows([dict(base,selection="A",american_odds="120",internal_ev="0.1",puckcast_ev="0"),
                              dict(base,selection="B",american_odds="-140",internal_ev="-0.1")])
        self.snapshot = root/"native/state_snapshot/nhl.sqlite"
        with closing(sqlite3.connect(self.snapshot)) as db:
            db.execute("CREATE TABLE games(date TEXT)")
            db.executemany("INSERT INTO games VALUES (?)",[("2026-12-03",),("2026-12-04",)])
            db.commit()
        self.daily = dict(status="COMPLETE_OFFLINE_RESEARCH",date="2026-12-04",
                          outputs={self.score.name:d.digest(self.score)},
                          state_snapshot_sha256={"nhl.sqlite":d.digest(self.snapshot)})
        self.receipt = dict(status="COMPLETE_OFFLINE_RESEARCH",date="2026-12-04",
                            all_rows=2,positive_rows=1,gs_rows=0,quote_status="USER_PASTED_UNAUTHENTICATED",
                            schedule_source="synthetic",raw_sha256=d.digest(root/"paste_intake/raw.txt"),
                            schedule_sha256=d.digest(root/"paste_intake/schedule.json"),
                            board_sha256=d.digest(root/"paste_intake/board.json"))
        d.write_new(root/"native/daily_receipt.json",self.daily)
        d.write_new(root/d.SCORING_RECEIPT,self.receipt)
        d.create_manifest(root,self.receipt,self.daily)
        self.before = {p:p.read_bytes() for p in (self.score,self.snapshot,root/d.SCORING_RECEIPT,root/d.PLAN)}

    def unchanged(self):
        for path,content in self.before.items():
            self.assertEqual(path.read_bytes(),content)

    def test_publish_actual_manifest_and_snapshot(self):
        report = r.publish(self.root)
        self.assertEqual(json.loads((self.root/r.FILENAME).read_text()),report)
        self.assertEqual(report["manifest_sha256"],d.digest(self.root/d.PLAN))
        self.assertEqual(report["history"]["games_before_cutoff"],1)
        self.assertEqual(report["puckcast"]["status"],"PARTIAL")
        self.assertEqual(report["coverage"]["positive"],1)
        self.assertFalse(report["actual_cash_pnl"]["ledger_freshness_certified"])
        self.unchanged()
        before=(self.root/r.FILENAME).read_bytes()
        with self.assertRaises(FileExistsError):
            r.publish(self.root)
        self.assertEqual((self.root/r.FILENAME).read_bytes(),before)

    def test_tampered_score_refuses_publication(self):
        self.score.write_text(self.score.read_text()+"tampered")
        self.assertEqual(r.publish_for_delivery(self.root),d.DELIVERY_FAILED)
        self.assertFalse((self.root/r.FILENAME).exists())
        failure=json.loads((self.root/"readiness_delivery_failure.json").read_text())
        self.assertEqual(failure["status"],"READINESS_DELIVERY_FAILED")
        self.assertEqual((self.root/d.SCORING_RECEIPT).read_bytes(),self.before[self.root/d.SCORING_RECEIPT])

    def test_snapshot_tamper_refuses_publication(self):
        self.snapshot.write_bytes(self.snapshot.read_bytes()+b"tampered")
        with self.assertRaisesRegex(ValueError,"history snapshot checksum"):
            r.publish(self.root)
        self.assertFalse((self.root/r.FILENAME).exists())

    def test_runner_csv_only_publishes_report(self):
        with patch.object(dd,"publish") as display, patch.object(d,"deliver") as excel:
            self.assertEqual(rp.publish_products(self.root,csv_only=True,excel_timeout=10),0)
        display.assert_called_once_with(self.root)
        excel.assert_not_called()
        self.assertTrue((self.root/r.FILENAME).is_file())
        self.unchanged()

    def test_runner_report_failure_does_not_skip_other_products(self):
        with patch.object(r,"publish",side_effect=ValueError("test failure")), \
             patch.object(dd,"publish") as display, patch.object(d,"deliver",return_value=0) as excel:
            self.assertEqual(rp.publish_products(self.root,csv_only=False,excel_timeout=10),d.DELIVERY_FAILED)
        display.assert_called_once_with(self.root)
        excel.assert_called_once_with(self.root,10)
        self.assertTrue((self.root/"readiness_delivery_failure.json").is_file())
        self.unchanged()

    def test_runner_display_failure_keeps_report_and_excel_attempt(self):
        with patch.object(dd,"publish",side_effect=ValueError("test display failure")), \
             patch.object(d,"deliver",return_value=0) as excel:
            self.assertEqual(rp.publish_products(self.root,csv_only=False,excel_timeout=10),d.DELIVERY_FAILED)
        excel.assert_called_once_with(self.root,10)
        self.assertTrue((self.root/r.FILENAME).is_file())
        self.assertTrue((self.root/"display_delivery_failure.json").is_file())
        self.unchanged()


if __name__ == "__main__":
    unittest.main()
