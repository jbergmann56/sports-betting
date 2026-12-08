"""`gambling morning`: results -> capture -> sheet, stopping if the capture fails."""
import unittest
from types import SimpleNamespace
from unittest import mock

from gambling import cli


def run(codes, **kw):
    calls = []

    def fake(argv, paths):
        calls.append(argv)
        return codes.get(argv[0], 0)

    def lookback(paths):
        calls.append(["lookback"])
        return codes.get("lookback", 0)

    args = SimpleNamespace(sport=["NBA"], date="2026-12-08", lookback=3, no_record=False, **kw)
    with mock.patch.object(cli, "main", fake), mock.patch.object(cli, "_refresh_lookback", lookback):
        rc = cli.cmd_morning(args, None)
    return rc, calls


class MorningTests(unittest.TestCase):
    def test_steps_in_order(self):
        rc, calls = run({})
        self.assertEqual(rc, 0)
        self.assertEqual(calls, [["results", "fetch", "--sport", "NBA", "--date", "2026-12-05", "--through", "2026-12-07"],
                                 ["lookback"], ["fetch", "--sports", "NBA"], ["daily", "NBA", "--date", "2026-12-08"]])

    def test_results_error_continues_capture_error_stops(self):
        rc, calls = run({"results": 3})
        self.assertEqual((rc, len(calls)), (3, 4))
        rc, calls = run({"fetch": 3})
        self.assertEqual((rc, [c[0] for c in calls]), (3, ["results", "lookback", "fetch"]))

    def test_lookback_error_still_builds_the_sheet(self):
        rc, calls = run({"lookback": 1})
        self.assertEqual((rc, calls[-1][0]), (1, "daily"))

    def test_lookback_without_accounts_database_is_skipped(self):
        from pathlib import Path
        import tempfile
        from gambling.config import Paths
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(cli._refresh_lookback(Paths(Path(d))), 0)
            self.assertEqual(list(Path(d).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
