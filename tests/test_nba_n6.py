"""NBA migration N6: daily NBA absorbs the runtime's remaining capabilities; duplicates retired.

* external baselines (Dunks & Threes / Hoops documented probabilities) reach the v1 sheet and the manifest;
* Basketball-Reference fallback extends stale recorded ESPN history, with raw pages stored;
* the portable package exporter is retired; the runtime CLI is a deprecated alias.
"""
import contextlib
import csv
import io
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from gambling.pipeline.common import PipelineError
from tests.test_nba_adapter import MODEL_ENV, registry_authority

FIX = Path(__file__).parent / "fixtures"
CAPTURE = FIX / "nba_consolidated_20261128" / "inputs" / "quotes.csv"
HISTORY = FIX / "nba_20261128_handoff" / "inputs" / "nba_history_through_2026-11-27.csv"
NOW = datetime(2026, 12, 8, 18, 0, tzinfo=timezone.utc)


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Retired(unittest.TestCase):
    def test_exporter_cli_refuses(self):
        from gambling.pipeline import nba_export as ex
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(ex.main([]), 2)
        self.assertIn("RETIRED", out.getvalue())

    def test_runtime_cli_prints_deprecation(self):
        from gambling.pipeline import nba_runtime as rt
        err, out = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            q = Path(d) / "q.json"
            q.write_text("[]", encoding="utf-8")
            rt.main(None, ["score", "--quotes", str(q), "--as-of", "2026-11-28T15:00:00Z", "--offline",
                           "--history", str(HISTORY), "--out", str(Path(d) / "run")])
        self.assertIn("DEPRECATED", err.getvalue())
        self.assertIn("daily NBA", err.getvalue())


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class DailyNbaAbsorbsRuntime(unittest.TestCase):
    def test_dunks_probabilities_reach_v1_and_manifest(self):
        from gambling.pipeline.nba import run_nba_daily
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / "dunks.json"
            p.write_text(json.dumps([dict(event_id="33964625", market="Spread", side="Away", line=-4,
                                          captured_utc="2026-11-28T15:00:00Z", tip_utc="2026-11-28T22:00:00Z",
                                          p_win=.55, p_push=.04, p_loss=.41, source_ref="synthetic-test",
                                          probability_method="synthetic-test")]), encoding="utf-8")
            m = run_nba_daily("2026-11-28", CAPTURE, root, None, base_history=HISTORY,
                              authority=registry_authority(), now=NOW, dunks_probabilities=p)
            ext = m["inputs"]["external_baselines"]["dunks_threes"]
            self.assertEqual(ext["rows_matched"], 2)   # R4 and R3 broad rows of the same contract
            rows = read(Path(m["run_dir"]) / "betsheet_v1.csv")
            hit = [r for r in rows if r["event_id"] == "33964625" and r["market"] == "Spread" and r["side"] == "Away"]
            self.assertEqual(len(hit), 2)
            self.assertTrue(all(r["nba_dunks_threes_ev"] not in ("", None) for r in hit))
            self.assertAlmostEqual(float(hit[0]["nba_dunks_threes_ev"]), .55 * 100 / 110 - .41, places=9)

    def test_bref_fallback_extends_stale_history(self):
        from gambling.pipeline.nba import run_nba_daily
        from gambling.results import basketball_reference as bref
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rows = read(HISTORY)
            stale = root / "base.csv"
            with open(stale, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(r for r in rows if r["date"] <= "2026-11-18")
            missing = [r for r in rows if r["date"] > "2026-11-18"]
            body = b"<html>bref</html>"
            cap = bref.Capture("2026-11", bref.month_url(2026, 11), "2026-11-28T15:00:00+00:00", body)
            feed = dict(rows=missing, duplicates=[], unknown_teams=[], alias_corrections=[], split_team_identities=[])
            with self.assertRaises(PipelineError):
                run_nba_daily("2026-11-28", CAPTURE, root / "a", None, base_history=stale,
                              authority=registry_authority(), now=NOW)
            with patch.object(bref, "refresh_nba_history", return_value=(feed, [cap])):
                m = run_nba_daily("2026-11-28", CAPTURE, root / "b", None, base_history=stale,
                                  authority=registry_authority(), now=NOW, bref_fallback=True)
            self.assertIn("BASKETBALL_REFERENCE", m["inputs"]["history"]["source"])
            self.assertEqual((Path(m["run_dir"]) / "inputs" / "basketball_reference_2026-11.html").read_bytes(), body)
            built = next((Path(m["run_dir"]) / "inputs").glob("*_bref.csv"))
            key = lambda r: tuple(sorted(r.items()))  # noqa: E731
            self.assertEqual(sorted(map(key, read(built))), sorted(map(key, rows)))   # same games as the full history


if __name__ == "__main__":
    unittest.main()
