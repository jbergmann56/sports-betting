"""NCAABB master_betsheet_pos_ev (item C scoped-down first cut, 2026-12-24).

Covers: the column mapping/positive-EV filter in isolation (no scoring, no pandas
needed), and the pipeline wiring (master sheet + features.csv written alongside the
existing betsheet, features.csv failures never blocking the run).
"""
from __future__ import annotations

import csv
import importlib.util
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from gambling.betsheets.ncaabb import master_sheet as ms

ROW = dict(
    sport="NCAABB", event_id="CLIX0000", start_time_utc="2026-12-30T23:00:00+00:00",
    start_time_ct="2026-12-30 05:00 PM CT", away="St. Johns", home="Providence", market="Moneyline",
    side="Away", selection="St. Johns", line="", american_odds="-150.0", break_even="0.6",
    bookmaker="Bovada", quote_status="OFFERED_PREGAME", model_release_id="NCAABB_V4_PROD_THROUGH2025",
    release_role="", release_wager_authorized="", recorded_role="CHAMPION", original_tier="Lean",
    ev_basis="UNCONDITIONAL", p_win="0.6", p_loss="0.4", p_push="0.0", ev="0.005", full_kelly="0.007",
    adjusted_kelly="0.006", adjusted_kelly_method="V4_EVIDENCE_FACTOR_HEURISTIC", status="QUALIFIED_NOT_WAGER_AUTHORIZED",
    new_vs_previous="NO_PREVIOUS_SHEET",
)
NOT_POSITIVE = {**ROW, "event_id": "CLIX0001", "ev": "0.0", "new_vs_previous": "NEW"}
FEATURE_ROW = dict(
    game_id="BOVADA_CLIX0000", away_srs_pregame="22.85", home_srs_pregame="11.47", away_osrs_pregame="13.77",
    home_osrs_pregame="5.34", away_def_allowance_pregame="-9.08", home_def_allowance_pregame="-6.12",
    d1_vs_d1="True", season_week="9", rating_asof_date="2026-12-30", tip_time_source="bovada_paste",
)


class _FakeFrame:
    """Stands in for the scorer's feature DataFrame (the pipeline only copies and saves it)."""

    def __init__(self, fail=None):
        self.fail = fail

    def copy(self):
        return self

    def to_csv(self, path, index=False):
        if self.fail:
            raise self.fail
        Path(path).write_text(
            ",".join(FEATURE_ROW) + "\n" + ",".join(FEATURE_ROW.values()) + "\n", encoding="utf-8")


def _fake_sheet(frame, calls=None):
    """A build_live_sheet that reports its scored feature frame through the sink, as the real one does."""
    def fake_sheet(slate_csv, cur, prior, slate_date, check_utc, *rest):
        if calls is not None:
            calls.append(rest)
        if frame is not None:
            rest[-1](frame)
        return [dict(event_id="CLIX0000", quote_as_of_utc="2026-12-23T21:49:54+00:00", status="BLOCKED", ev="0")]
    return fake_sheet


class Positive(unittest.TestCase):
    def test_filters_to_ev_greater_than_zero(self):
        self.assertEqual(ms.positive([ROW, NOT_POSITIVE]), [ROW])


