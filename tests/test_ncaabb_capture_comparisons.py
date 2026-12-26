"""Optional NCAABB capture comparison inputs (V5 shadow scores, T-Rank moneyline benchmark).

Synthetic, offline, stdlib only. Run: python -m unittest tests.test_ncaabb_capture_comparisons
"""
from __future__ import annotations

import copy
import csv
import hashlib
import importlib.util
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from gambling.betsheets.ncaabb import capture_comparisons as cc
from gambling.betsheets.ncaabb.capture_comparisons import ComparisonError, apply_comparisons, load_bundle
from gambling.cli import build_parser

START, QUOTE = "2026-12-23T23:00:00+00:00", "2026-12-23T21:49:54+00:00"
CAPTURE_SHA = "c" * 64
MODEL_SHA = "59e68d1af7a74378dcda6a132ca7362d1119e6373a5352993ff1c01b2f16d7e2"
RELEASE = "NCAABB_V5_PROSPECTIVE_SHADOW"
HAS_DEPS = all(importlib.util.find_spec(m) is not None for m in ("numpy", "pandas", "scipy", "openpyxl"))


def _row(market, side, line, odds, event="E1"):
    return dict(sport="NCAABB", quote_status="OFFERED_PREGAME", event_id=event, start_time_utc=START, market=market, side=side, line=line,
                american_odds=odds, quote_id=f"BOVADA:{event}_{market}_{side}", quote_as_of_utc=QUOTE,
                model_release_id="NCAABB_V4_PROD_THROUGH2025", release_role="CHAMPION", status="LEAN", ev=0.01)


def rows():
    return [_row("Moneyline", "Away", None, -150.0), _row("Moneyline", "Home", None, 130.0),
            _row("Spread", "Away", -3.0, -110.0), _row("Spread", "Home", 3.0, -110.0),
            _row("Total", "Over", 140.5, -110.0)]


def _rec(row, **extra):
    base = {k: row[k] for k in ("quote_id", "event_id", "market", "side", "line", "american_odds",
                                "start_time_utc", "quote_as_of_utc")}
    return {**base, **extra}


def v5_section(board, **kw):
    spread = board[2]
    rec = _rec(spread, data_cutoff_utc="2026-12-23T21:30:00+00:00", probability=0.55, tier="Lean",
               ev=0.04, full_kelly=0.03)
    return {"release_id": RELEASE, "model_sha256": MODEL_SHA, "snapshot_id": "snap1", "records": [rec], **kw}


def trank_section(board, **kw):
    recs = [_rec(board[0], forecast_as_of_utc="2026-12-23T21:30:00+00:00", probability=0.58),
            _rec(board[1], forecast_as_of_utc="2026-12-23T21:30:00+00:00", probability=0.42)]
    return {"source_name": "T-Rank", "source_url": "https://barttorvik.com/trank", "source_sha256": "b" * 64,
            "retrieved_utc": "2026-12-23T21:40:00+00:00", "records": recs, **kw}


def bundle_data(board):
    return {"schema": cc.SCHEMA, "slate_date": "2026-12-23", "capture_quotes_sha256": CAPTURE_SHA,
            "v5_shadow": v5_section(board), "trank": trank_section(board)}


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.board = rows()

    def write(self, data, name="bundle.json"):
        path = self.dir / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path, hashlib.sha256(path.read_bytes()).hexdigest()

    def load(self, data, **kw):
        path, digest = self.write(data)
        return load_bundle(path, kw.get("pin", digest), kw.get("capture", CAPTURE_SHA), kw.get("slate", "2026-12-23"))

    def apply(self, data=None, board=None):
        board = self.board if board is None else board
        return apply_comparisons(board, self.load(data if data is not None else bundle_data(self.board)))

    def assertBlocked(self, data, text=None):
        before = copy.deepcopy(self.board)
        with self.assertRaises(ComparisonError) as ctx:
            self.apply(data)
        self.assertEqual(self.board, before, "a blocked bundle must not touch any row")
        if text:
            self.assertIn(text, str(ctx.exception))


