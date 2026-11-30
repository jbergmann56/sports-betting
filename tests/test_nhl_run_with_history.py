"""Contract tests for historical refresh before pasted NHL scoring."""
import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from gambling.betsheets.nhl import run_with_history as workflow

class RunWithHistoryTests(unittest.TestCase):
    def inputs(self, root):
        args=["--date","2026-11-30","--history-start","2026-11-24"]
        for key in ("archive","paste","schedule","nhl-db","accounts-db","archived-csv","external-spec"):
            path=root/key
            path.write_bytes(key.encode())
            args.extend(["--"+key,str(path)])
        return args+["--output",str(root/"out"),"--csv-only","--allow-partial"]

    def test_refresh_before_scoring(self):
        with TemporaryDirectory() as d:
            root=Path(d);args=self.inputs(root)
            calls=[]
            def update(archive,source,output,**kwargs):
                calls.append("update")
                self.assertEqual(source,root/"nhl-db")
                self.assertEqual(kwargs["start"],"2026-11-24")
                self.assertEqual(kwargs["cutoff"],"2026-11-30")
                self.assertEqual(kwargs["archived_csv"],root/"archived-csv")
                output.mkdir()
                (output/"nhl.sqlite").write_bytes(b"staged")
                receipt=dict(status="COMPLETE_STAGED",cutoff_exclusive="2026-11-30",
                             coverage_certified=False,evidence="ARCHIVED_CSV_UNVERIFIED")
                (output/"update_receipt.json").write_text(json.dumps(receipt))
                return receipt
            def score(args):
                calls.append("score")
                self.assertEqual(args[args.index("--nhl-db")+1],str(root/"out/history/nhl.sqlite"))
                self.assertEqual(args[args.index("--accounts-db")+1],str(root/"accounts-db"))
                self.assertEqual(args[args.index("--external-spec")+1],str(root/"external-spec"))
                self.assertIn("--csv-only",args)
                self.assertIn("--allow-partial",args)
                return 2
            with patch.object(workflow.results_update,"update",side_effect=update), patch.object(workflow.run_paste,"main",side_effect=score):
                self.assertEqual(workflow.main(args),2)
            self.assertEqual(calls,["update","score"])
            evidence=json.loads((root/"out/workflow_inputs.json").read_text())
            self.assertEqual(evidence["staged_db_sha256"],hashlib.sha256(b"staged").hexdigest())
            self.assertFalse(evidence["coverage_certified"])
            self.assertEqual((root/"nhl-db").read_bytes(),b"nhl-db")

    def test_failed_history_prevents_scoring(self):
        with TemporaryDirectory() as d:
            root=Path(d);args=self.inputs(root)
            with patch.object(workflow.results_update,"update",side_effect=RuntimeError("conflict")), patch.object(workflow.run_paste,"main") as score:
                with self.assertRaisesRegex(RuntimeError,"conflict"):
                    workflow.main(args)
                score.assert_not_called()

    def test_unaccepted_receipt_prevents_scoring(self):
        with TemporaryDirectory() as d:
            root=Path(d);args=self.inputs(root)
            with patch.object(workflow.results_update,"update",return_value={"status":"FAILED"}), patch.object(workflow.run_paste,"main") as score:
                with self.assertRaisesRegex(ValueError,"not accepted"):
                    workflow.main(args)
                score.assert_not_called()