class Qualification(unittest.TestCase):
    def test_recorded_champion_row_is_not_called_a_challenger(self):
        # ROW is a recorded CHAMPION with status QUALIFIED_NOT_WAGER_AUTHORIZED: the status is shown as recorded.
        self.assertEqual(ms.qualification(ROW), "Qualified, not wager-authorized")

    def test_production_needs_status_champion_and_flag_together(self):
        full = {**ROW, "status": "PRODUCTION_QUALIFIED", "release_wager_authorized": "True"}
        self.assertEqual(ms.qualification(full), "Production-qualified")
        self.assertEqual(ms.qualification({**full, "release_role": "CHAMPION"}), "Production-qualified")
        for missing in ({"release_wager_authorized": "False"}, {"release_wager_authorized": ""},
                        {"recorded_role": "CHALLENGER"}, {"recorded_role": ""}, {"release_role": "SHADOW"}):
            self.assertNotEqual(ms.qualification({**full, **missing}), "Production-qualified", missing)

    def test_true_flag_alone_never_promotes_any_other_status(self):
        for status in ("QUALIFIED_NOT_WAGER_AUTHORIZED", "LEAN", "PASS", "RESEARCH_POSITIVE_EV", "RESEARCH_ONLY",
                       "EVALUATED_NO_ACTION", "NOT_EVALUATED_BY_MODEL", "", "SOMETHING_NEW"):
            got = ms.qualification({**ROW, "status": status, "release_wager_authorized": "True"})
            self.assertNotEqual(got, "Production-qualified", status)

    def test_each_status_is_its_own_recorded_qualification_role_untouched(self):
        for status, text in (("LEAN", "Lean"), ("PASS", "Pass"), ("RESEARCH_POSITIVE_EV", "Research positive EV"),
                             ("EVALUATED_NO_ACTION", "Evaluated, no action")):
            for role in ("CHAMPION", "CHALLENGER", "SHADOW"):
                got = ms.qualification({**ROW, "status": status, "recorded_role": role})
                self.assertTrue(got.startswith(text), (status, role, got))
                self.assertNotIn("Challenger", got)  # a champion is never relabelled by the qualification text

    def test_research_only_v4_or_v5_is_research_not_blocked_even_with_unverified_quote(self):
        for release in ("NCAABB_V4_PROD_THROUGH2025", "NCAABB_V5_PROSPECTIVE_FREEZE_2026"):
            row = {**ROW, "status": "RESEARCH_ONLY", "model_release_id": release, "model_status": "CONDITIONAL_SCORED",
                   "quote_status": "UNVERIFIED_PASTED", "release_wager_authorized": False}
            self.assertEqual(ms.qualification(row), "Research only (no authorization)", release)

    def test_research_only_without_an_actual_score_is_still_blocked(self):
        for model_status in ("BLOCKED", "UNSCORED"):
            self.assertEqual(ms.qualification({**ROW, "status": "RESEARCH_ONLY", "model_status": model_status}),
                             "Blocked/unverified (not wager-authorized)")

    def test_role_and_status_stay_in_separate_fields(self):
        row = ms.build([{**ROW, "release_role": "SHADOW"}])[0]
        self.assertEqual((row["Model Role"], row["Qualification"]), ("SHADOW", "Qualified, not wager-authorized"))


class Build(unittest.TestCase):
    def test_unavailable_columns_are_dash_not_fabricated(self):
        row = ms.build([ROW])[0]
        for col in ("External baseline EV (T-Rank)", "Actual Cash P&L", "Cash P&L per Bet",
                    "Historical Bet Count", "P&L Current To", "Bet Status",
                    "Look-back Cash P&L (research)", "Look-back Cash P&L per Bet (research)",
                    "Look-back Bet Count (research)"):
            self.assertEqual(row[col], ms.DASH, col)

    def test_signal_status_passed_through_from_row(self):
        row = ms.build([ROW])[0]
        self.assertEqual(row["Signal Status"], "NO_PREVIOUS_SHEET")

    def test_zero_ev_row_excluded(self):
        self.assertEqual(ms.build([ROW, NOT_POSITIVE]), ms.build([ROW]))

    def test_features_joined_by_event_id_with_bovada_prefix_stripped(self):
        row = ms.build([ROW], {"CLIX0000": FEATURE_ROW})[0]
        self.assertEqual(row["Away SRS"], 22.85)
        self.assertEqual(row["Home Def Allowance"], -6.12)
        self.assertEqual(row["D1 vs D1"], "True")
        self.assertEqual(row["Season Week"], "9")
        self.assertEqual(row["Tip Time Source"], "bovada_paste")

    def test_missing_feature_row_is_dash_not_an_error(self):
        row = ms.build([ROW], {})[0]
        self.assertEqual(row["Away SRS"], ms.DASH)

    def test_probability_columns_derived_from_p_win_and_p_push(self):
        row = ms.build([ROW])[0]
        self.assertAlmostEqual(row["P(win)"], 0.6)
        self.assertAlmostEqual(row["P(loss)"], 0.4)