class Attach(Base):
    def test_attaches_research_fields_and_keeps_v4_untouched(self):
        original = copy.deepcopy(self.board)
        info = self.apply()
        spread_away = self.board[2]
        self.assertEqual(spread_away["v5_shadow_status"], "AVAILABLE_RESEARCH_ONLY")
        self.assertEqual((spread_away["v5_shadow_probability"], spread_away["v5_shadow_tier"]), (0.55, "Lean"))
        self.assertEqual((spread_away["v5_shadow_ev"], spread_away["v5_shadow_full_kelly"]), (0.04, 0.03))
        self.assertEqual(spread_away["v5_shadow_model_sha256"], MODEL_SHA)
        # T-Rank: moneyline only, EV = p*(dec-1)-(1-p) at the captured price
        self.assertAlmostEqual(self.board[0]["external_ev"], 0.58 * (100 / 150) - 0.42)
        self.assertAlmostEqual(self.board[1]["external_ev"], 0.42 * 1.30 - 0.58)
        for i, r in enumerate(self.board):                  # V4 fields byte-identical
            for k, v in original[i].items():
                self.assertEqual(r[k], v, k)
        self.assertEqual(info["bundle_sha256"], hashlib.sha256((self.dir / "bundle.json").read_bytes()).hexdigest())
        self.assertTrue(info["research_only"])
        self.assertEqual((info["v5_shadow"]["records"], info["trank"]["records"]), (1, 2))
        self.assertEqual(info["v5_shadow"]["rows_unavailable"], 4)

    def test_missing_records_stay_unavailable_not_pass_or_half(self):
        self.apply()
        spread_home, total = self.board[3], self.board[4]
        self.assertEqual(spread_home["v5_shadow_status"], "UNAVAILABLE")
        self.assertNotIn("v5_shadow_probability", spread_home)
        self.assertNotIn("v5_shadow_tier", total)
        self.assertNotIn("trank_forecast_status", spread_home)       # T-Rank is moneyline only
        self.assertNotIn("external_ev", total)

    def test_trank_only_bundle_leaves_v5_fields_absent(self):
        data = bundle_data(self.board)
        del data["v5_shadow"]
        self.apply(data)
        self.assertTrue(all("v5_shadow_status" not in r for r in self.board))
        self.assertIn("external_ev", self.board[0])

    def test_unrequested_moneyline_without_trank_record_is_unavailable(self):
        data = bundle_data(self.board)
        data["trank"]["records"] = data["trank"]["records"][:1]
        self.apply(data)
        self.assertEqual(self.board[1]["trank_forecast_status"], "UNAVAILABLE")
        self.assertNotIn("external_ev", self.board[1])


class Pinning(Base):
    def test_wrong_pin_blocks(self):
        data = bundle_data(self.board)
        with self.assertRaises(ComparisonError) as ctx:
            self.load(data, pin="0" * 64)
        self.assertIn("operator-pinned", str(ctx.exception))

    def test_malformed_pin_blocks(self):
        for bad in ("", "abc", "g" * 64, None):
            with self.assertRaises(ComparisonError):
                self.load(bundle_data(self.board), pin=bad)

    def test_pin_is_case_insensitive_hex(self):
        path, digest = self.write(bundle_data(self.board))
        self.assertEqual(load_bundle(path, digest.upper(), CAPTURE_SHA, "2026-12-23").sha256, digest)

    def test_capture_hash_linkage(self):
        with self.assertRaises(ComparisonError) as ctx:
            self.load(bundle_data(self.board), capture="d" * 64)
        self.assertIn("capture_quotes_sha256", str(ctx.exception))

    def test_slate_mismatch(self):
        with self.assertRaises(ComparisonError):
            self.load(bundle_data(self.board), slate="2026-12-24")

    def test_schema_keys_and_json_strictness(self):
        for mutate in (lambda d: d.update(schema="other/1"), lambda d: d.update(extra=1),
                       lambda d: (d.pop("v5_shadow"), d.pop("trank"))):
            data = bundle_data(self.board)
            mutate(data)
            with self.assertRaises(ComparisonError):
                self.load(data)
        for text in ('{"schema": "x", "schema": "y"}', "not json", '{"a": NaN}'):
            path = self.dir / "raw.json"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(ComparisonError):
                load_bundle(path, hashlib.sha256(path.read_bytes()).hexdigest(), CAPTURE_SHA, "2026-12-23")

    def test_missing_file(self):
        with self.assertRaises(ComparisonError):
            load_bundle(self.dir / "nope.json", "0" * 64, CAPTURE_SHA, "2026-12-23")


