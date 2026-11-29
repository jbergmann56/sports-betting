"""R3 adapter tests.

``R3IntegrationTests``: contract tests (synthetic translation is not historical R3 evidence).
``R3FrozenEvidenceTests``: the real recovered release in ``legacy_models/nba_r3`` on the Nov 28 handoff
fixture and the archived Nov 12 board.
"""
import csv
import hashlib
from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from gambling.models.nba import r3_legacy as r3, r4_legacy as r4
from gambling.cli import build_parser
from tests.test_nba_adapter import MODEL_ENV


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


NOV28 = Path(__file__).parent / "fixtures" / "nba_20261128_handoff"


def _read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class R3FrozenEvidenceTests(unittest.TestCase):
    """Real frozen R3 release (legacy_models/nba_r3), not synthetic rows."""

    def test_bundled_release_matches_pin(self):
        self.assertEqual(r3.verify_release(r3.BUNDLED_RELEASE_DIR), r3.BUNDLED_RELEASE_DIR)

    def test_real_nov28_r3_output_satisfies_shadow_policy(self):
        rows = _read(NOV28 / "expected" / "R3_forecasts.csv")
        self.assertTrue(rows and all(r["Release"] == r3.SCORER_LABEL for r in rows))
        for r in rows:
            if r["Market"] == "Total":
                self.assertEqual(r["Model_P"], "")
                self.assertIn(r["Tier"], ("Shadow", "Pass"))

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_adapter_path_reproduces_nov28_fixture(self):
        fresh = r3.run_frozen_scorer(NOV28 / "inputs" / "2026-11-28_nba_quotes.json",
                                     NOV28 / "inputs" / "nba_history_through_2026-11-27.csv",
                                     r3.BUNDLED_RELEASE_DIR)
        expected = _read(NOV28 / "expected" / "R3_forecasts.csv")
        self.assertEqual([(r["Game"], r["Market"], r["Selection"], r["Tier"]) for r in fresh],
                         [(r["Game"], r["Market"], r["Selection"], r["Tier"]) for r in expected])
        for a, b in zip(fresh, expected):
            for k in ("Model_P", "EV", "Full_Kelly", "Model_Home_Margin", "Predicted_Total"):
                if a[k] or b[k]:
                    self.assertAlmostEqual(float(a[k]), float(b[k]), delta=1e-9, msg=k)

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_real_r3_on_archived_nov12_board(self):
        board = r4.load_frozen_board()
        quotes, champion_fc = board["quotes"], board["sheet"]
        real = r3.run_frozen_scorer(r4.FIXTURE / "inputs" / "2026-11-12_nba_quotes.json",
                                    r4.FIXTURE / "inputs" / "nba_history_through_2026-11-11.csv",
                                    r3.BUNDLED_RELEASE_DIR)
        before = [s for s in r4.adapt(champion_fc, quotes) if s.release_id == r4.CHAMPION]
        combined = r3.combine(champion_fc, real, quotes)
        self.assertEqual(before, [s for s in combined if s.release_id == r4.CHAMPION])
        expected = Counter((release, q.quote_id) for release in r4.RELEASES for q in quotes)
        self.assertEqual(Counter((s.release_id, s.quote_id) for s in combined), expected)
        by_id = {q.quote_id: q for q in quotes}
        for s in combined:
            if s.release_id == r3.RELEASE_ID:
                self.assertEqual(s.recorded_role, "CHALLENGER")
                if by_id[s.quote_id].market == "Total":
                    self.assertIsNone(s.p_win)

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_pipeline_opt_in_records_r3_evidence(self):
        from gambling.pipeline.nba import run_nba_daily
        from tests.test_pipeline_nba import NOW, archived_forecasts
        from tests.test_nba_adapter import registry_authority
        with tempfile.TemporaryDirectory() as tmp:
            off = run_nba_daily("2026-11-12", r4.CAPTURE_20261112, Path(tmp) / "a", None,
                                scorer=lambda q, h: archived_forecasts(), authority=registry_authority(), now=NOW)
            self.assertEqual(off["r3_evidence"]["status"], "BLOCKED")
            on = run_nba_daily("2026-11-12", r4.CAPTURE_20261112, Path(tmp) / "b", None,
                               scorer=lambda q, h: archived_forecasts(), authority=registry_authority(), now=NOW,
                               r3_release_dir=r3.BUNDLED_RELEASE_DIR)
            ev = on["r3_evidence"]
            self.assertEqual((ev["status"], ev["release_manifest_sha256"]), ("SCORED_UNCERTIFIED", r3.PINNED_MANIFEST))
            out = Path(on["run_dir"]) / "forecasts_r3.csv"
            self.assertEqual(hashlib.sha256(out.read_bytes()).hexdigest(), ev["forecasts_sha256"])
            # R4 champion forecasts are untouched by the opt-in
            self.assertEqual((Path(off["run_dir"]) / "forecasts.csv").read_bytes(),
                             (Path(on["run_dir"]) / "forecasts.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
