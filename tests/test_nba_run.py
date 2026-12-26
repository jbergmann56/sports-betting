"""One NBA bet sheet per run (2026-12-09): every date on the board scored into one folder named for the run time,
with the per-date records under slates/<date>, one combined sheet and one seal."""
import csv
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from gambling.models.nba import r4_legacy as r4
from gambling.pipeline import run_archive
from gambling.pipeline.common import PipelineError
from gambling.pipeline.nba import reproduce_nba_run
from gambling.pipeline.nba_run import previous_for_slate, run_nba_board
from tests.test_nba_adapter import MODEL_ENV, registry_authority

NOW = datetime(2026, 11, 12, 15, 0, tzinfo=timezone.utc)


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class OneSheetPerRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.first = run_nba_board(r4.CAPTURE_20261112, cls.root, None, now=NOW, authority=registry_authority())
        cls.second = run_nba_board(r4.CAPTURE_20261112, cls.root, None, now=NOW + timedelta(minutes=30),
                                   authority=registry_authority())

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_folder_is_the_run_time(self):
        run = Path(self.first["run_dir"])
        self.assertEqual(run.relative_to(self.root).as_posix(), "daily/NBA/runs/2026-11-12/20261112T150000Z")
        self.assertEqual(self.first["dates"], ["2026-11-12"])
        self.assertTrue((run / "slates" / "2026-11-12" / "manifest.json").is_file())

    def test_one_combined_sheet(self):
        run = Path(self.first["run_dir"])
        top = rows(run / "betsheet_v1.csv")
        per_date = rows(run / "slates" / "2026-11-12" / "betsheet_v1.csv")
        self.assertEqual(len(top), len(per_date))
        for name in ("master_betsheet_pos_ev.csv", "master_betsheet_pos_ev.html", "betsheet_v1_positive_ev.csv"):
            self.assertTrue((run / name).is_file(), name)
        m = json.loads((run / "manifest.json").read_text())
        self.assertEqual(m["sheet"]["rows"], len(top))

    def test_sealed_and_reproducible(self):
        run = Path(self.first["run_dir"])
        self.assertEqual(run_archive.verify(run)["status"], "INTACT")
        self.assertEqual(reproduce_nba_run(run / "slates" / "2026-11-12")["result"], "REPRODUCED")

    def test_second_run_compares_with_the_first(self):
        prev = previous_for_slate(self.root, "2026-11-12", self.second["run_id"])
        self.assertEqual(prev, Path(self.first["run_dir"]) / "slates" / "2026-11-12")
        statuses = {r["nba_signal_status"] for r in rows(Path(self.second["run_dir"]) / "betsheet_v1.csv")}
        self.assertNotIn("NO_PREVIOUS_SHEET", statuses)
        self.assertIn("EXISTING", statuses)

    def test_no_games_from_today(self):
        with self.assertRaises(PipelineError):
            run_nba_board(r4.CAPTURE_20261112, self.root, None, now=NOW + timedelta(days=3),
                          authority=registry_authority())

    def test_unpriced_future_date_is_reported_not_fatal(self):
        """2026-12-15: a later date listed with NOT_OFFERED markets stopped the whole morning run."""
        import csv
        from gambling.pipeline.common import priced_games
        with open(r4.CAPTURE_20261112, newline="", encoding="utf-8") as f:
            rd = csv.DictReader(f)
            fields, rows = rd.fieldnames, list(rd)
        nba = next(r for r in rows if r["sport"] == "NBA")
        later = dict(nba, event_id="99999999", description="Chicago Bulls @ San Antonio Spurs",
                     start_utc="2026-11-16T01:00:00Z", line="", odds_american="", odds_decimal="",
                     quote_status="NOT_OFFERED", status_detail="no main full-game market posted")
        extra = [dict(later, market=m, side=s_) for m, sides in (("Moneyline", ("Away", "Home")),
                 ("Spread", ("Away", "Home")), ("Total", ("Over", "Under"))) for s_ in sides]
        with tempfile.TemporaryDirectory() as d:
            cap = Path(d) / "quotes.csv"
            with open(cap, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
                w.writeheader()
                w.writerows(rows + extra)
            self.assertEqual(priced_games(cap, "NBA", "2026-11-15"), 0)
            run = run_nba_board(cap, Path(d) / "out", None, now=NOW, authority=registry_authority())
            self.assertIn("2026-11-15", run["dates_not_scored"])
            self.assertTrue(run["dates_not_scored"]["2026-11-15"].startswith("NO_PRICED_GAME"))
            self.assertTrue(run["dates"])

    def test_pasted_board_needs_a_date(self):
        with self.assertRaises(PipelineError):
            run_nba_board(r4.CAPTURE_20261112, self.root, None, board={"games": []}, now=NOW)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class PnlCurrentTo(unittest.TestCase):
    """The run's sheet shows the cutoff of the accounts import it used, on every row (Berg 2026-12-09)."""

    def test_every_row_shows_the_import_cutoff(self):
        from tests.test_weekly_report import WeeklyPackage
        with tempfile.TemporaryDirectory() as d:
            fx = WeeklyPackage("test_link_then_package")
            fx.setUp()                                 # accounts DB: import run 1, export cutoff 2026-12-15T05:00Z
            try:
                run = run_nba_board(r4.CAPTURE_20261112, Path(d), None, now=NOW, authority=registry_authority(),
                                    accounts_db=fx.acct)
                master = rows_bom(Path(run["run_dir"]) / "master_betsheet_pos_ev.csv")
                self.assertTrue(master)
                self.assertEqual({r["P&L Current To"] for r in master}, {"12/14/2026 11:00 PM CT"})
                self.assertEqual(run["sheet"]["pnl_current_to_utc"], "2026-12-15T05:00:00+00:00")
            finally:
                fx.tearDown()


def rows_bom(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class SlateFailureIsolation(unittest.TestCase):
    """A scorer failure on one date is reported for that date and never stops the run (12/14 incident)."""

    def test_scorer_exception_is_a_date_problem_not_a_crash(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as d, \
                mock.patch("gambling.pipeline.nba_run.run_nba_daily",
                           side_effect=RuntimeError("R4 frozen scorer failed: Quotes must have twelve fields")):
            with self.assertRaises(PipelineError) as ctx:          # every date failed, so nothing to combine
                run_nba_board(r4.CAPTURE_20261112, Path(d), None, now=NOW)
        self.assertIn("SCORER_FAILED: RuntimeError", str(ctx.exception))


class PostseasonOutOfScope(unittest.TestCase):
    """Owner decision 2026-12-25 ("same approach as NFL"): dates after the regular season are not scored."""

    def test_season_end_comes_from_the_schedule_setting(self):
        import json
        from gambling.pipeline.nba_run import SCHEDULE_SETTING, regular_season_end
        self.assertEqual(regular_season_end(),
                         json.loads(SCHEDULE_SETTING.read_text(encoding="utf-8"))["sports"]["NBA"]["season"]["end"])
        self.assertIsNone(regular_season_end(Path("/nonexistent/schedule.json")))

    def test_playoff_date_is_refused_before_scoring(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as d, \
                mock.patch("gambling.pipeline.nba_run.regular_season_end", return_value="2026-11-11"), \
                mock.patch("gambling.pipeline.nba_run.run_nba_daily") as daily:
            with self.assertRaises(PipelineError) as ctx:           # the only date is after the season: nothing scored
                run_nba_board(r4.CAPTURE_20261112, Path(d), None, now=NOW, dates=["2026-11-12"])
        daily.assert_not_called()
        self.assertIn("POSTSEASON_OUT_OF_SCOPE", str(ctx.exception))


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class UnrecordedSlateSweep(unittest.TestCase):
    """Sealed slates without a database record are recorded by the next run's sweep, once."""

    def test_sweep_records_sealed_slates_once(self):
        from gambling import db as dbm
        from gambling.cli import _record_unrecorded_nba_slates
        from gambling.config import Paths
        with tempfile.TemporaryDirectory() as d:
            paths = Paths(Path(d) / "data")
            run = run_nba_board(r4.CAPTURE_20261112, paths.data_dir, None, now=NOW, authority=registry_authority())
            con = dbm.connect(paths.database)                       # empty schema, no frozen import needed
            dbm.apply_migrations(con)
            con.close()
            first = _record_unrecorded_nba_slates(paths)
            self.assertEqual(first, [f"NBA:{date}:{run['run_id']}" for date in run["dates"]])
            self.assertEqual(_record_unrecorded_nba_slates(paths), [])      # idempotent