class Identity(Base):
    def edit(self, section, mutate, idx=0):
        data = bundle_data(self.board)
        mutate(data[section]["records"][idx])
        return data

    def test_exact_side_line_price_event_time_required(self):
        cases = [("v5_shadow", "side", "Home"), ("v5_shadow", "line", -3.5), ("v5_shadow", "american_odds", -115),
                 ("v5_shadow", "event_id", "E2"), ("v5_shadow", "market", "Total"),
                 ("v5_shadow", "quote_as_of_utc", "2026-12-23T21:49:55+00:00"),
                 ("v5_shadow", "start_time_utc", "2026-12-23T23:05:00+00:00"),
                 ("trank", "american_odds", -140), ("trank", "side", "Home"), ("trank", "line", -1.5)]
        for section, key, value in cases:
            with self.subTest(section=section, key=key):
                self.assertBlocked(self.edit(section, lambda r, k=key, v=value: r.__setitem__(k, v)))

    def test_equivalent_utc_offset_is_not_a_conflict(self):
        data = self.edit("v5_shadow", lambda r: r.update(quote_as_of_utc="2026-12-23T15:49:54-06:00"))
        self.apply(data)

    def test_unknown_quote_and_duplicate_record(self):
        self.assertBlocked(self.edit("v5_shadow", lambda r: r.update(quote_id="BOVADA:NOPE")), "not on the captured board")
        data = bundle_data(self.board)
        data["v5_shadow"]["records"].append(copy.deepcopy(data["v5_shadow"]["records"][0]))
        self.assertBlocked(data, "duplicate record")

    def test_captured_row_without_a_price_conflicts(self):
        self.board[2]["american_odds"] = None
        self.assertBlocked(bundle_data(self.board))

    def test_unknown_or_missing_record_keys(self):
        self.assertBlocked(self.edit("v5_shadow", lambda r: r.update(shadow_p=0.5)), "unknown keys")
        self.assertBlocked(self.edit("v5_shadow", lambda r: r.pop("tier")), "missing keys")


class Timestamps(Base):
    def test_not_pregame(self):
        for start in ("2026-12-23T21:49:54+00:00", "2026-12-23T21:00:00+00:00"):
            board = rows()
            for r in board:
                r["start_time_utc"] = start
            data = bundle_data(board)
            with self.assertRaises(ComparisonError):
                apply_comparisons(board, self.load(data))

    def test_v5_cutoff_after_quote(self):
        data = bundle_data(self.board)
        data["v5_shadow"]["records"][0]["data_cutoff_utc"] = "2026-12-23T21:50:00+00:00"
        self.assertBlocked(data, "data_cutoff_utc")

    def test_v5_cutoff_equal_to_quote_is_allowed(self):
        data = bundle_data(self.board)
        data["v5_shadow"]["records"][0]["data_cutoff_utc"] = QUOTE
        self.apply(data)

    def test_trank_retrieved_after_quote_or_forecast_after_retrieval(self):
        data = bundle_data(self.board)
        data["trank"]["retrieved_utc"] = "2026-12-23T21:50:00+00:00"
        self.assertBlocked(data, "retrieved_utc")
        data = bundle_data(self.board)
        data["trank"]["records"][0]["forecast_as_of_utc"] = "2026-12-23T21:41:00+00:00"
        self.assertBlocked(data, "forecast_as_of_utc")

    def test_naive_or_garbage_timestamps(self):
        for value in ("2026-12-23T21:00:00", "yesterday", None):
            data = bundle_data(self.board)
            data["v5_shadow"]["records"][0]["data_cutoff_utc"] = value
            self.assertBlocked(data)


class Probabilities(Base):
    def test_invalid_probabilities_block(self):
        for bad in (-0.01, 1.01, "nan", float("inf"), True, None, "high"):
            for section in ("v5_shadow", "trank"):
                with self.subTest(section=section, bad=bad):
                    data = bundle_data(self.board)
                    data[section]["records"][0]["probability"] = bad
                    path = self.dir / "b.json"
                    path.write_text(json.dumps(data, allow_nan=True), encoding="utf-8")
                    before = copy.deepcopy(self.board)
                    with self.assertRaises(ComparisonError):
                        apply_comparisons(self.board, load_bundle(
                            path, hashlib.sha256(path.read_bytes()).hexdigest(), CAPTURE_SHA, "2026-12-23"))
                    self.assertEqual(self.board, before)

    def test_boundary_probabilities_allowed(self):
        data = bundle_data(self.board)
        data["v5_shadow"]["records"][0]["probability"] = 1
        self.apply(data)

    def test_trank_pair_must_sum_to_one(self):
        data = bundle_data(self.board)
        data["trank"]["records"][1]["probability"] = 0.45
        self.assertBlocked(data, "sum to 1")

    def test_v5_tier_must_be_original_lean_or_pass(self):
        data = bundle_data(self.board)
        data["v5_shadow"]["records"][0]["tier"] = "Bet"
        self.assertBlocked(data, "tier")


