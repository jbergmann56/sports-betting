import hashlib
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nfl.manual_run import display_projection, ensure_artifact_tool_alias, write_utf8_bytes


class ManualRunBytesTests(unittest.TestCase):
    def test_positive_export_retains_status_and_missing_data_fields(self):
        payload = {"rows": [{"signal_ev": .12, "ev_basis": "EXACT_NO_PUSH", "authorization": "NOT_CERTIFIED", "signal_status": "BLOCKED", "signal_status_reason": "missing cutoff", "source_action": "PRODUCTION_QUALIFIED", "actual_coverage": "NO_LINK", "paper_coverage": "UNAVAILABLE"}]}
        headers, rows = display_projection([["TEN ML"]], ["Bet"], payload, {})
        self.assertEqual(headers[-8:], ["Signal EV", "Signal EV basis", "Authorization", "Signal status", "Signal status reason", "Original source action", "Cash P&L coverage", "Paper P&L coverage"])
        self.assertEqual(rows[0][-8:], [.12, "EXACT_NO_PUSH", "NOT_CERTIFIED", "BLOCKED", "missing cutoff", "PRODUCTION_QUALIFIED", "NO_LINK", "UNAVAILABLE"])

    def test_optional_nfelo_fields_append_without_replacing_required_display(self):
        payload = {"rows": [{"signal_ev": .12, "ev_basis": "EXACT_NO_PUSH", "authorization": "NOT_CERTIFIED", "signal_status": "SCORED", "signal_status_reason": None, "source_action": "RESEARCH_POSITIVE_EV", "actual_coverage": None, "paper_coverage": None, "nfelo_provisional_ev": .02, "nfelo_provisional_binary_ml_ev": .01, "nfelo_provisional_status": "CURRENT"}]}
        headers, rows = display_projection([["TEN ML"]], ["Bet"], payload, {"nfelo_provisional": True})
        self.assertEqual(headers[-3:], ["nfelo_provisional_ev", "nfelo_provisional_binary_ml_ev", "nfelo_provisional_status"])
        self.assertEqual(rows[0][-3:], [.02, .01, "CURRENT"])
        self.assertEqual(rows[0][-11], .12)

    def test_replay_text_hash_is_platform_newline_stable(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "paste.txt"
            text = "Spread\n-3.5\n-110\n"
            write_utf8_bytes(path, text)
            self.assertEqual(path.read_bytes(), text.encode("utf-8"))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), hashlib.sha256(text.encode("utf-8")).hexdigest())

    def test_artifact_runtime_alias_is_scoped_to_disposable_root(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            alias = ensure_artifact_tool_alias(root)
            if alias:
                self.assertEqual(alias, "artifact_tool_v2")
                self.assertEqual(
                    (root / "artifact_tool.py").read_text(encoding="utf-8"),
                    "from artifact_tool_v2 import SpreadsheetFile, Workbook\n",
                )
            else:
                self.assertFalse((root / "artifact_tool.py").exists())


if __name__ == "__main__":
    unittest.main()
