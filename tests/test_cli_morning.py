"""`gambling morning` (user decision 2026-12-09): results -> look-back cash -> Bovada capture -> sheet.
A pasted board replaces the capture; a failed capture stops the run (no sheet from an old board)."""
import unittest
from types import SimpleNamespace
from unittest import mock

from gambling import cli
from gambling.pipeline.common import PipelineError


def run(codes, **kw):
    calls = []

    def fake(argv, paths):
        calls.append(argv)
        return codes.get(argv[0], 0)

    def lookback(paths):
        calls.append(["lookback"])
        return codes.get("lookback", 0)

    opts = dict(sport=["NBA"], date="2026-12-08", lookback=3, no_record=False, board=None, as_of=None)
    opts.update(kw)
    args = SimpleNamespace(**opts)
    with mock.patch.object(cli, "main", fake), mock.patch.object(cli, "_refresh_lookback", lookback):
        rc = cli.cmd_morning(args, None)
    return rc, calls


RESULTS = ["results", "fetch", "--sport", "NBA", "--date", "2026-12-05", "--through", "2026-12-07"]


class MorningTests(unittest.TestCase):
    def test_results_cash_capture_sheet_in_order(self):
        rc, calls = run({})
        self.assertEqual(rc, 0)
        self.assertEqual(calls, [RESULTS, ["lookback"], ["fetch", "--sports", "NBA"],
                                 ["daily", "NBA", "--date", "2026-12-08"]])

    def test_pasted_board_replaces_the_capture(self):
        rc, calls = run({}, board="board.md", as_of="2026-12-08T17:30:00Z")
        self.assertEqual(calls, [RESULTS, ["lookback"],
                                 ["daily", "NBA", "--date", "2026-12-08", "--board", "board.md",
                                  "--as-of", "2026-12-08T17:30:00Z"]])

    def test_board_needs_as_of(self):
        with self.assertRaises(PipelineError):
            run({}, board="board.md")

    def test_failed_capture_stops_before_the_sheet(self):
        rc, calls = run({"fetch": 3})
        self.assertEqual((rc, [c[0] for c in calls]), (3, ["results", "lookback", "fetch"]))

    def test_results_and_lookback_errors_still_build_the_sheet(self):
        rc, calls = run({"results": 3, "lookback": 1})
        self.assertEqual((rc, calls[-1][0]), (1, "daily"))

    def test_nhl(self):
        rc, calls = run({}, sport=["NHL"])
        self.assertEqual([c[0] for c in calls], ["results", "fetch", "daily"])

    def test_lookback_without_accounts_database_is_skipped(self):
        from pathlib import Path
        import tempfile
        from gambling.config import Paths
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(cli._refresh_lookback(Paths(Path(d))), 0)
            self.assertEqual(list(Path(d).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