class Identity2(Base):
    def test_model_identity_pinned(self):
        for key, value in (("release_id", "NCAABB_V4_PROD_THROUGH2025"), ("model_sha256", "xyz"),
                           ("snapshot_id", "")):
            data = bundle_data(self.board)
            data["v5_shadow"][key] = value
            self.assertBlocked(data)

    def test_trank_is_moneyline_only_and_separate(self):
        data = bundle_data(self.board)
        spread = _rec(self.board[2], forecast_as_of_utc="2026-12-23T21:30:00+00:00", probability=0.5)
        data["trank"]["records"] = [spread]
        self.assertBlocked(data, "moneyline-only")

    def test_trank_source_identity(self):
        for key, value in (("source_name", "Other"), ("source_url", ""), ("source_sha256", "short")):
            data = bundle_data(self.board)
            data["trank"][key] = value
            self.assertBlocked(data)

    def test_existing_external_ev_conflicts(self):
        self.board[0]["external_ev"] = 0.02
        self.assertBlocked(bundle_data(self.board), "external_ev")

    def test_all_or_nothing_across_sections(self):
        data = bundle_data(self.board)
        data["trank"]["records"][0]["american_odds"] = -999        # V5 section is valid, T-Rank is not
        self.assertBlocked(data)
        self.assertNotIn("v5_shadow_status", self.board[2])


class Cli(unittest.TestCase):
    def test_module_imports_without_third_party_libraries(self):
        import subprocess
        import sys
        code = ("import sys\nfor m in ('pandas', 'numpy', 'scipy', 'openpyxl'): sys.modules[m] = None\n"
                "import gambling.betsheets.ncaabb.capture_comparisons as c; print(c.SCHEMA)")
        out = subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parents[1],
                             capture_output=True, text=True)
        self.assertEqual((out.returncode, out.stdout.strip()), (0, cc.SCHEMA), out.stderr)

    def test_flags_parse_and_default_off(self):
        a = build_parser().parse_args(["daily", "NCAABB", "--date", "2026-12-23"])
        self.assertIsNone(a.ncaabb_comparisons)
        self.assertIsNone(a.ncaabb_comparisons_sha256)
        a = build_parser().parse_args(["daily", "NCAABB", "--date", "2026-12-23", "--ncaabb-comparisons", "b.json",
                                       "--ncaabb-comparisons-sha256", "0" * 64])
        self.assertEqual((a.ncaabb_comparisons, a.ncaabb_comparisons_sha256), ("b.json", "0" * 64))

    def test_other_sports_and_manual_route_reject_the_flags(self):
        from gambling.cli import _ncaabb_route
        from gambling.pipeline.common import PipelineError
        p = build_parser()
        with self.assertRaises(PipelineError):
            _ncaabb_route(p.parse_args(["daily", "NHL", "--date", "2026-12-23", "--ncaabb-comparisons", "b.json"]))
        manual = ["daily", "NCAABB", "--date", "2026-12-23", "--board", "b.csv", "--ncaabb-sources", "s",
                  "--ncaabb-mode", "archive", "--as-of", "2026-12-23T12:00:00Z", "--ncaabb-root", "r",
                  "--ncaabb-history", "h.json", "--ncaabb-out", "o"]
        self.assertTrue(_ncaabb_route(p.parse_args(manual)))
        with self.assertRaises(PipelineError):
            _ncaabb_route(p.parse_args(manual + ["--ncaabb-comparisons-sha256", "0" * 64]))
        self.assertFalse(_ncaabb_route(p.parse_args(
            ["daily", "NCAABB", "--date", "2026-12-23", "--ncaabb-comparisons", "b.json"])))


