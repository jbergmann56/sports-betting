"""The one shared frozen-V4 execution function and its two evidenced route profiles.

Synthetic inputs only; the real repo files are only hashed, never executed.
Run: python -m unittest tests.test_ncaabb_engine
"""
from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
import tempfile
import types
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock

from gambling.models.ncaabb import v4_engine

try:  # v4_live pulls in the scorer stack (numpy/pandas); the slim offline CI has neither
    import pandas as pd
    from gambling.models.ncaabb import v4_live
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "pandas"}:
        raise
    pd = v4_live = None
needs_model_stack = unittest.skipIf(v4_live is None, "needs numpy/pandas (not in offline CI)")

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "legacy_models" / "ncaabb_v4"
OPERATIONAL = ROOT / "gambling" / "betsheets" / "ncaabb_operational"
RAW_MODEL_SHA = "0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90"


class Hashing(unittest.TestCase):
    def test_py_is_lf_normalized_but_other_files_are_raw(self):
        with tempfile.TemporaryDirectory() as d:
            crlf, lf, blob = Path(d) / "a.py", Path(d) / "b.py", Path(d) / "m.joblib"
            crlf.write_bytes(b"x = 1\r\ny = 2\r\n")
            lf.write_bytes(b"x = 1\ny = 2\n")
            blob.write_bytes(b"a\r\nb")
            self.assertEqual(v4_engine.sha256_file(crlf), v4_engine.sha256_file(lf))
            self.assertNotEqual(v4_engine.sha256_file(crlf, raw=True), v4_engine.sha256_file(lf, raw=True))
            self.assertEqual(v4_engine.sha256_file(blob), hashlib.sha256(b"a\r\nb").hexdigest())

    def test_engine_module_is_stdlib_only(self):
        tree = ast.parse(Path(v4_engine.__file__).read_text(encoding="utf-8"))
        names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.level == 0}
        self.assertLessEqual(names, set(sys.stdlib_module_names))


class RealFilesMatchProfiles(unittest.TestCase):
    @needs_model_stack
    def test_capture_files_match_the_capture_profile(self):
        self.assertEqual(v4_engine.sha256_file(v4_live.MODEL_PATH, raw=True), RAW_MODEL_SHA)
        v4_engine.verify(v4_live.SCORER_SCRIPT, v4_live.MODEL_PATH, v4_engine.CAPTURE_PROFILE)
        self.assertEqual(v4_live.SCORER_SCRIPT.parent, LEGACY)

    def test_profiles_share_script_and_model_but_keep_their_own_helpers(self):
        cap, res = v4_engine.CAPTURE_PROFILE, v4_engine.RESEARCH_PROFILE
        self.assertEqual((cap.scorer, cap.model), (res.scorer, res.model))
        self.assertEqual(cap.model, RAW_MODEL_SHA)
        self.assertEqual([n for n, _ in cap.helpers], [n for n, _ in res.helpers])
        for (name, a), (_, b) in zip(cap.helpers, res.helpers):
            self.assertNotEqual(a, b, name)  # the two helper libraries are intentionally different

    def test_research_profile_equals_the_phase4_pins_and_is_distinct_from_capture(self):
        pins = json.loads((OPERATIONAL / "phase4_pins.json").read_text(encoding="utf-8"))
        res = v4_engine.RESEARCH_PROFILE
        self.assertEqual(pins["run28/research_adapter/score_ncaabb_v4.py"], res.scorer)
        self.assertEqual(pins["run28/legacy_models/ncaabb_v4/NCAABB_V4_PRODUCTION_CANDIDATE.joblib"], res.model)
        for name, digest in res.helpers:
            self.assertEqual(pins["run28/research_adapter/" + name], digest)
        for name, digest in v4_engine.CAPTURE_PROFILE.helpers:  # capture never uses the research helpers
            self.assertNotIn(digest, pins.values(), name)

    @needs_model_stack
    def test_describe_records_script_model_helpers_and_render_hashes(self):
        d = v4_engine.describe(v4_live.SCORER_SCRIPT, v4_live.MODEL_PATH)
        self.assertEqual(d["model"]["sha256"], RAW_MODEL_SHA)
        self.assertEqual(d["scorer"]["sha256"], v4_engine.SCRIPT_SHA256)
        self.assertEqual(set(d["helpers"]), set(v4_engine.HELPER_NAMES))
        r = v4_engine.describe_render()
        self.assertTrue(r["renderer"]["path"].endswith("publish.py"))
        self.assertTrue(r["template"]["path"].endswith("all-sports-inline.html"))
        self.assertEqual(r["engine"]["sha256"], v4_engine.sha256_file(v4_engine.__file__))

    def test_describe_marks_a_missing_helper_as_none(self):
        with tempfile.TemporaryDirectory() as d:
            s, m = Path(d) / "s.py", Path(d) / "m.joblib"
            s.write_text("pass\n")
            m.write_bytes(b"m")
            self.assertEqual(v4_engine.describe(s, m)["helpers"], {n: None for n in v4_engine.HELPER_NAMES})


