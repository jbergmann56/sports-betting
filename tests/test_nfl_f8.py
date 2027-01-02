"""NFL F8: morning NFL, --week auto, previous-run Signal Status, Qualification, short sheet as a filter."""
import tempfile
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from gambling import cli
from gambling.betsheets import contract as c
from gambling.models.nfl import live
from gambling.pipeline import nfl_v1 as v1
from tests.test_nba_adapter import MODEL_ENV


def games(*weeks_days):
    return [dict(season=str(live.SEASON), game_type="REG", week=str(w), gameday=d) for w, d in weeks_days]


def row(eid="1", market="Spread", side="Away", rel="R", line="-3.0", odds="-110", ev="0.05", status="PRODUCTION_QUALIFIED",
        role="CHAMPION", **kw):
    return dict(event_id=eid, market=market, side=side, model_release_id=rel, line=line, american_odds=odds, ev=ev,
                status=status, release_role=role, research_ev=None, away="A", home="H", selection="A",
                start_time_ct="2026-12-10 07:15 PM CT", **kw)


class MorningNfl(unittest.TestCase):
    def run_morning(self, codes):
        calls = []

        def fake(argv, paths):
            calls.append(argv)
            return codes.get(argv[0], 0)
        args = SimpleNamespace(sport=["NFL"], date="2026-12-09", lookback=3, no_record=False, board=None, as_of=None)
        with mock.patch.object(cli, "main", fake):
            return cli.cmd_morning(args, None), calls

    def test_steps_in_order(self):
        rc, calls = self.run_morning({})
        self.assertEqual((rc, calls), (0, [["nfl-schedule"], ["fetch", "--sports", "NFL"], ["ingest", "--all"],
                                           ["daily", "NFL", "--week", "auto", "--fetch-nfelo"]]))

    def test_schedule_error_continues_capture_error_stops(self):
        rc, calls = self.run_morning({"nfl-schedule": 3})
        self.assertEqual((rc, len(calls)), (3, 4))
        rc, calls = self.run_morning({"fetch": 3})
        self.assertEqual((rc, [x[0] for x in calls]), (3, ["nfl-schedule", "fetch"]))


class ScheduleDownloadFailure(unittest.TestCase):
    """2026-12-30 and 2027-01-02: a timeout / SSL error on the download raised and stopped the whole board."""
    def test_network_error_returns_nonzero_and_keeps_copy(self):
        import urllib.error
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / "nfl" / "nflverse_games.csv"
            dest.parent.mkdir()
            dest.write_text("kept")
            paths = SimpleNamespace(data_dir=Path(d))
            for exc in (urllib.error.URLError("CERTIFICATE_VERIFY_FAILED"), TimeoutError("read timed out")):
                with mock.patch("urllib.request.urlopen", side_effect=exc):
                    self.assertEqual(cli.cmd_nfl_schedule(SimpleNamespace(), paths), cli.EXIT_CHECK_FAILED)
                self.assertEqual(dest.read_text(), "kept")


class AutoWeek(unittest.TestCase):
    G = games((13, "2026-12-03"), (13, "2026-12-07"), (14, "2026-12-10"), (14, "2026-12-14"), (15, "2026-12-17"))

    def test_rolls_after_monday_night(self):
        self.assertEqual(live.auto_week(self.G, date(2026, 12, 8)), 14)   # Tuesday after Week 13
        self.assertEqual(live.auto_week(self.G, date(2026, 12, 9)), 14)
        self.assertEqual(live.auto_week(self.G, date(2026, 12, 14)), 14)  # Monday morning, still Week 14
        self.assertEqual(live.auto_week(self.G, date(2026, 12, 15)), 15)

    def test_season_over(self):
        with self.assertRaises(live.NflInputError):
            live.auto_week(self.G, date(2027, 1, 1))


class Statuses(unittest.TestCase):
    def test_qualification_vocabulary(self):
        q = v1.qualification
        self.assertEqual(q(row()), "Production-qualified")
        self.assertEqual(q(row(status="QUALIFIED_NOT_WAGER_AUTHORIZED", role="CHALLENGER")), "Challenger")
        self.assertEqual(q(row(status="QUALIFIED_NOT_WAGER_AUTHORIZED", role="SHADOW")), "Shadow")
        self.assertEqual(q(row(status="UNSCORED")), "Not evaluated")
        self.assertEqual(q(row(status="PASS")), "Pass")

    def test_bet_status_never_claims_not_bet(self):
        self.assertTrue(v1.bet_status(None).startswith("UNKNOWN"))
        self.assertTrue(v1.bet_status({"exposure": {"coverage_to": "X"}}).startswith("UNKNOWN: account export ends X"))

    def test_signal_status_vs_previous(self):
        prev = [row(eid="1"), row(eid="2"), row(eid="3", ev="-0.1"), row(eid="4")]
        now = [row(eid="1"), row(eid="2", odds="-115"), row(eid="3"), row(eid="4", ev="-0.2"), row(eid="5"),
               row(eid="6", ev="-0.3")]
        v1.signal_status(now, prev)
        self.assertEqual([r["nfl_signal_status"] for r in now],
                         ["EXISTING", "CHANGED", "NEW", "REMOVED", "NEW", "NOT_A_SIGNAL"])
        self.assertTrue(set(r["nfl_signal_status"] for r in now) <= set(c.NFL_SIGNAL_STATUSES))
        first = [row()]
        v1.signal_status(first, None)
        self.assertEqual(first[0]["nfl_signal_status"], "NO_PREVIOUS_SHEET")


