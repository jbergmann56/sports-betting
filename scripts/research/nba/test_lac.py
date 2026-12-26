import json
import unittest
from pathlib import Path

from scripts.research.nba.lac import digest, forecast, loss, RC
from scripts.research.nba.lac_summary import summarize

ROOT = Path(__file__).resolve().parents[3] / "docs/research/nba/lac-v1/results"


class Validation(unittest.TestCase):
    def test_cutoff(self):
        for day in ("2026-12-13", "2026-12-14"):
            with self.assertRaisesRegex(ValueError, "leakage"):
                forecast("2026-12-13", [{"date": day}], [])

    def test_orientation(self):
        pred = dict(Model_Home_Margin=-3, Predicted_Total=207, Structural_Home_Win_P=.25)
        result = loss(pred, 105, 102)
        self.assertEqual((result["margin_mae"], result["total_mae"], result["brier"]), (0, 0, .0625))
        with self.assertRaises(ValueError):
            loss(pred, 101, 101)

    def test_candidate(self):
        meta = json.loads((ROOT/"candidate.json").read_text())
        self.assertFalse(meta["authorization"])
        self.assertEqual(meta["candidate"], RC)
        ledger = ROOT/"paired.csv"
        self.assertEqual(digest(ledger.read_bytes().replace(b"\r\n", b"\n")), meta["ledger_sha256"])
        report = summarize(ledger)
        self.assertEqual(report, json.loads((ROOT/"metrics.json").read_text()))
        self.assertEqual([report[k]["n"] for k in ("all_lac", "reconstructed", "pinned")], [15, 12, 3])

    def test_prior_archive_parity(self):
        from csv import DictReader
        fields = ("Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P")
        with (ROOT/"paired.csv").open(encoding="utf8") as f:
            rows = [[r["day"], r["away"], r["home"]] +
                    [float(r[a+"_"+k]) for a in ("split", "unified") for k in fields]
                    for r in DictReader(f) if r["archived"] == "True"]
        self.assertEqual(len(rows), 32)
        # Independent fingerprint from the three original identity comparison archives.
        self.assertEqual(digest(json.dumps(sorted(rows)).encode()),
                         "3a03271c06518a91bf7a1cc1f592f245b1f3c5500cdc66e0629368e1156ddf02")
