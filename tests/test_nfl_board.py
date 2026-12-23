"""NFL week-based board intake and week runner (migration step F2).

* ChatGPT's four Authority V1 boards load to exactly the board.json the parity test uses.
* Pasted pipe tables round-trip; strict parsing; no time or price is ever invented.
* Start times: the board's is kept, the nflverse schedule is a named second source, conflicts are recorded.
* Freshness labels and started-at-quote-time exclusion.
* The week runner reproduces ChatGPT's Week 12 champion rows through the pipeline, and marks started games UNSCORED.
"""
import csv
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.core.quotes import from_capture_csv
from gambling.models.nfl import live
from gambling.pipeline import nfl_board as nb
from gambling.pipeline.common import PipelineError
from gambling.pipeline.nfl import STARTED_REASON, run_nfl_week
from tests.test_nba_adapter import MODEL_ENV
from tests.test_nfl_slate_cutoff import _mismatches, _ours
from tests.test_pipeline_nfl import AS_OF, nov10_capture, z, NOV10_PREFIX

FIX = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
BOARDS = (("w11", "w11_quotes.csv", "w11_board.json", 11, "2026-11-22T14:00:00+00:00"),
          ("w12", "w12_quotes.csv", "w12_board.json", 12, "2026-11-28T14:00:00+00:00"),
          ("n17", "n17_quotes.csv", "n17_board.json", 11, None),     # per-row observed times in the file
          ("n18", "n18_quotes.csv", "n18_board.json", 11, None))
TABLE = """| Game | Away spread | Home spread | Away ML | Home ML | Total | Tip |
|---|---|---|---|---|---|---|
| ATL @ MIN | +6.5 (-105) | -6.5 (-115) | +260 | -320 | 41.5 O/U -110 | 2026-11-29T18:00:00+00:00 |
| Las Vegas Raiders @ Cleveland Browns | +3 (-110) | -3 (-110) | +140 | -165 | 44.5 O/U -110/-105 | |
"""


def board_json(rows):
    return json.loads(json.dumps(live._jsonable(rows)))


class IntakeParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = live.read_games(FIX / "history.csv")

    def _board_rows(self, loaded):
        with tempfile.TemporaryDirectory() as d:
            nb.write_capture(loaded["rows"], Path(d) / "c.csv")
            rows, skipped = live.board_rows(live.coded(from_capture_csv(Path(d) / "c.csv", sport="NFL")))
        self.assertEqual(skipped, [])
        return board_json(rows)

    def test_chatgpt_boards_load_to_the_parity_board_json(self):
        for tag, q, b, week, as_of in BOARDS:
            with self.subTest(board=tag):
                loaded = nb.load_board(FIX / q, games=self.games, week=week, as_of_utc=as_of)
                self.assertEqual(self._board_rows(loaded), json.loads((FIX / b).read_text(encoding="utf-8")))
                self.assertEqual(loaded["format"], "chatgpt_quotes_csv")
                self.assertEqual(loaded["raw_sha256"], nb.sha(FIX / q))
                self.assertEqual(loaded["week"], week)

    def test_week_is_derived_from_the_schedule_when_not_given(self):
        loaded = nb.load_board(FIX / "w12_quotes.csv", games=self.games, as_of_utc="2026-11-28T14:00:00Z")
        self.assertEqual(loaded["week"], 12)

    def test_no_quote_time_is_never_invented(self):
        with self.assertRaisesRegex(PipelineError, "no quote time"):
            nb.load_board(FIX / "w12_quotes.csv", games=self.games, week=12)   # file has no observed times

    def test_per_row_observed_times_are_used_without_as_of(self):
        loaded = nb.load_board(FIX / "n17_quotes.csv", games=self.games, week=11)
        self.assertEqual({g["quote_as_of_utc"] for g in loaded["per_game"].values()}, {"2026-11-17T13:42:53.996078+00:00"})

    def test_start_time_conflicts_are_recorded_and_the_board_time_is_kept(self):
        loaded = nb.load_board(FIX / "w12_quotes.csv", games=self.games, week=12, as_of_utc="2026-11-28T14:00:00Z")
        conflicts = {g["description"]: g for g in loaded["per_game"].values() if g["start_conflict"]}
        g = conflicts["Tennessee Titans @ Jacksonville Jaguars"]
        self.assertEqual(g["start_source"], nb.START_BOARD)
        self.assertEqual(g["start_utc"], "2026-11-29T18:00:00+00:00")               # 12:00 CT, as the board said
        self.assertEqual(g["schedule_start_utc"], "2026-11-29T21:05:00+00:00")      # nflverse 16:05 ET
        self.assertEqual(g["start_conflict"]["kept"], "board")
        self.assertEqual(g["start_conflict"]["board_minus_schedule_minutes"], -185.0)
        self.assertEqual(g["earliest_start_utc"], "2026-11-29T18:00:00+00:00")
        # the rows themselves still carry the board's time
        rows = [r for r in loaded["rows"] if r["description"] == "Tennessee Titans @ Jacksonville Jaguars"]
        self.assertEqual({r["start_utc"] for r in rows}, {"2026-11-29T18:00:00+00:00"})

    def test_schedule_start_is_eastern_converted_to_utc(self):
        row = next(g for g in self.games if g["season"] == "2026" and g["week"] == "12" and g["away_team"] == "NE")
        self.assertEqual(nb.schedule_start_utc(row), "2026-11-30T01:20:00+00:00")   # 20:20 ET
        self.assertIsNone(nb.schedule_start_utc({"gameday": "2026-11-29", "gametime": "NA"}))


class PasteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = live.read_games(FIX / "history.csv")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "board.md"
        cls.path.write_text(TABLE, encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_pipe_table_round_trips(self):
        games = nb.parse_pipe_table(TABLE)
        self.assertEqual([(g["away"], g["home"]) for g in games], [("ATL", "MIN"), ("LV", "CLE")])
        self.assertEqual((games[0]["away_spread"], games[0]["away_spread_odds"], games[0]["home_spread_odds"]),
                         (6.5, -105.0, -115.0))
        self.assertEqual((games[1]["over_odds"], games[1]["under_odds"]), (-110.0, -105.0))
        self.assertEqual(games[0]["start_utc"], "2026-11-29T18:00:00+00:00")
        self.assertNotIn("start_utc", games[1])
        loaded = nb.load_board(self.path, games=self.games, week=12, as_of_utc="2026-11-28T14:00:00Z")
        self.assertEqual(loaded["source_kind"], nb.USER_PASTED)
        self.assertEqual(len(loaded["rows"]), 12)
        spread = [r for r in loaded["rows"] if r["market"] == "Spread" and r["description"].startswith("Atlanta")]
        self.assertEqual([(r["side"], r["line"], r["odds_american"]) for r in spread],
                         [("Away", "6.5", "-105"), ("Home", "-6.5", "-115")])
        self.assertEqual({r["source_attempt_id"] for r in loaded["rows"]}, {"USER_PASTED"})

    def test_schedule_start_is_used_and_named_when_the_paste_has_no_tip(self):
        loaded = nb.load_board(self.path, games=self.games, week=12, as_of_utc="2026-11-28T14:00:00Z")
        g = next(g for g in loaded["per_game"].values() if g["away"] == "LV")
        self.assertEqual(g["start_source"], nb.START_SCHEDULE)
        self.assertEqual(g["start_utc"], g["schedule_start_utc"])
        self.assertIsNone(g["start_conflict"])
        atl = next(g for g in loaded["per_game"].values() if g["away"] == "ATL")
        self.assertEqual(atl["start_source"], nb.START_BOARD)

    def test_as_of_is_required_and_a_week_is_required(self):
        with self.assertRaisesRegex(PipelineError, "no quote time"):
            nb.load_board(self.path, games=self.games, week=12)
        with self.assertRaisesRegex(PipelineError, "needs --week"):
            nb.load_board(self.path, games=self.games, as_of_utc="2026-11-28T14:00:00Z")
        with self.assertRaisesRegex(PipelineError, "UTC offset"):
            nb.load_board(self.path, games=self.games, week=12, as_of_utc="2026-11-28T14:00:00")

    def test_strict_parsing(self):
        bad = {
            "header": TABLE.replace("Away spread", "Spread A"),
            "mirror": TABLE.replace("-6.5 (-115)", "-7 (-115)"),
            "team": TABLE.replace("ATL @ MIN", "ATL @ XYZ"),
            "ml": TABLE.replace("+260", "n/a"),
        }
        for what, text in bad.items():
            with self.subTest(what), self.assertRaises(PipelineError):
                nb.parse_pipe_table(text)

    def test_a_game_not_in_the_week_is_refused(self):
        p = Path(self.tmp.name) / "wrong_week.md"
        p.write_text(TABLE, encoding="utf-8")
        with self.assertRaisesRegex(PipelineError, "not a Week 11 game"):
            nb.load_board(p, games=self.games, week=11, as_of_utc="2026-11-20T14:00:00Z")

    def test_board_json_rows_load(self):
        p = Path(self.tmp.name) / "b.json"
        p.write_text((FIX / "w12_board.json").read_text(encoding="utf-8"), encoding="utf-8")
        loaded = nb.load_board(p, games=self.games, week=12, as_of_utc="2026-11-28T14:00:00Z")
        self.assertEqual(loaded["format"], "board_json")
        self.assertEqual(len(loaded["per_game"]), 11)


class FreshnessAndStartedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = live.read_games(FIX / "history.csv")

    def test_pasted_before_kickoff_is_user_asserted_pregame(self):
        loaded = nb.load_board(FIX / "w12_quotes.csv", games=self.games, week=12, as_of_utc="2026-11-28T14:00:00Z")
        self.assertEqual({g["freshness"] for g in loaded["per_game"].values()}, {nb.FRESH_USER_PREGAME})
        self.assertFalse(any(g["started"] for g in loaded["per_game"].values()))

    def test_games_started_at_quote_time_are_flagged_and_unverified(self):
        # 2026-11-29 19:00Z is after the 12:00 CT (18:00Z) board tips, before the 4 PM games
        loaded = nb.load_board(FIX / "w12_quotes.csv", games=self.games, week=12, as_of_utc="2026-11-29T19:00:00Z")
        started = {g["description"] for g in loaded["per_game"].values() if g["started"]}
        self.assertIn("Tennessee Titans @ Jacksonville Jaguars", started)
        self.assertTrue(all(g["freshness"] == nb.FRESH_UNVERIFIED for g in loaded["per_game"].values() if g["started"]))
        self.assertTrue(all(g["freshness"] == nb.FRESH_USER_PREGAME for g in loaded["per_game"].values()
                            if not g["started"]))
        self.assertLess(len(started), len(loaded["per_game"]))

    def test_the_earlier_of_two_known_starts_decides_started(self):
        # board says 18:00Z, schedule says 21:05Z: at 20:00Z the board's earlier time already makes it started
        loaded = nb.load_board(FIX / "w12_quotes.csv", games=self.games, week=12, as_of_utc="2026-11-29T20:00:00Z")
        g = next(g for g in loaded["per_game"].values() if g["description"] == "Tennessee Titans @ Jacksonville Jaguars")
        self.assertTrue(g["started"])

    def test_capture_csv_is_timestamped_and_week_is_derived(self):
        with tempfile.TemporaryDirectory() as d, z() as f:
            games_csv = Path(d) / "games.csv"
            games_csv.write_bytes(f.read(NOV10_PREFIX + "scoring/games_snapshot.csv"))
            cap = nov10_capture(Path(d) / "q.csv")
            loaded = nb.load_board(cap, games=live.read_games(games_csv))
        self.assertEqual((loaded["source_kind"], loaded["format"], loaded["week"]), (nb.PUBLIC_FEED_CAPTURE, "capture_csv", 10))
        self.assertEqual({g["freshness"] for g in loaded["per_game"].values()}, {nb.FRESH_CAPTURE})
        self.assertEqual({g["start_source"] for g in loaded["per_game"].values()}, {nb.START_BOVADA})
        self.assertEqual({g["quote_as_of_utc"] for g in loaded["per_game"].values()}, {AS_OF.isoformat()})
        self.assertEqual(loaded["out_of_week_events"], [])


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class WeekRunnerTests(unittest.TestCase):
    NOW = datetime(2026, 11, 28, 14, 0, tzinfo=timezone.utc)

    @classmethod
    def setUpClass(cls):
        cls.exp = json.loads((FIX / "expected.json").read_text(encoding="utf-8"))["runs"]["w12"]["rows"]
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _sheet(self, m, name="dual_model_bet_sheet.csv"):
        with open(Path(m["run_dir"]) / name, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_week_run_reproduces_chatgpt_week_12_champion_rows(self):
        m = run_nfl_week(12, FIX / "w12_quotes.csv", self.root / "a", None, FIX / "history.csv",
                         as_of_utc="2026-11-28T14:00:00Z", now=self.NOW)
        self.assertEqual(m["pipeline"], "gambling.pipeline.nfl/5")  # nfl/5 (2026-12-22): sheet data points
        self.assertEqual((m["week"], m["slate_date"]), (12, "2026-W12"))
        self.assertEqual(_mismatches(self.exp, _ours(self._sheet(m))), [])
        b = m["inputs"]["board"]
        self.assertEqual(b["freshness_counts"], {nb.FRESH_USER_PREGAME: 11})
        self.assertEqual(b["excluded_started"], [])
        self.assertEqual(len(b["start_time_conflicts"]), 3)
        self.assertEqual(m["inputs"]["capture_quotes_csv"]["sha256"], nb.sha(FIX / "w12_quotes.csv"))
        self.assertEqual(m["outputs"]["games_quoted"], 11)
        run = Path(m["run_dir"])
        self.assertEqual((run / "inputs" / "board_raw.csv").read_bytes(), (FIX / "w12_quotes.csv").read_bytes())
        self.assertEqual(json.loads((run / "inputs" / "board.json").read_text(encoding="utf-8")),
                         json.loads((FIX / "w12_board.json").read_text(encoding="utf-8")))

    def test_started_games_are_excluded_and_unscored_with_the_reason(self):
        m = run_nfl_week(12, FIX / "w12_quotes.csv", self.root / "b", None, FIX / "history.csv",
                         as_of_utc="2026-11-29T19:00:00Z", now=self.NOW.replace(day=29, hour=19, minute=5))
        b = m["inputs"]["board"]
        names = {eid: b["games"][eid]["description"] for eid in b["excluded_started"]}
        self.assertIn("Tennessee Titans @ Jacksonville Jaguars", names.values())
        self.assertLess(len(names), len(b["games"]), "later games must still be scored")
        self.assertEqual(m["inputs"]["board_json"]["excluded_started_events"], b["excluded_started"])
        self.assertEqual(m["inputs"]["board_json"]["games"], len(b["games"]) - len(names))
        with open(Path(m["run_dir"]) / "betsheet.csv", newline="", encoding="utf-8") as f:
            sheet = list(csv.DictReader(f))
        self.assertEqual(len(sheet), 11 * 6 * 4)            # every game, side and release stays on the sheet
        for r in sheet:
            if r["event_id"] in names:
                self.assertEqual(r["status"], "UNSCORED", r)
                self.assertEqual(r["status_reason"], STARTED_REASON)
                self.assertEqual((r["p_win"], r["ev"], r["full_kelly"]), ("", "", ""))   # nothing invented
            else:
                self.assertNotEqual(r["status_reason"], STARTED_REASON)
        # the games still scored match ChatGPT exactly; the excluded ones are not scored at all
        pairs = {"@".join(nb.team_code(t) for t in n.split(" @ ")) for n in names.values()}
        got = _ours(self._sheet(m))
        self.assertFalse([k for k in got if k.split("|")[1] in pairs])
        remaining = {k: v for k, v in self.exp.items() if k.split("|")[1] not in pairs}
        self.assertTrue(remaining)
        self.assertEqual(_mismatches(remaining, got), [])

    def test_week_run_records_in_the_database(self):
        from gambling.db.migrate import apply_migrations, connect
        from gambling.pipeline.record import record_run
        m = run_nfl_week(12, FIX / "w12_quotes.csv", self.root / "d", None, FIX / "history.csv",
                         as_of_utc="2026-11-28T14:00:00Z", now=self.NOW.replace(minute=7))
        con = connect(self.root / "rec.sqlite")
        apply_migrations(con)
        r = record_run(con, Path(m["run_dir"]))
        self.assertEqual((r["run_key"], r["recorded"], r["rows"]), (f"NFL:2026-W12:{m['run_id']}", True, 264))
        self.assertEqual(tuple(con.execute("SELECT champion_release, challenger_release FROM pipeline_runs").fetchone()),
                         ("NFL_REV2_CAL_SLATE_20261208", "NFL_W8_FULL_SLOPE_SLATE_20261208"))
        con.close()

    def test_every_game_started_is_an_error_not_an_empty_sheet(self):
        with self.assertRaisesRegex(PipelineError, "no NFL game on the board is pregame"):
            run_nfl_week(12, FIX / "w12_quotes.csv", self.root / "c", None, FIX / "history.csv",
                         as_of_utc="2026-12-05T00:00:00Z", now=self.NOW.replace(month=12, day=5, minute=6))


if __name__ == "__main__":
    unittest.main()