@unittest.skipUnless(HAS_DEPS, "numpy, pandas, scipy and openpyxl required")
class Pipeline(unittest.TestCase):
    FIELDS = ["sport", "event_id", "start_utc", "description", "market", "side", "selection", "line",
              "odds_american", "price_id", "snapshot_as_of_utc", "quote_status"]

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.capture = self.dir / "quotes.csv"
        with open(self.capture, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=self.FIELDS, lineterminator="\n")
            w.writeheader()
            for r in rows():
                w.writerow(dict(sport="NCAABB", event_id=r["event_id"], start_utc=START, description="A @ B",
                                market=r["market"], side=r["side"], selection=r["side"],
                                line="" if r["line"] is None else r["line"], odds_american=r["american_odds"],
                                price_id=r["quote_id"], snapshot_as_of_utc=QUOTE, quote_status="OFFERED_PREGAME"))
        self.capture_sha = hashlib.sha256(self.capture.read_bytes()).hexdigest()

    def run_daily(self, data=None, pin=None, with_path=True, **kw):
        from gambling.pipeline import ncaabb
        started = datetime(2026, 12, 24, 1, 26, 37, tzinfo=timezone.utc)
        args = {}
        if data is not None:
            data = dict(data, capture_quotes_sha256=self.capture_sha)
            path = self.dir / "bundle.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            args = dict(comparisons_path=path if with_path else None,
                        comparisons_sha256=pin or hashlib.sha256(path.read_bytes()).hexdigest())
        with mock.patch.object(ncaabb, "build_live_sheet", lambda *a, **k: rows()):
            m = ncaabb.run_ncaabb_daily("2026-12-23", self.capture, self.dir, None, current_schedule_path=Path("c.csv"),
                                        prior_schedule_path=Path("p.csv"), now=started, **args, **kw)
        run_dir = Path(m["run_dir"])
        ledger = json.loads((run_dir / "ledger.json").read_text())["rows"]
        return m, json.loads((run_dir / "manifest.json").read_text()), ledger

    def test_default_run_has_no_comparisons(self):
        m, manifest, ledger = self.run_daily()
        self.assertNotIn("comparisons", manifest)
        self.assertTrue(all("external_ev" not in r and "v5_shadow_status" not in r for r in ledger))

    def test_comparisons_recorded_in_manifest_and_ledger(self):
        _, manifest, ledger = self.run_daily(bundle_data(rows()))
        c = manifest["comparisons"]
        self.assertEqual(c["capture_quotes_sha256"], self.capture_sha)
        self.assertEqual(c["v5_shadow"]["model_sha256"], MODEL_SHA)
        self.assertEqual(c["trank"]["records"], 2)
        by_quote = {r["quote_id"]: r for r in ledger}
        self.assertEqual(by_quote["BOVADA:E1_Spread_Away"]["v5_shadow_tier"], "Lean")
        self.assertEqual(by_quote["BOVADA:E1_Spread_Away"]["comparison_bundle_sha256"], c["bundle_sha256"])
        self.assertEqual(by_quote["BOVADA:E1_Spread_Away"]["status"], "LEAN")     # V4 row untouched

    def test_wrong_pin_blocks_before_a_run_folder(self):
        from gambling.pipeline.common import PipelineError
        with self.assertRaises(PipelineError):
            self.run_daily(bundle_data(rows()), pin="0" * 64)
        self.assertFalse((self.dir / "daily").exists())

    def test_path_without_pin_blocks(self):
        from gambling.pipeline.common import PipelineError
        from gambling.pipeline import ncaabb
        with self.assertRaises(PipelineError):
            ncaabb.run_ncaabb_daily("2026-12-23", self.capture, self.dir, None, comparisons_path=self.dir / "x.json",
                                    current_schedule_path=Path("c.csv"), prior_schedule_path=Path("p.csv"))
        with self.assertRaises(PipelineError):
            ncaabb.run_ncaabb_daily("2026-12-23", self.capture, self.dir, None, comparisons_sha256="0" * 64,
                                    current_schedule_path=Path("c.csv"), prior_schedule_path=Path("p.csv"))

    def test_manifest_season_week_text_is_corrected(self):
        _, manifest, _ = self.run_daily()
        text = " ".join(manifest["known_gaps"])
        self.assertIn("1 + whole weeks since the current season's first scheduled game", text)
        self.assertIn("confirmed by Berg on 2026-12-23", text)
        self.assertIn("Independent feature certification is pending", text)
        self.assertNotIn("Claude-made", text)


if __name__ == "__main__":
    unittest.main()
