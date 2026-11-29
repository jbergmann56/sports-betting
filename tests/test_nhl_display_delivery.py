import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import csv
import json

from gambling.betsheets.nhl import display_delivery as dd
from gambling.betsheets.nhl.pasted_board import sha
from test_nhl_display_adapter import row


class DisplayDeliveryTests(unittest.TestCase):
    def test_verified_publication_and_retry(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [row(), row(market="GS ML", game="Away Goals @ Home Goals",
                               selection="Home Goals", internal_ev="-0.01",
                               puckcast_ev="")]
            source = root / "scores.csv"
            with source.open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            digest = sha(source.read_bytes())
            plan = dict(all_rows_path=source.name, inputs={source.name: digest},
                        counts=dict(all_rows=2, positive_rows=1, gs_rows=1))
            receipt = dict(date="2026-11-29")
            with patch.object(dd.delivery, "load_verified", return_value=(plan, receipt, {})):
                result = dd.publish(root)
                path = root / dd.FILENAME
                self.assertEqual(json.loads(path.read_text()), result)
                self.assertEqual(result["source_sha256"], digest)
                self.assertEqual(result["view"]["rows"][0]["baseline_ev"], -.00875)
                self.assertEqual(len(result["grand_salami"]), 1)
                before = path.read_bytes()
                with self.assertRaises(FileExistsError):
                    dd.publish(root)
                self.assertEqual(path.read_bytes(), before)
                path.unlink()
                source.write_text("changed")
                with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                    dd.publish(root)
                self.assertFalse(path.exists())

    def test_counts_mismatch(self):
        with self.assertRaisesRegex(ValueError, "coverage"):
            dd.payload([row()], slate_date="2026-11-29", source_path="test.csv",
                       source_sha256="test", counts=dict(all_rows=1, positive_rows=0, gs_rows=0))
