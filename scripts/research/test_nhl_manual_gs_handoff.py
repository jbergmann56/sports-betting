import csv
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


class GrandSalamiManualHandoffTests(unittest.TestCase):
    def test_line_comparability_and_coverage(self):
        with (DATA / "gs_manual_handoff_audit.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 78)
        self.assertEqual(len({r["date"] for r in rows}), 78)
        self.assertEqual(sum(int(r["games"]) for r in rows), 581)
        self.assertEqual({r["manual_quote_eligibility"] for r in rows}, {"BLOCKED"})
        self.assertEqual(sum(float(r["handoff_game_sum"]) == float(r["v14_game_sum"]) for r in rows), 66)
        direct = [r for r in rows if r["bovada_direct_total"]]
        self.assertEqual(len(direct), 1)
        row = direct[0]
        self.assertEqual(row["date"], "2024-12-12")
        self.assertEqual(float(row["stored_total"]), float(row["bovada_direct_total"]))
        self.assertEqual([float(row[k]) for k in ("handoff_game_sum","v14_game_sum","bovada_game_sum")],
                         [83.5,85,83])
