"""Inline NFL board fixes, 2026-12-22: retrospective restatement, Windows capture paths, unscored rows."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import scripts.nfl_history as history
import scripts.nfl_inline as inline


class LocalCapture(unittest.TestCase):
    def test_windows_capture_path_maps_onto_data_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            target = data / "captures" / "20261222T133104Z_82dd32" / "quotes.csv"
            target.parent.mkdir(parents=True)
            target.write_text("x")
            recorded = r"C:\Github\Sports-Betting\data\captures\20261222T133104Z_82dd32\quotes.csv"
            self.assertEqual(history.local_capture(recorded, data), target)

    def test_unmapped_path_is_returned_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            recorded = r"C:\elsewhere\quotes.csv"
            self.assertEqual(history.local_capture(recorded, Path(tmp)), Path(recorded))


class Restate(unittest.TestCase):
    def setUp(self):
        self.records = [dict(contract_id="c1", model_release_id="R", nfl_week="16", run_id="20261222T133110Z",
                             quote_id="BOVADA:1", market="Total", side="Under", line="41", american_odds="-110",
                             original_tier="B+", cash_n_bets=None, cash_pnl_per_bet=None, nfl_bet_status="UNKNOWN")]
        self.review = [{"Contract": "c1", "Model": "R", "Bet status": "UNKNOWN", "Bets": None,
                        "Segment P&L / bet": None}]
        self.accounts = dict(link_run_id=4, accounts_run_id=8,
                             statuses={("NFL:2026-W16:20261222T133110Z", "BOVADA:1", "R", "Total", "Under", 41.0,
                                        -110.0): "BET · exact"},
                             cash={("R", "Total", "B+"): (1, -3.0, 3.0)})
        self.meta = {"accounts": {"run_id": 7, "link_run_id": 3}}

    def test_restates_copies_and_labels_the_sources(self):
        from gambling.pipeline import nfl_view
        with mock.patch.object(nfl_view, "linked_accounts", return_value=self.accounts), \
                mock.patch.object(inline, "coverage_to", return_value="2026-12-22T16:11:45+00:00"), \
                mock.patch.object(nfl_view, "_number", side_effect=lambda v: float(v) if v not in ("", None) else None):
            records, review, identity, prefix = inline.restate(Path("/nonexistent"), self.meta, self.records,
                                                               self.review)
        self.assertEqual(identity, dict(run_id=8, link_run_id=4,
                                        exposure=dict(coverage_to="2026-12-22T16:11:45+00:00")))
        self.assertEqual(review[0]["Bets"], 1)
        self.assertEqual(review[0]["Segment P&L / bet"], -3.0)
        self.assertEqual(review[0]["Bet status"], "BET · exact")
        self.assertIn("import 8, link run 4", prefix)
        self.assertIn("scored with import 7, link run 3", prefix)
        # the sealed inputs are untouched
        self.assertIsNone(self.records[0]["cash_n_bets"])
        self.assertEqual(self.review[0]["Bet status"], "UNKNOWN")

    def test_no_link_run_is_refused(self):
        from gambling.pipeline import nfl_view
        with mock.patch.object(nfl_view, "linked_accounts", return_value={}):
            with self.assertRaisesRegex(ValueError, "no reconciled link run"):
                inline.restate(Path("/nonexistent"), self.meta, self.records, self.review)


if __name__ == "__main__":
    unittest.main()
