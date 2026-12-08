"""`python -m gambling daily <SPORT> --fetch`: capture the board now, then score that capture.

No network: Bovada responses come from the archived 2026-11-11 NBA fixture through the fake transport,
and the frozen scorer is replaced by a recorder (its own replay tests live in test_pipeline_nba.py).
"""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import gambling.bovada as bovada
from gambling import cli
from gambling.config import Paths
from gambling.pipeline.common import central_date
from tests.test_bovada import FAST, FakeTransport, board_with, nba_events, response

FIXTURE_SLATE = "2026-11-11"  # Central start date of the archived NBA fixture games


def fake_fetch(transport):
    real = bovada.fetch_board

    def run(sports, root, config=None):
        config = config or bovada.FetchConfig()
        config.policy = FAST
        return real(sports, root, config=config, transport=transport, sleep=lambda s: None, rand=lambda: 0.5)
    return run


class DailyFetch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.paths = Paths(Path(self.tmp.name))
        self.paths.captures.mkdir()
        self.scored = []

    def tearDown(self):
        self.tmp.cleanup()

    def run_daily(self, transport, date=FIXTURE_SLATE, extra=()):
        def scorer(slate, capture, data_dir, db, **kw):
            self.scored.append((slate, Path(capture), db))
            return {"slate_date": slate, "run_id": "TEST", "validation_status": "TEST",
                    "inputs": {"capture_quotes_csv": {"quote_as_of_utc_max": "x"}},
                    "outputs": {"rows": 0, "sheet_status": {}}, "run_dir": str(data_dir)}
        out = io.StringIO()
        with patch.object(bovada, "fetch_board", fake_fetch(transport)), \
             patch("gambling.pipeline.nba.run_nba_daily", scorer), contextlib.redirect_stdout(out):
            code = cli.main(["daily", "NBA", "--date", date, "--fetch", "--no-record", *extra], paths=self.paths)
        return code, out.getvalue()

    def captures(self):
        return sorted(p for p in self.paths.captures.iterdir() if (p / "quotes.csv").is_file())

    def test_fixture_slate_is_the_central_start_date(self):
        transport = FakeTransport(default=response("", body=board_with(nba_events()), age=30))
        self.run_daily(transport)
        with open(self.captures()[0] / "quotes.csv", newline="", encoding="utf-8") as f:
            self.assertEqual({central_date(r["start_utc"]) for r in csv.DictReader(f)}, {FIXTURE_SLATE})

    def test_fetch_then_score_the_new_capture(self):
        transport = FakeTransport(default=response("", body=board_with(nba_events()), age=30))
        code, out = self.run_daily(transport)
        self.assertEqual(code, 0, out)
        [capture] = self.captures()
        self.assertEqual(self.scored, [(FIXTURE_SLATE, capture / "quotes.csv", None)])
        self.assertIn("fetched NBA from Bovada: OK", out)

    def test_incomplete_fetch_blocks_and_never_uses_an_older_capture(self):
        good = FakeTransport(default=response("", body=board_with(nba_events()), age=30))
        self.run_daily(good, extra=())  # leaves a complete older capture behind
        self.scored.clear()
        code, out = self.run_daily(FakeTransport(default=response("", 503, b"busy")))
        self.assertEqual(code, cli.EXIT_FETCH_INCOMPLETE)
        self.assertEqual(self.scored, [])
        self.assertIn("BLOCKED", out)
        self.assertIn("No older capture is substituted", out)

    def test_off_day_is_no_games_exit_zero(self):
        transport = FakeTransport(default=response("", body=board_with(nba_events()), age=30))
        code, out = self.run_daily(transport, date="2026-11-14")
        self.assertEqual(code, 0)
        self.assertEqual(self.scored, [])
        self.assertIn("NO GAMES", out)

    def test_empty_board_is_no_games_exit_zero(self):
        code, out = self.run_daily(FakeTransport(default=response("", body=b"[]", age=5)))
        self.assertEqual(code, 0)
        self.assertEqual(self.scored, [])
        self.assertIn("NO GAMES", out)

    def test_fetch_and_capture_are_mutually_exclusive(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            cli.build_parser().parse_args(["daily", "NBA", "--date", FIXTURE_SLATE, "--fetch", "--capture", "x"])


if __name__ == "__main__":
    unittest.main()
