import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from gambling.betsheets.nhl import daily_update as du

class DailyUpdateTests(unittest.TestCase):
    def exercise(self, fail=False, exit_code=0):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            keys=("archive","paste","schedule","nhl-db","accounts-db","archived-csv","external-spec")
            paths={k:root/k for k in keys}
            for p in paths.values(): p.write_bytes(b"fixture")
            out=root/"run"
            args=[v for k,p in paths.items() for v in ("--"+k,str(p))]
            args+=["--output",str(out),"--date","2026-11-30","--history-start","2026-11-24","--csv-only","--allow-partial"]
            def update(archive,db,history,**kw):
                self.assertEqual(kw["cutoff"],"2026-11-30")
                self.assertEqual(kw["archived_csv"],paths["archived-csv"])
                if fail: raise ValueError("history conflict")
                history.mkdir()
                (history/"nhl.sqlite").write_bytes(b"updated")
                receipt=dict(status="COMPLETE_STAGED",cutoff_exclusive=kw["cutoff"],evidence="ARCHIVED_CSV_UNVERIFIED",coverage_certified=False)
                (history/"update_receipt.json").write_text(json.dumps(receipt))
                return receipt
            with patch.object(du.results_update,"update",side_effect=update),patch.object(du.run_paste,"main",return_value=exit_code) as scorer:
                if fail:
                    with self.assertRaisesRegex(ValueError,"history conflict"):du.main(args)
                    scorer.assert_not_called()
                    self.assertFalse((out/"history_link.json").exists())
                else:
                    self.assertEqual(du.main(args),exit_code)
                    scorer.assert_called_once()
                    actual=scorer.call_args.args[0]
                    self.assertEqual(actual[actual.index("--nhl-db")+1],str(out/"history"/"nhl.sqlite"))
                    self.assertEqual(actual[actual.index("--accounts-db")+1],str(paths["accounts-db"]))
                    self.assertIn("--allow-partial",actual)
                    self.assertIn("--csv-only",actual)
                    self.assertEqual(actual[actual.index("--external-spec")+1],str(paths["external-spec"]))
                    link=json.loads((out/"history_link.json").read_text())
                    self.assertEqual(link["history_db_sha256"],hashlib.sha256(b"updated").hexdigest())
                    self.assertFalse(link["coverage_certified"])
            self.assertEqual(paths["nhl-db"].read_bytes(),b"fixture")
    def test_success(self): self.exercise()
    def test_failed_history_blocks_scoring(self): self.exercise(fail=True)
    def test_delivery_failure_propagates(self): self.exercise(exit_code=2)
