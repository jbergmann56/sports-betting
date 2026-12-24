"""NCAABB live daily pipeline (``python -m gambling daily NCAABB``), 2026-12-23.

The frozen V4 scorer itself is covered by the golden replay (tests/test_ncaabb_adapter.py);
these tests cover the live glue around it: capture -> board, the tip and pregame checks,
an unpriced market, the CLI entry point and the run manifest. The pipeline test replaces
the scorer with a stub, so it needs no pinned scikit-learn.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock

from gambling.cli import build_parser
from gambling.core.quotes import QuoteSide
from gambling.models.ncaabb.v4_legacy import adapt
from gambling.models.base import BLOCKED, NOT_EVALUATED_BY_MODEL, SCORED

HAS_DEPS = all(importlib.util.find_spec(m) is not None for m in ("numpy", "pandas", "scipy"))
if HAS_DEPS:  # the contracts CI job installs only openpyxl
    import pandas as pd
    from gambling.features.ncaabb_current_srs import infer_season_labels, schedule_url
    from gambling.features.ncaabb_feature_row import build_feature_rows
    from gambling.models.ncaabb.v4_live import quotes_to_board

ROOT = Path(__file__).resolve().parents[1]
CAPTURE_FIELDS = ["sport", "event_id", "start_utc", "description", "market", "side", "selection", "line",
                  "odds_american", "price_id", "snapshot_as_of_utc", "quote_status"]


def _q(event, market, side, line, odds, start="2026-12-23T23:00:00+00:00", status="OFFERED_PREGAME"):
    return QuoteSide("NCAABB", event, start, "Alpha", "Beta", market, side, side, line, odds,
                     f"BOVADA:{event}_{market}_{side}", "2026-12-23T21:49:54+00:00",
                     status if odds is not None else "NOT_OFFERED")


def _six(event="E1", ml=(-150.0, 130.0)):
    return [_q(event, "Moneyline", "Away", None, ml[0]), _q(event, "Moneyline", "Home", None, ml[1]),
            _q(event, "Spread", "Away", -3.0, -110.0), _q(event, "Spread", "Home", 3.0, -110.0),
            _q(event, "Total", "Over", 140.5, -110.0), _q(event, "Total", "Under", 140.5, -105.0)]


def _scored(market, side, quoted_odds, ev="0.05", away_spread="-3.0", total_line="140.5"):
    return dict(game_id="BOVADA_E1", market=market, selected_side=side, away_spread=away_spread,
                total_line=total_line, quoted_odds=quoted_odds, selected_probability="0.6",
                estimated_push_probability="0", tier="Pass", stake_eligible="False", health="OK",
                expected_unit_net_at_quote=ev, full_kelly=ev, final_recommended_kelly=ev)


class Cli(unittest.TestCase):
    def test_daily_accepts_ncaabb_and_its_flags(self):
        a = build_parser().parse_args(["daily", "NCAABB", "--date", "2026-12-23", "--current-schedule", "c.csv",
                                       "--prior-schedule", "p.csv", "--python", "py.exe"])
        self.assertEqual((a.sport, a.current_schedule, a.prior_schedule, a.python),
                         ("NCAABB", "c.csv", "p.csv", "py.exe"))

    def test_betsheet_package_does_not_import_pandas_path(self):
        # build_frozen_sheet is imported by the contracts job, which has no pandas.
        code = ("import sys, gambling.betsheets.ncaabb as m; "
                "print('gambling.models.ncaabb.v4_live' in sys.modules, hasattr(m, 'build_live_sheet'))")
        out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(out.stdout.split(), ["False", "True"])


class UnpricedMarket(unittest.TestCase):
    def test_unpriced_moneyline_scores_without_ev(self):
        quotes = _six(ml=(None, None))
        rows = adapt([_scored("Moneyline", "Away", "", ev="")], [q for q in quotes if q.market == "Moneyline"])
        by = {r.quote_id: r for r in rows}
        away = by["BOVADA:E1_Moneyline_Away"]
        self.assertEqual(away.status, SCORED)
        self.assertIsNone(away.legacy_ev)
        self.assertIsNone(away.adjusted_kelly)
        self.assertEqual(by["BOVADA:E1_Moneyline_Home"].status, NOT_EVALUATED_BY_MODEL)

    def test_price_present_on_one_side_only_still_raises(self):
        quotes = [q for q in _six() if q.market == "Moneyline"]
        with self.assertRaises(ValueError):
            adapt([_scored("Moneyline", "Away", "")], quotes)

    def test_unscored_event_is_blocked_with_preparer_reason(self):
        rows = adapt([], _six(), blocked=[dict(game_id="BOVADA_E1", input_status="BLOCKED: x")])
        self.assertEqual({r.status for r in rows}, {BLOCKED})
        self.assertTrue(all(r.reason == "PREPARER_BLOCKED: x" for r in rows))


def _schedule(rows):
    df = pd.DataFrame(rows)
    df["game_date"] = pd.to_datetime(df["date"], utc=True, format="mixed")
    return df


def _schedules(tip="2026-12-23T23:00:00Z"):
    team = dict(away_id=101, home_id=102, away_conference_id=5, home_conference_id=6,
                away_location="Alpha", home_location="Beta")
    prior = _schedule([dict(id=1, date="2025-12-01", status_type_name="STATUS_FINAL", away_score=70,
                            home_score=60, season=2026, **team)])
    current = _schedule([
        dict(id=10, date="2026-11-05", status_type_name="STATUS_FINAL", away_score=75, home_score=65,
             neutral_site=False, season=2027, **team),
        dict(id=11, date=tip, status_type_name="STATUS_SCHEDULED", away_score=None, home_score=None,
             neutral_site=False, season=2027, **team)])
    return current, prior


@unittest.skipUnless(HAS_DEPS, "numpy, pandas and scipy required")
class LiveFeatureRows(unittest.TestCase):
    def _build(self, board, captured):
        current, prior = _schedules()
        return build_feature_rows(board, current, prior, date(2026, 12, 23), captured, 2027, 2026)

    def test_quotes_to_board_groups_six_sides_and_skips_other_sports(self):
        other = QuoteSide("NBA", "X", "2026-12-23T23:00:00+00:00", "A", "B", "Moneyline", "Away", "A", None,
                          100.0, "q", "t", "OFFERED_PREGAME")
        board = quotes_to_board(_six() + [other])
        self.assertEqual(len(board), 1)
        b = board[0]
        self.assertEqual((b["event_id"], b["away_spread"], b["home_spread"], b["total_line"]), ("E1", -3.0, 3.0, 140.5))
        self.assertEqual((b["away_moneyline"], b["home_moneyline"], b["over_odds"], b["under_odds"]),
                         (-150.0, 130.0, -110.0, -105.0))
        self.assertIn("capture", b["source"])

    def test_capture_tip_in_utc_and_real_event_id(self):
        board = quotes_to_board(_six())
        r = self._build(board, datetime(2026, 12, 23, 21, 49, tzinfo=timezone.utc))
        self.assertEqual(len(r.exceptions), 0, r.exceptions.to_dict("records"))
        row = r.inputs.iloc[0]
        self.assertEqual(row["game_id"], "BOVADA_E1")
        self.assertEqual(pd.Timestamp(row["start_time_utc"]), pd.Timestamp("2026-12-23T23:00:00Z"))
        self.assertEqual(row["tip_time_source"], "bovada_paste")
        self.assertIn("capture", row["spread_source"])

    def test_quote_after_tip_is_blocked(self):
        r = self._build(quotes_to_board(_six()), datetime(2026, 12, 23, 23, 5, tzinfo=timezone.utc))
        self.assertIn("not a pregame quote", r.exceptions.iloc[0]["input_status"])

    def test_missing_tip_recovered_from_schedule(self):
        board = [dict(quotes_to_board(_six())[0], tip_local=None)]
        r = self._build(board, datetime(2026, 12, 23, 21, 49, tzinfo=timezone.utc))
        self.assertEqual(len(r.exceptions), 0, r.exceptions.to_dict("records"))
        self.assertTrue(r.inputs.iloc[0]["tip_time_source"].startswith("schedule_fallback"))

    def test_recovered_tip_still_gets_the_pregame_check(self):
        board = [dict(quotes_to_board(_six())[0], tip_local=None)]
        r = self._build(board, datetime(2026, 12, 24, 1, 0, tzinfo=timezone.utc))
        self.assertEqual(len(r.inputs), 0)
        self.assertIn("not a pregame quote", r.exceptions.iloc[0]["input_status"])

    def test_season_labels(self):
        self.assertEqual(infer_season_labels(date(2026, 12, 23)), (2027, 2026))
        self.assertEqual(infer_season_labels(date(2027, 3, 20)), (2027, 2026))
        self.assertTrue(schedule_url(2027).endswith("mbb_schedule_2027.csv"))


@unittest.skipUnless(HAS_DEPS, "numpy, pandas and scipy required")
class DailyRun(unittest.TestCase):
    def _capture(self, d: Path, as_of="2026-12-23T21:49:54+00:00") -> Path:
        path = d / "quotes.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CAPTURE_FIELDS, lineterminator="\n")
            w.writeheader()
            for q in _six():
                w.writerow(dict(sport="NCAABB", event_id=q.event_id, start_utc=q.start_utc, description="Alpha @ Beta",
                                market=q.market, side=q.side, selection=q.selection,
                                line="" if q.line is None else q.line, odds_american=q.american_odds,
                                price_id=f"{q.event_id}_{q.market}_{q.side}", snapshot_as_of_utc=as_of,
                                quote_status="OFFERED_PREGAME"))
        return path

    def _run(self, as_of):
        from gambling.pipeline import ncaabb
        calls = []

        def fake_sheet(slate_csv, cur, prior, slate_date, check_utc, *rest):
            calls.append(check_utc)
            return [dict(event_id="E1", quote_as_of_utc=as_of or None, status="BLOCKED")]

        started = datetime(2026, 12, 24, 1, 26, 37, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ncaabb, "build_live_sheet", fake_sheet):
            m = ncaabb.run_ncaabb_daily("2026-12-23", self._capture(Path(d), as_of), Path(d), None,
                                        current_schedule_path=Path("c.csv"), prior_schedule_path=Path("p.csv"),
                                        now=started)
            manifest = json.loads((Path(m["run_dir"]) / "manifest.json").read_text())
        return calls, manifest

    def test_pregame_check_uses_quote_time_not_run_start(self):
        # 2026-12-23: quotes read 21:49 UTC, sheet built 01:26 UTC after the 23:00 tips.
        calls, manifest = self._run("2026-12-23T21:49:54+00:00")
        self.assertEqual(calls, [datetime(2026, 12, 23, 21, 49, 54, tzinfo=timezone.utc)])
        self.assertEqual(manifest["pregame_check"]["basis"], "LATEST_QUOTE_AS_OF")
        self.assertEqual(manifest["pipeline"], "gambling.pipeline.ncaabb/2")
        self.assertEqual(manifest["season_labels"], {"current": 2027, "prior": 2026})
        self.assertTrue(manifest["started_utc"].startswith("2026-12-24T01:26:37"))

    def test_no_quote_time_falls_back_to_run_start(self):
        calls, manifest = self._run("")
        self.assertEqual(calls, [datetime(2026, 12, 24, 1, 26, 37, tzinfo=timezone.utc)])
        self.assertEqual(manifest["pregame_check"]["basis"], "RUN_STARTED_NO_QUOTE_TIME")


if __name__ == "__main__":
    unittest.main()
