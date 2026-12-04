"""Offline tests for recovered V15 prospective evidence controls."""

import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/v15_prospective_audit.py")
spec = importlib.util.spec_from_file_location("nhl_v15_prospective_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLV15ProspectiveAudit(unittest.TestCase):
    def test_recovered_package_retains_research_only_boundary(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "paired.json").write_text(json.dumps([{
                "exploratory_game_bootstrap_95pct_brier_ci": [-0.1, 0.2],
                "use": "RESEARCH_ONLY_NO_MODEL_PROMOTION_OR_STAKES",
            }]), encoding="utf-8")
            (root / "metrics.json").write_text(json.dumps([{
                "account_dollars": "NOT_APPLICABLE_NO_ACTUAL_WAGER_LINK",
            }]), encoding="utf-8")
            (root / "contracts.json").write_text(json.dumps([{
                "authorized_stake_usd": 0,
                "game_id": "1",
                "model": "V15_JOINT_SCORE_RESEARCH",
                "official_source_url": "https://api-web.nhle.com/v1/gamecenter/1/boxscore",
            }]), encoding="utf-8")
            (root / "manifest.json").write_text(json.dumps({
                "status": "ALL_FINAL", "final_games": 1,
                "matched_model_only_contracts": 1,
                "model_promotion": "NONE",
                "account_pnl": "NOT_APPLICABLE_NO_BOVADA_TRANSACTIONAL_LINK",
            }), encoding="utf-8")
            with (root / "results.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["game_id"])
                writer.writeheader(); writer.writerow({"game_id": "1"})
            (root / "model.joblib").write_bytes(b"frozen artifact")
            (root / "scorer.py").write_text(
                "authority_id='NHL-MODEL-AUTHORITY-V15-2026-10-22'", encoding="utf-8")
            result = audit.audit(*(root / name for name in (
                "paired.json", "metrics.json", "contracts.json", "manifest.json",
                "results.csv", "model.joblib", "scorer.py")))
            self.assertEqual(result["disposition"], "RECOVERED_PROSPECTIVE_RESEARCH_ONLY; NO_PROMOTION_OR_STAKES")
            self.assertTrue(result["governance"]["all_bootstrap_intervals_include_zero"])
            self.assertTrue(result["governance"]["all_contract_stakes_zero"])
            self.assertTrue(result["governance"]["v15_authority_id_present_in_source"])
            self.assertFalse(result["governance"]["production_promotion"])

    def test_nonzero_stake_or_missing_official_provenance_is_detected(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "paired.json").write_text(json.dumps([{
                "exploratory_game_bootstrap_95pct_brier_ci": [0.01, 0.2],
                "use": "production",
            }]), encoding="utf-8")
            (root / "metrics.json").write_text(json.dumps([{"account_dollars": "actual"}]), encoding="utf-8")
            (root / "contracts.json").write_text(json.dumps([{
                "authorized_stake_usd": 1, "game_id": "1", "model": "V15",
                "official_source_url": "unknown",
            }]), encoding="utf-8")
            (root / "manifest.json").write_text(json.dumps({"final_games": 1, "matched_model_only_contracts": 1}), encoding="utf-8")
            with (root / "results.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["game_id"]); writer.writeheader(); writer.writerow({"game_id": "1"})
            (root / "model.joblib").write_bytes(b"x")
            (root / "scorer.py").write_text("pass", encoding="utf-8")
            result = audit.audit(*(root / name for name in (
                "paired.json", "metrics.json", "contracts.json", "manifest.json",
                "results.csv", "model.joblib", "scorer.py")))
            self.assertFalse(result["governance"]["all_contract_stakes_zero"])
            self.assertFalse(result["population"]["all_official_result_urls"])
            self.assertFalse(result["governance"]["all_paired_rows_research_only"])
            self.assertFalse(result["governance"]["production_promotion"])


if __name__ == "__main__":
    unittest.main()
