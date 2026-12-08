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

    args = SimpleNamespace(sport=["NBA"], date="2026-12-08", lookback=3, no_record=False, **kw)
    with mock.patch.object(cli, "main", fake):
        rc = cli.cmd_morning(args, None)
    return rc, calls


class MorningTests(unittest.TestCase):
    def test_three_steps_in_order(self):
        rc, calls = run({})
        self.assertEqual(rc, 0)
        self.assertEqual(calls, [["results", "fetch", "--sport", "NBA", "--date", "2026-12-05", "--through", "2026-12-07"],
                                 ["fetch", "--sports", "NBA"], ["daily", "NBA", "--date", "2026-12-08"]])

    def test_results_error_continues_capture_error_stops(self):
        rc, calls = run({"results": 3})
        self.assertEqual((rc, len(calls)), (3, 3))
        rc, calls = run({"fetch": 3})
        self.assertEqual((rc, [c[0] for c in calls]), (3, ["results", "fetch"]))


if __name__ == "__main__":
    unittest.main()