class FeaturesByEvent(unittest.TestCase):
    def test_missing_file_returns_empty_dict(self):
        self.assertEqual(ms._features_by_event(None), {})
        self.assertEqual(ms._features_by_event(Path("/no/such/file.csv")), {})

    def test_reads_and_strips_bovada_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "features.csv"
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(FEATURE_ROW))
                w.writeheader()
                w.writerow(FEATURE_ROW)
            by_event = ms._features_by_event(path)
        self.assertIn("CLIX0000", by_event)


class Write(unittest.TestCase):
    def test_writes_csv_xlsx_and_notes_without_fabricating_cash(self):
        with tempfile.TemporaryDirectory() as d:
            run_dir = Path(d)
            result = ms.write(run_dir, [ROW, NOT_POSITIVE], run_id="TEST")
            self.assertEqual(result["rows"], 1)
            self.assertTrue((run_dir / "master_betsheet_pos_ev.csv").is_file())
            notes = json.loads((run_dir / "master_betsheet_notes.json").read_text())
            self.assertIn("Actual Cash P&L", notes["unavailable_columns"])
            self.assertNotIn("Signal Status", notes["unavailable_columns"])


@unittest.skipUnless(importlib.util.find_spec("pandas") and importlib.util.find_spec("numpy"),
                     "gambling.pipeline.ncaabb imports the V4 scorer stack (numpy/pandas); absent in offline CI")