class ShortSheet(unittest.TestCase):
    def test_filter_only_with_dash_and_removed(self):
        built = [row(eid="1", nfl_signal_status="NEW", nfl_qualification="Production-qualified"),
                 row(eid="2", ev="-0.1", nfl_signal_status="NOT_A_SIGNAL"),
                 row(eid="3", ev="-0.1", nfl_signal_status="REMOVED")]
        positive = c.positive_ev_view(built)
        out = v1.short_rows(built, positive)
        self.assertEqual([r["Signal Status"] for r in out], ["NEW", "REMOVED"])
        self.assertEqual(out[0]["EV"], "0.05")           # copied, not recomputed
        self.assertEqual(out[0]["Actual Cash P&L"], v1.DASH)  # unavailable is a dash, never zero
        self.assertEqual(out[1]["EV Basis"], "Removed since previous run")

    def test_standard_columns_one_to_twenty_four_in_order(self):
        std = ["Date", "Game Time CT", "Matchup", "Selection", "Market", "Model", "Model Role", "Segment/Tier",
               "EV Basis", "EV", "nfelo EV", "Actual Cash P&L", "Cash P&L per Bet", "Historical Bet Count", "P&L Current To",
               "Full Kelly", "Adjusted Kelly", "Adjusted Kelly Basis", "Qualification", "Bet Status", "Signal Status",
               "Look-back Cash P&L (research)", "Look-back P&L per Bet (research)", "Look-back Bet Count (research)"]
        self.assertEqual(v1.SHORT_LABELS[:24], std)

    def test_v5_cash_windows_and_opening_price_on_the_short_sheet(self):
        """nfl/5 data points reach master_betsheet_pos_ev (and so the Tableau _current copy); missing is a dash."""
        built = [row(eid="1", nfl_signal_status="NEW", nfl_qualification="Challenger",
                     nfl_cash_4w_bets="1", nfl_cash_4w_pnl="-3.0", nfl_cash_4w_status="VERIFIED",
                     nfl_cash_ytd_status="VERIFIED_TRACKED", nfl_cash_ytd_bets="4", nfl_cash_ytd_pnl="12.5",
                     nfl_open_line="-3.5", nfl_open_odds="-110", nfl_open_as_of_utc="2026-12-22T13:31:10Z",
                     nfl_open_line_change="0.5", nfl_open_decimal_change="0.02"),
                 row(eid="2", nfl_signal_status="NEW", nfl_qualification="Challenger")]
        out = v1.short_rows(built, c.positive_ev_view(built))
        self.assertEqual(v1.SHORT_LABELS[-11:], ["4W Bets", "4W Cash P&L", "4W Coverage", "YTD Bets", "YTD Cash P&L",
                                                "YTD Coverage", "Opening Line", "Opening Odds", "Opening Quote CT",
                                                "Line From Open", "Price From Open (decimal)"])
        first = next(r for r in out if r["4W Bets"] != v1.DASH)
        self.assertEqual((first["4W Cash P&L"], first["YTD Coverage"], first["Opening Quote CT"], first["Opening Odds"]),
                         ("-3.0", "VERIFIED_TRACKED", "12/22 7:31 AM CT", "-110"))
        self.assertEqual((v1._american_text(270.0), v1._american_text("-110.0"), v1._american_text(None)),
                         ("+270", "-110", None))
        other = next(r for r in out if r is not first)
        self.assertEqual({other[k] for k in v1.SHORT_LABELS[-11:]}, {v1.DASH})

    def test_adjusted_kelly_basis_and_baseline_ev(self):
        self.assertEqual(v1.adjusted_kelly(row(full_kelly="0.04"))[0], 0.01)
        self.assertIn("Uncalibrated shadow", v1.adjusted_kelly(row(full_kelly="0.04"))[1])
        v, basis = v1.adjusted_kelly(row(adjusted_kelly="0.02", adjusted_kelly_certification="X", role="CHALLENGER"))
        self.assertEqual(v, 0.02)
        self.assertIn("not wager-authorized", basis)
        self.assertEqual(v1.adjusted_kelly(row())[0], None)
        ml = row(market="Moneyline", nfl_baseline_p_win="0.60", odds="+100")
        self.assertAlmostEqual(v1.baseline_ev(ml), 0.2)
        self.assertIsNone(v1.baseline_ev(row(market="Total", nfl_baseline_p_win="0.6")))
        self.assertIsNone(v1.baseline_ev(row(market="Spread", line="-3.0", nfl_baseline_p_win="0.6")))  # integer line: push unknown

    def test_files_written(self):
        built = [row(eid="1", nfl_signal_status="NEW", nfl_qualification="Production-qualified")]
        with tempfile.TemporaryDirectory() as t:
            info = {"week": 14, "run_id": "r", "rows": 1}
            res = v1.write_short_sheet(Path(t), built, c.positive_ev_view(built), info)
            self.assertEqual(res["rows"], 1)
            for n in ("csv", "html"):
                self.assertTrue((Path(t) / f"master_betsheet_pos_ev.{n}").is_file())


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class PipelineRerun(unittest.TestCase):
    def test_second_run_compares_with_the_first_and_short_sheet_is_a_filter(self):
        import csv
        from datetime import datetime, timezone
        from gambling.pipeline.nfl import run_nfl_week
        fix = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
        with tempfile.TemporaryDirectory() as t:
            kw = dict(as_of_utc="2026-11-29T19:00:00Z")
            a = run_nfl_week(12, fix / "w12_quotes.csv", Path(t), None, fix / "history.csv",
                             now=datetime(2026, 11, 29, 19, 1, tzinfo=timezone.utc), **kw)
            b = run_nfl_week(12, fix / "w12_quotes.csv", Path(t), None, fix / "history.csv",
                             now=datetime(2026, 11, 29, 19, 2, tzinfo=timezone.utc), **kw)
            self.assertIsNone(a["previous_run"])
            self.assertEqual(b["previous_run"], a["run_dir"])
            rd = Path(b["run_dir"])
            rows = list(csv.DictReader(open(rd / "betsheet_v1.csv", newline="", encoding="utf-8")))
            self.assertTrue(all(r["nfl_signal_status"] in c.NFL_SIGNAL_STATUSES for r in rows))
            self.assertNotIn("NO_PREVIOUS_SHEET", {r["nfl_signal_status"] for r in rows})
            self.assertEqual({r["new_vs_previous"] for r in list(csv.DictReader(open(rd / "betsheet.csv", newline="",
                             encoding="utf-8")))} - {"UNCHANGED"}, set())
            short = list(csv.DictReader(open(rd / "master_betsheet_pos_ev.csv", newline="", encoding="utf-8")))
            pos = list(csv.DictReader(open(rd / "betsheet_v1_positive_ev.csv", newline="", encoding="utf-8")))
            removed = [r for r in short if r["Signal Status"] == "REMOVED"]
            self.assertEqual(len(short) - len(removed), len(pos))
            self.assertEqual([r["EV"] for r in short if r["Signal Status"] != "REMOVED"], [r["ev"] for r in pos])


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class KickoffVerification(unittest.TestCase):
    def test_schedule_only_kickoff_is_blocked_from_scoring(self):
        import csv
        from datetime import datetime, timezone
        from gambling.pipeline.nfl import UNVERIFIED_KICKOFF_REASON, run_nfl_week
        fix = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
        with tempfile.TemporaryDirectory() as t:
            with open(fix / "w12_quotes.csv", newline="", encoding="utf-8") as f:
                rd = csv.DictReader(f)
                fields, data = rd.fieldnames, list(rd)
            for r in data:
                if r["matchup"] == "CAR @ TB":
                    r["tip_ct"] = ""
            board = Path(t) / "board.csv"
            with open(board, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=fields)
                w.writeheader()
                w.writerows(data)
            m = run_nfl_week(12, board, Path(t) / "out", None, fix / "history.csv",
                             as_of_utc="2026-11-29T19:00:00Z", now=datetime(2026, 11, 29, 19, 1, tzinfo=timezone.utc))
            self.assertTrue(any(v == UNVERIFIED_KICKOFF_REASON for v in
                                m["inputs"]["board"]["excluded_reasons"].values()))
            with open(Path(m["run_dir"]) / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
                rows = [r for r in csv.DictReader(f) if r["away"] in ("CAR", "Carolina Panthers")]
            self.assertTrue(rows)
            self.assertTrue(all(r["model_status"] == "UNSCORED" and r["ev"] == "" for r in rows))


if __name__ == "__main__":
    unittest.main()
