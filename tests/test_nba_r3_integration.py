"""R3 adapter contract tests; synthetic translation is not historical R3 evidence."""
import hashlib
from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from gambling.models.nba import r3_legacy as r3, r4_legacy as r4
from gambling.cli import build_parser


class R3IntegrationTests(unittest.TestCase):
    def test_cli_opt_in(self):
        args = build_parser().parse_args(["daily", "NBA", "--date", "2026-11-12",
                                         "--r3-release-dir", "frozen/r3", "--no-record"])
        self.assertEqual(args.r3_release_dir, "frozen/r3")
        self.assertIsNone(build_parser().parse_args(
            ["daily", "NBA", "--date", "2026-11-12"]).r3_release_dir)

    def test_manifest_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                r3.verify_release(directory)
            payload = b"synthetic manifest"
            (directory / "RELEASE_HASHES.json").write_bytes(payload)
            with self.assertRaisesRegex(ValueError, "manifest hash mismatch"):
                r3.verify_release(directory)
            with patch.object(r3, "PINNED_MANIFEST", hashlib.sha256(payload).hexdigest()):
                self.assertEqual(r3.verify_release(directory), directory)

    def test_wrong_release_rejected(self):
        with self.assertRaisesRegex(ValueError, "unexpected R3 release"):
            r3.adapt([{"Release": "wrong"}], [])

    def test_shadow_gate(self):
        for p, tier in [("0.55", "Shadow"), ("", "B")]:
            with self.subTest(p=p, tier=tier):
                with self.assertRaisesRegex(ValueError, "shadow policy"):
                    r3.adapt([{"Release": r3.SCORER_LABEL, "Market": "Total",
                               "Model_P": p, "Tier": tier}], [])

    def test_combined_contract_on_archived_r4_board(self):
        board = r4.load_frozen_board()
        quotes, forecasts = board["quotes"], board["sheet"]
        # Synthetic challenger rows exercise mapping only, not R3 probabilities.
        shadow = []
        for row in forecasts:
            row = dict(row, Release=r3.SCORER_LABEL)
            if row["Market"] == "Total":
                row.update(Model_P="", Tier="Shadow", Sizing_Status="SHADOW")
            shadow.append(row)
        before = [s for s in r4.adapt(forecasts, quotes) if s.release_id == r4.CHAMPION]
        combined = r3.combine(forecasts, shadow, quotes)
        self.assertEqual(before, [s for s in combined if s.release_id == r4.CHAMPION])
        expected = Counter((release, q.quote_id) for release in r4.RELEASES for q in quotes)
        self.assertEqual(Counter((s.release_id, s.quote_id) for s in combined), expected)
        self.assertTrue(all(s.recorded_role == "CHALLENGER" for s in combined
                            if s.release_id == r3.RELEASE_ID))


if __name__ == "__main__":
    unittest.main()