class PipelineWiring(unittest.TestCase):
    """run_ncaabb_daily also writes master_betsheet_pos_ev.csv, and a features.csv join
    failure (e.g. unreachable schedule) degrades to a dash sheet rather than blocking
    the run -- features.csv is enrichment only, never part of the scored contract."""

    def _capture(self, d: Path) -> Path:
        path = d / "quotes.csv"
        fields = ["sport", "event_id", "start_utc", "description", "market", "side", "selection", "line",
                  "odds_american", "price_id", "snapshot_as_of_utc", "quote_status"]
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerow(dict(sport="NCAABB", event_id="E1", start_utc="2026-12-23T23:00:00+00:00",
                            description="Alpha @ Beta", market="Moneyline", side="Away", selection="Alpha",
                            line="", odds_american="-150", price_id="E1_Moneyline_Away",
                            snapshot_as_of_utc="2026-12-23T21:49:54+00:00", quote_status="OFFERED_PREGAME"))
        return path

    def test_features_join_failure_does_not_block_the_run(self):
        from gambling.pipeline import ncaabb

        fake_sheet = _fake_sheet(_FakeFrame(fail=RuntimeError("disk full")))

        started = datetime(2026, 12, 24, 1, 26, 37, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ncaabb, "build_live_sheet", fake_sheet):
            m = ncaabb.run_ncaabb_daily("2026-12-23", self._capture(Path(d)), Path(d), None,
                                        current_schedule_path=Path("c.csv"), prior_schedule_path=Path("p.csv"),
                                        now=started)
            manifest = json.loads((Path(m["run_dir"]) / "manifest.json").read_text())
            self.assertTrue((Path(m["run_dir"]) / "master_betsheet_pos_ev.csv").is_file())
            self.assertTrue((Path(m["run_dir"]) / "run_archive.json").is_file())
        self.assertEqual(manifest["outputs"]["master_betsheet_pos_ev"]["features_join_error"], "disk full")
        self.assertIn("master_betsheet_pos_ev (item C) is a scoped-down first cut", "\n".join(manifest["known_gaps"]))
        self.assertIn("archive_sha256", m)
        self.assertEqual(len(m["archive_sha256"]), 64)  # a hex sha256, confirming run_archive.seal() actually ran

    def _run(self, fake_sheet):
        from gambling.pipeline import ncaabb
        started = datetime(2026, 12, 24, 1, 26, 37, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ncaabb, "build_live_sheet", fake_sheet):
            m = ncaabb.run_ncaabb_daily("2026-12-23", self._capture(Path(d)), Path(d), None,
                                        current_schedule_path=Path("c.csv"), prior_schedule_path=Path("p.csv"),
                                        now=started)
            run_dir = Path(m["run_dir"])
            manifest = json.loads((run_dir / "manifest.json").read_text())
            features = run_dir / "inputs" / "features.csv"
            return manifest, features.read_text() if features.is_file() else None

    def test_scored_inputs_are_persisted_from_the_callback_without_a_second_read(self):
        from gambling.pipeline import ncaabb
        self.assertFalse(hasattr(ncaabb, "feature_inputs_for_capture"))
        calls = []
        manifest, features = self._run(_fake_sheet(_FakeFrame(), calls))
        self.assertIn("BOVADA_CLIX0000", features)
        self.assertEqual(len(calls), 1)
        self.assertTrue(callable(calls[0][-1]))
        self.assertIsNone(manifest["outputs"]["master_betsheet_pos_ev"].get("features_join_error"))
        self.assertEqual(len(manifest["inputs"]["features_csv_sha256"]), 64)

    def test_missing_callback_is_an_explicit_dash_state_not_a_recompute(self):
        manifest, features = self._run(_fake_sheet(None))
        self.assertIsNone(features)
        self.assertEqual(manifest["outputs"]["master_betsheet_pos_ev"]["features_join_error"],
                         "scoring did not report its feature inputs")
        self.assertIsNone(manifest["inputs"]["features_csv_sha256"])

    def test_manifest_records_selected_engine_model_helpers_and_shared_renderer(self):
        engine = self._run(_fake_sheet(_FakeFrame()))[0]["inputs"]["engine"]
        self.assertEqual(engine["profile"], "capture")
        self.assertEqual(engine["model"]["sha256"], "0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90")
        for entry in (engine["scorer"], *engine["helpers"].values(), engine["renderer"], engine["template"],
                      engine["engine"]):
            self.assertEqual(len(entry["sha256"]), 64)

    def test_archive_seal_is_the_last_file_written_and_matches_on_disk(self):
        """run_archive.seal() must run after every other file (manifest included) is on disk, and the
        returned archive_sha256 must be the SHA-256 of the run_archive.json it wrote (gambling.pipeline.
        run_archive, same shared module NBA/NFL/NCAAFB use)."""
        from gambling.pipeline import ncaabb, run_archive
        import hashlib

        fake_sheet = _fake_sheet(_FakeFrame(fail=RuntimeError("disk full")))

        started = datetime(2026, 12, 24, 1, 26, 37, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ncaabb, "build_live_sheet", fake_sheet):
            m = ncaabb.run_ncaabb_daily("2026-12-23", self._capture(Path(d)), Path(d), None,
                                        current_schedule_path=Path("c.csv"), prior_schedule_path=Path("p.csv"),
                                        now=started)
            run_dir = Path(m["run_dir"])
            archive_index = run_dir / run_archive.ARCHIVE_INDEX
            self.assertTrue(archive_index.is_file())
            on_disk_sha = hashlib.sha256(archive_index.read_bytes()).hexdigest()
            self.assertEqual(m["archive_sha256"], on_disk_sha)
            verdict = run_archive.verify(run_dir)
            self.assertEqual(verdict["status"], "INTACT")

    def test_archive_verify_cli_subcommand_already_works_for_ncaabb(self):
        """`python -m gambling archive verify <run_dir>` is sport-agnostic (gambling.cli.cmd_archive calls
        run_archive.verify() directly, with no per-sport branch) -- confirm it recognizes an NCAABB-sealed
        run folder as INTACT with no NCAABB-specific CLI wiring needed."""
        import subprocess
        import sys
        from gambling.pipeline import ncaabb

        fake_sheet = _fake_sheet(_FakeFrame(fail=RuntimeError("disk full")))

        started = datetime(2026, 12, 24, 1, 26, 37, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ncaabb, "build_live_sheet", fake_sheet):
            m = ncaabb.run_ncaabb_daily("2026-12-23", self._capture(Path(d)), Path(d), None,
                                        current_schedule_path=Path("c.csv"), prior_schedule_path=Path("p.csv"),
                                        now=started)
            out = subprocess.run([sys.executable, "-m", "gambling", "archive", "verify", m["run_dir"]],
                                 capture_output=True, text=True, cwd=str(Path(__file__).resolve().parents[1]))
            self.assertEqual(out.returncode, 0, out.stderr)
            report = json.loads(out.stdout)
            self.assertEqual(report["status"], "INTACT")


if __name__ == "__main__":
    unittest.main()