class RunV4(unittest.TestCase):
    def test_command_is_unchanged_and_runs_in_the_given_cwd(self):
        with mock.patch.object(v4_engine.subprocess, "run") as run:
            v4_engine.run_v4("in.csv", "out.csv", scorer="s.py", model="m.joblib", python_executable="py", cwd="/c")
            v4_engine.run_v4("in.csv", "out.csv", scorer="s.py", model="m.joblib")
        argv = ["s.py", "in.csv", "--model", "m.joblib", "--output", "out.csv"]
        self.assertEqual(run.call_args_list[0], mock.call(["py", *argv], check=True, cwd="/c"))
        self.assertEqual(run.call_args_list[1], mock.call([sys.executable, *argv], check=True, cwd=None))

    def test_mismatched_files_fail_closed_before_anything_runs(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(v4_engine.subprocess, "run") as run:
            s, m = Path(d) / "s.py", Path(d) / "m.joblib"
            s.write_text("pass\n")
            m.write_bytes(b"not the frozen model")
            with self.assertRaisesRegex(v4_engine.EngineError, "capture V4 files do not match"):
                v4_engine.run_v4("i", "o", scorer=s, model=m, expect=v4_engine.CAPTURE_PROFILE)
        run.assert_not_called()

    def test_scorer_failure_propagates(self):
        with mock.patch.object(v4_engine.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "x")):
            with self.assertRaises(subprocess.CalledProcessError):
                v4_engine.run_v4("i", "o", scorer="s", model="m")


class BothRoutesUseTheOneFunction(unittest.TestCase):
    @needs_model_stack
    def test_capture_route_calls_engine_with_its_profile_and_cwd(self):
        calls = []

        def fake(inputs_csv, output_csv, **kw):
            calls.append((Path(inputs_csv).name, kw))
            Path(output_csv).write_text("game_id,market\nBOVADA_E1,Spread\n", encoding="utf-8")

        with mock.patch.object(v4_engine, "run_v4", fake):
            rows = v4_live.run_score_ncaabb_v4(pd.DataFrame({"game_id": ["BOVADA_E1"]}), python_executable="py")
        self.assertEqual(rows, [{"game_id": "BOVADA_E1", "market": "Spread"}])
        name, kw = calls[0]
        self.assertEqual(name, "V4_scoring_inputs.csv")
        self.assertEqual((kw["scorer"], kw["model"], kw["python_executable"]),
                         (v4_live.SCORER_SCRIPT, v4_live.MODEL_PATH, "py"))
        self.assertIs(kw["expect"], v4_engine.CAPTURE_PROFILE)
        self.assertEqual(Path(kw["cwd"]), ROOT)

    @needs_model_stack
    def test_capture_route_rejects_a_different_model_without_running(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(v4_engine.subprocess, "run") as run:
            other = Path(d) / "other.joblib"
            other.write_bytes(b"not the frozen model")
            with self.assertRaises(v4_engine.EngineError):
                v4_live.run_score_ncaabb_v4(pd.DataFrame({"game_id": ["x"]}), model_path=other)
        run.assert_not_called()

    def test_manual_route_uses_the_same_function_object(self):
        sys.path.insert(0, str(OPERATIONAL))
        try:
            import replay_board
        finally:
            sys.path.remove(str(OPERATIONAL))
        self.assertIs(replay_board.run_v4, v4_engine.run_v4)

    def test_replay_board_imports_standalone_from_another_directory(self):
        with tempfile.TemporaryDirectory() as d:
            out = subprocess.run([sys.executable, str(OPERATIONAL / "replay_board.py"), "--help"], cwd=d,
                                 capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("--reference", out.stdout)


@needs_model_stack
class ScoredInputsCallback(unittest.TestCase):
    def test_sink_gets_the_exact_scored_frame_and_features_are_read_once(self):
        frame = pd.DataFrame({"game_id": ["BOVADA_E1"], "away_srs_pregame": [1.5]})
        built = types.SimpleNamespace(inputs=frame, exceptions=pd.DataFrame(columns=["away_team", "home_team", "game_id"]))
        sunk, scored = [], []
        with (
            mock.patch.object(v4_live, "from_capture_csv", return_value=[]),
            mock.patch.object(v4_live, "load_schedule", return_value="sched") as load,
            mock.patch.object(v4_live, "build_feature_rows", return_value=built) as build,
            mock.patch.object(v4_live, "run_score_ncaabb_v4", side_effect=lambda f, *a: scored.append(f) or []),
            mock.patch.object(v4_live, "adapt", return_value=["scores"]),
        ):
            quotes, scores = v4_live.score_live_capture(
                Path("q.csv"), Path("c.csv"), Path("p.csv"), date(2026, 12, 23),
                datetime(2026, 12, 23, 21, tzinfo=timezone.utc), 2027, 2026, inputs_sink=sunk.append)
        self.assertEqual(scores, ["scores"])
        self.assertIs(sunk[0], frame)
        self.assertIs(scored[0], frame)  # the sink saw exactly what the scorer was given
        self.assertEqual((load.call_count, build.call_count), (2, 1))  # current + prior schedule, once each

    def test_no_sink_keeps_the_original_behavior(self):
        built = types.SimpleNamespace(inputs=pd.DataFrame(), exceptions=pd.DataFrame(columns=["away_team", "home_team", "game_id"]))
        with (
            mock.patch.object(v4_live, "from_capture_csv", return_value=[]),
            mock.patch.object(v4_live, "load_schedule", return_value="s"),
            mock.patch.object(v4_live, "build_feature_rows", return_value=built),
            mock.patch.object(v4_live, "adapt", return_value=[]),
        ):
            _, scores = v4_live.score_live_capture(
                Path("q.csv"), Path("c.csv"), Path("p.csv"), date(2026, 12, 23),
                datetime(2026, 12, 23, 21, tzinfo=timezone.utc), 2027, 2026)
        self.assertEqual(scores, [])
        self.assertFalse(hasattr(v4_live, "feature_inputs_for_capture"))


if __name__ == "__main__":
    unittest.main()
