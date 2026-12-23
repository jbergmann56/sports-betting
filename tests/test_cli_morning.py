"""`gambling morning` (user decision 2026-12-09): results -> look-back cash -> Bovada capture -> sheet(s).
Without --date every slate in the capture from today onward is scored; a pasted board replaces the capture;
a failed capture stops the run (no sheet from an old board)."""
import datetime as dt
import unittest
from types import SimpleNamespace
from unittest import mock

from gambling import cli
from gambling.pipeline.common import PipelineError


def run(codes, slates=("2026-12-08",), **kw):
    calls, seen = [], {}

    def fake(argv, paths):
        calls.append(argv)
        return codes.get(argv[0], 0)

    def lookback(paths):
        calls.append(["lookback"])
        return codes.get("lookback", 0)

    def cap_slates(q, sport, start):
        seen["start"] = start
        return list(slates)

    opts = dict(sport=["NBA"], date=None, lookback=3, no_record=False, board=None, as_of=None)
    opts.update(kw)
    with mock.patch.object(cli, "main", fake), mock.patch.object(cli, "_refresh_lookback", lookback), \
            mock.patch.object(cli, "_central_today", lambda: dt.date(2026, 12, 8)), \
            mock.patch("gambling.pipeline.common.latest_capture", lambda root, sport: "quotes.csv"), \
            mock.patch("gambling.pipeline.common.capture_slates", cap_slates):
        rc = cli.cmd_morning(SimpleNamespace(**opts), SimpleNamespace(captures="captures"))
    return rc, calls, seen


RESULTS = ["results", "fetch", "--sport", "NBA", "--date", "2026-12-05", "--through", "2026-12-07"]
CAPTURE = ["fetch", "--sports", "NBA"]
INGEST = ["ingest", "--all"]


class MorningTests(unittest.TestCase):
    def test_results_cash_capture_sheet_in_order(self):
        rc, calls, seen = run({})
        self.assertEqual(rc, 0)
        self.assertEqual(calls, [RESULTS, ["lookback"], CAPTURE, INGEST, ["daily", "NBA"]])

    def test_nba_scores_every_date_in_one_sheet(self):
        """NBA: one `daily NBA` call without --date; the run itself covers every date in the capture."""
        rc, calls, seen = run({}, slates=("2026-12-10", "2026-12-11"))
        self.assertEqual(calls[4:], [["daily", "NBA"]])
        self.assertNotIn("start", seen)

    def test_nba_no_games_is_reported_by_daily(self):
        rc, calls, _ = run({"daily": 1}, slates=())
        self.assertEqual((rc, calls[-1]), (1, ["daily", "NBA"]))

    def test_explicit_date_scores_only_that_date(self):
        rc, calls, _ = run({}, date="2026-12-10")
        self.assertEqual(calls[-1], ["daily", "NBA", "--date", "2026-12-10"])

    def test_nhl_scores_each_date_in_the_capture(self):
        rc, calls, _ = run({}, sport=["NHL"], slates=("2026-12-10", "2026-12-11"))
        self.assertEqual(calls[-2:], [["daily", "NHL", "--date", "2026-12-10"], ["daily", "NHL", "--date", "2026-12-11"]])

    def test_pasted_board_replaces_the_capture(self):
        rc, calls, _ = run({}, date="2026-12-08", board="board.md", as_of="2026-12-08T17:30:00Z")
        self.assertEqual(calls, [RESULTS, ["lookback"],
                                 ["daily", "NBA", "--date", "2026-12-08", "--board", "board.md",
                                  "--as-of", "2026-12-08T17:30:00Z"]])

    def test_board_needs_as_of(self):
        with self.assertRaises(PipelineError):
            run({}, board="board.md")

    def test_failed_capture_stops_before_the_sheet(self):
        rc, calls, _ = run({"fetch": 3})
        self.assertEqual((rc, [c[0] for c in calls]), (3, ["results", "lookback", "fetch"]))

    def test_results_and_lookback_errors_still_build_the_sheet(self):
        rc, calls, _ = run({"results": 3, "lookback": 1})
        self.assertEqual((rc, calls[-1][0]), (1, "daily"))


    def test_ingest_error_still_builds_the_sheet(self):
        rc, calls, _ = run({"ingest": 1})
        self.assertEqual((rc, calls[-1][0]), (1, "daily"))


class CaptureSlates(unittest.TestCase):
    def test_central_dates_pregame_only(self):
        import csv
        import tempfile
        from pathlib import Path
        from gambling.pipeline.common import capture_slates
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "quotes.csv"
            with open(p, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["sport", "start_utc", "live"])
                w.writerows([["NBA", "2026-12-11T00:00:00Z", "False"],      # Dec 10, 6 PM CT
                             ["NBA", "2026-12-11T03:00:00Z", "False"],      # Dec 10, 9 PM CT
                             ["NBA", "2026-12-12T01:00:00Z", "False"],      # Dec 11
                             ["NBA", "2026-12-08T01:00:00Z", "False"],      # before today
                             ["NBA", "2026-12-09T23:00:00Z", "True"],       # live
                             ["NHL", "2026-12-10T00:00:00Z", "False"]])
            self.assertEqual(capture_slates(p, "NBA", "2026-12-09"), ["2026-12-10", "2026-12-11"])


if __name__ == "__main__":
    unittest.main()


class CaptureStatusHook(unittest.TestCase):
    """Owner setting 2026-12-22: every sport's capture outcome is written beside its sheets."""

    def test_failed_and_ok_captures_are_recorded(self):
        for code, expected in ((2, 2), (0, 0)):
            seen = []
            with mock.patch.object(cli, "_record_capture_status",
                                   lambda paths, sport, rc, since: seen.append((sport, rc))):
                run({"fetch": code}, sport=["NFL"])
            self.assertEqual(seen, [("NFL", expected)])

    def test_pasted_board_records_no_capture_status(self):
        seen = []
        with mock.patch.object(cli, "_record_capture_status", lambda *a: seen.append(a)):
            run({}, date="2026-12-08", board="board.md", as_of="2026-12-08T17:30:00Z")
        self.assertEqual(seen, [])
