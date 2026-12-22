"""NBA migration N3-N5: one intake (pasted or captured board), one v1 writer, accounts joins.

N3 exit: the same board pasted and captured gives identical scored rows (only provenance differs).
N4 exit: XLSX and CSV row-equivalent; positive-EV view is a subset of the full sheet; previous-run comparison works
across a pasted and a captured board of one slate.
N5 exit: cash P&L is null with a reason when lineage is missing, never $0; exposure only when covered.
"""
import csv
import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.betsheets import contract as c
from gambling.pipeline import nba_board as nb
from gambling.pipeline.common import PipelineError
from gambling.pipeline.nba_v1 import _cash, _exposure
from tests.test_nba_adapter import MODEL_ENV, registry_authority

FIX = Path(__file__).parent / "fixtures"
CAPTURE = FIX / "nba_consolidated_20261128" / "inputs" / "quotes.csv"
HISTORY = FIX / "nba_20261128_handoff" / "inputs" / "nba_history_through_2026-11-27.csv"
AS_OF = "2026-11-28T15:33:34Z"
TABLE = """| Game | Away spread | Home spread | Away ML | Home ML | Total |
|---|---|---|---:|---:|---|
| ORL @ WAS | -4 (-110) | +4 (-110) | -165 | +140 | 219.5 O/U -110 |
| BKN @ CHA | +6.5 (-115) | -6.5 (-105) | +210 | -250 | 212 O/U -110 |
| OKC @ MIL | -12 (-110) | +12 (-110) | -550 | +390 | 228.5 O/U -110 |
| IND @ CHI | +2 (-110) | -2 (-110) | +105 | -125 | 233 O/U -110 |
| PHI @ HOU | +13 (-115) | -13 (-105) | +390 | -550 | 220 O/U -110 |
"""
PROVENANCE = {"event_id", "start_time_utc", "start_time_ct", "quote_id", "score_as_of_utc", "new_vs_previous",
              "start_time_status", "evidence_category", "verification_status", "contract_id",
              "source_quotes_sha256_16", "run_id", "source_kind", "quote_freshness", "start_time_source",
              "board_sha256", "nba_runtime_scored_utc", "nba_signal_status",
              "nba_prior_line", "nba_prior_odds", "nba_prior_ev", "nba_prior_basis"}


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class PipeTableIntake(unittest.TestCase):
    def test_abbreviations_and_cells(self):
        g = nb.parse_pipe_table(TABLE, "2026-11-28")
        self.assertEqual(len(g), 5)
        self.assertEqual((g[1]["away"], g[1]["home"], g[1]["away_spread"], g[1]["away_spread_odds"], g[1]["home_ml"],
                          g[1]["total"], g[1]["over_odds"]),
                         ("Brooklyn Nets", "Charlotte Hornets", 6.5, -115.0, -250.0, 212.0, -110.0))

    def test_header_and_mirror_lines_are_checked(self):
        with self.assertRaises(PipelineError):
            nb.parse_pipe_table(TABLE.replace("Away ML", "ML"), "2026-11-28")
        with self.assertRaises(PipelineError):
            nb.parse_pipe_table(TABLE.replace("+4 (-110)", "+3.5 (-110)"), "2026-11-28")

    def _board(self, text, as_of=AS_OF, db=None, name="b.md"):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / name
            p.write_text(text, encoding="utf-8")
            return nb.load_board(p, as_of_utc=as_of, slate="2026-11-28", scoring_db=db)

    def test_pasted_board_needs_as_of_and_never_invents_a_start(self):
        with self.assertRaises(PipelineError):
            self._board(TABLE, as_of=None)
        b = self._board(TABLE)
        self.assertEqual(b["source_kind"], nb.USER_PASTED)
        self.assertEqual(b["freshness"], nb.FRESH_UNVERIFIED)
        self.assertEqual(len(b["unknown_start_games"]), 5)
        self.assertTrue(all(r["start_utc"] == "" for r in b["rows"]))
        self.assertEqual(len(b["rows"]), 30)

    def test_incomplete_game_is_retained_not_filled(self):
        bad = json.dumps([{"date": "2026-11-28", "away": "Orlando Magic", "home": "Washington Wizards",
                           "away_spread": -4, "away_spread_odds": -110, "home_spread_odds": -110, "away_ml": -165,
                           "home_ml": "", "total": 219.5, "over_odds": -110, "under_odds": -110}])
        board = self._board(bad, name="b.json")
        missing = [r for r in board["rows"] if r["quote_status"] == "MISSING_QUOTE"]
        self.assertEqual([(r["side"], r["odds_american"]) for r in missing], [("Home", "")])

    def test_espn_schedule_join_and_pregame_guard(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "g.sqlite"
            con = sqlite3.connect(db)
            con.execute("CREATE TABLE espn_result_observations (capture_id, espn_game_id, sport, start_utc, game_date, "
                        "status_name, completed, away_id, home_id, away_team, home_team, away_score, home_score, neutral_site)")
            con.execute("INSERT INTO espn_result_observations (capture_id, sport, start_utc, game_date, away_team, home_team) "
                        "VALUES ('cap1','NBA','2026-11-28T23:00Z','2026-11-28','Brooklyn Nets','Charlotte Hornets')")
            con.commit(); con.close()  # noqa: E702
            b = self._board(TABLE, db=db)
            bkn = [r for r in b["rows"] if r["description"] == "Brooklyn Nets @ Charlotte Hornets"]
            self.assertEqual({r["start_utc"] for r in bkn}, {"2026-11-28T23:00:00+00:00"})
            self.assertTrue(b["start_sources"]["Brooklyn Nets @ Charlotte Hornets"].startswith("ESPN_SCOREBOARD"))
            self.assertEqual(len(b["unknown_start_games"]), 4)
            with self.assertRaises(PipelineError):   # lines read after the known tip
                self._board(TABLE, as_of="2026-11-28T23:30:00Z", db=db)


class CashAndExposure(unittest.TestCase):
    row = dict(model_release_id="NBA_R4_V27_20261030", market="Spread", original_tier="B", model_status="SCORED")

    def test_cash_never_zero_without_lineage(self):
        self.assertEqual(_cash(self.row, None), {"cash_coverage": "ACCOUNTS_DB_NOT_SUPPLIED"})
        actual = dict(run_id=4, coverage_last_placed_utc="2026-11-09", attribution_status="STRICT_PREBET_LINKS",
                      by_segment={})
        out = _cash(self.row, actual)
        self.assertNotIn("cash_pnl", out)
        self.assertTrue(out["cash_coverage"].startswith("NO_STRICT_PREBET_LINKS"))
        out = _cash(self.row, {**actual, "attribution_status": "SCORING_DB_NOT_SUPPLIED"})
        self.assertTrue(out["cash_coverage"].startswith("UNAVAILABLE"))

    def test_cash_values_only_through_strict_links(self):
        actual = dict(run_id=4, coverage_last_placed_utc="2026-11-09", attribution_status="STRICT_PREBET_LINKS",
                      by_segment={("NBA_R4_V27_20261030", "Spread", "B"): dict(n=2, stake=40.0, pnl=-2.5)})
        out = _cash(self.row, actual)
        self.assertEqual((out["cash_pnl"], out["cash_n_bets"], out["cash_pnl_per_bet"]), (-2.5, 2, -1.25))
        self.assertTrue(out["cash_coverage"].startswith("STRICT_PREBET_LINKS"))

    def test_exposure_only_when_covered(self):
        self.assertEqual(_exposure({"exposure": {"status": "UNKNOWN_COVERAGE"}}),
                         {"open_exposure_status": "UNKNOWN_COVERAGE"})
        self.assertEqual(_exposure({"exposure": {"status": "COVERED", "open_count": 0, "risk": 0.0}})
                         ["open_exposure_count"], 0)
        self.assertTrue(any("EXPOSURE_WITHOUT_COVERAGE" in p for p in c.validate_v1(
            [{**dict.fromkeys(c.V1_COLUMNS), "quote_id": "x", "model_release_id": "r", "open_exposure_count": 1,
              "open_exposure_status": "UNKNOWN_COVERAGE"}])))


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class PastedVersusCaptured(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from gambling.pipeline.nba import run_nba_daily
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        auth = registry_authority()
        cls.cap = run_nba_daily("2026-11-28", CAPTURE, root, None, base_history=HISTORY, authority=auth,
                                now=datetime(2026, 12, 7, 18, 0, tzinfo=timezone.utc))
        md = root / "board.md"
        md.write_text(TABLE, encoding="utf-8")
        board = nb.load_board(md, as_of_utc=AS_OF, slate="2026-11-28", scoring_db=None)
        cls.paste = run_nba_daily("2026-11-28", md, root, None, base_history=HISTORY, authority=auth, board=board,
                                  now=datetime(2026, 12, 7, 18, 5, tzinfo=timezone.utc))
        cls.a = read(Path(cls.cap["run_dir"]) / "betsheet_v1.csv")
        cls.b = read(Path(cls.paste["run_dir"]) / "betsheet_v1.csv")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_n3_same_board_same_scored_rows(self):
        key = lambda r: (r["away"], r["home"], r["market"], r["side"], r["model_release_id"])  # noqa: E731
        a, b = {key(r): r for r in self.a}, {key(r): r for r in self.b}
        self.assertEqual(set(a), set(b))
        self.assertEqual(len(a), 60)
        changed = {col for k in a for col in a[k] if a[k][col] != b[k][col]}
        self.assertLessEqual(changed, PROVENANCE, changed - PROVENANCE)
        # Only the second run can have a previous positive quote. Verify it against the first.
        self.assertFalse(any(r["nba_prior_basis"] for r in self.a))
        prior = [k for k in b if b[k]["nba_prior_basis"]]
        self.assertTrue(prior)
        for k in prior:
            self.assertEqual(float(b[k]["nba_prior_odds"]), float(a[k]["american_odds"]))
            basis = b[k]["nba_prior_basis"]
            self.assertIn(basis, {"ORIGINAL_MODEL", "RESEARCH_BROAD_V3"})
            field = "ev" if basis == "ORIGINAL_MODEL" else "research_ev"
            self.assertEqual(float(b[k]["nba_prior_ev"]), float(a[k][field]))
            self.assertEqual(b[k]["nba_prior_line"], a[k]["line"])
        self.assertEqual({r["source_kind"] for r in self.b}, {"USER_PASTED"})
        self.assertEqual({r["start_time_status"] for r in self.b}, {"UNKNOWN_NOT_SUPPLIED"})
        self.assertEqual({r["start_time_utc"] for r in self.b}, {""})

    def test_n4_previous_run_matched_by_game_identity(self):
        self.assertEqual({r["new_vs_previous"] for r in self.a}, {"NO_PREVIOUS_SHEET"})
        self.assertEqual({r["new_vs_previous"] for r in self.b}, {"UNCHANGED"})

    def test_n4_outputs_equivalent_and_view_is_subset(self):
        from openpyxl import load_workbook
        run = Path(self.cap["run_dir"])
        wb = load_workbook(run / "betsheet_v1.xlsx", read_only=True)
        try:
            rows = list(wb["All Rows"].iter_rows(values_only=True))
        finally:
            # Release the read-only ZIP file handle before Windows temp cleanup.
            wb.close()
        self.assertEqual(list(rows[0]), c.V1_COLUMNS)
        self.assertEqual(len(rows) - 1, len(self.a))
        for x, y in zip(rows[1:], self.a):
            for col, v in zip(rows[0], x):
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    self.assertAlmostEqual(float(v), float(y[col]), places=12, msg=col)
                else:
                    self.assertEqual("" if v is None else str(v), y[col], col)
        js = json.loads((run / "betsheet_v1.json").read_text(encoding="utf-8"))
        self.assertEqual(len(js["rows"]), 60)
        pos = read(run / "betsheet_v1_positive_ev.csv")
        keys = {(r["quote_id"], r["model_release_id"]) for r in self.a}
        self.assertTrue(pos and all((r["quote_id"], r["model_release_id"]) in keys for r in pos))
        self.assertEqual(sorted(r["ev_signal_basis"] for r in pos).count("ORIGINAL_MODEL"), 4)
        v1 = self.cap["outputs"]["v1"]
        self.assertEqual((v1["rows"], v1["validation_problems"]), (60, 0))
        self.assertEqual(self.cap["inputs"]["board"]["source_kind"], "PUBLIC_FEED_CAPTURE")
        self.assertEqual(self.paste["inputs"]["board"]["quote_freshness"], "HISTORICAL_OR_UNVERIFIED")

    def test_n5_without_accounts_cash_is_null_with_reason(self):
        self.assertEqual({r["cash_coverage"] for r in self.a}, {"ACCOUNTS_DB_NOT_SUPPLIED"})
        self.assertEqual({r["cash_pnl"] for r in self.a}, {""})


if __name__ == "__main__":
    unittest.main()


class RetrospectiveAttribution(unittest.TestCase):
    def test_moneyline_bound_rules_out_b_plus_only_when_rigorous(self):
        from gambling.performance.retro_nba import _imp
        self.assertGreaterEqual(_imp(-150) / (_imp(-150) + 1), 0.30)   # favourite: B+ impossible on this side
        self.assertLess(_imp(290) / (_imp(290) + 1), 0.30)             # long dog: needs the opposite price

    def test_retro_cash_is_separate_and_labelled(self):
        from gambling.pipeline.nba_v1 import _retro
        row = dict(model_release_id="NBA_R4_V27_20261030", market="Spread", original_tier="B", model_status="SCORED",
                   quote_as_of_utc="2026-11-28T15:00:00+00:00")
        t = dict(release_id="NBA_R4_V27_20261030", market="Spread", retro_tier="B",
                 retro_status="RETRO_QUALIFIED_POSITIVE_EV", stake="20", pnl="5")
        retro = dict(accounts_run_id=5, report="retro-nba-x", segments={}, tickets=[
            {**t, "settled_utc": "2026-11-20T04:00:00+00:00"}, {**t, "settled_utc": "2026-11-21T04:00:00+00:00"},
            {**t, "settled_utc": "2026-11-29T04:00:00+00:00", "pnl": "-20"}])   # settles after the quote: excluded
        out = _retro(row, retro)
        self.assertEqual((out["cash_retro_pnl"], out["cash_retro_n_bets"]), (10.0, 2))
        self.assertTrue(out["cash_retro_basis"].startswith("RETROSPECTIVE_CURRENT_AUTHORITY"))
        self.assertEqual(_retro(row, None), {"cash_retro_basis": "RETRO_REPORT_NOT_SUPPLIED"})
        bad = {**dict.fromkeys(c.V1_COLUMNS), "quote_id": "x", "model_release_id": "r", "cash_retro_pnl": 1.0,
               "cash_retro_basis": "something else"}
        self.assertTrue(any("RETRO_CASH_UNLABELLED" in p for p in c.validate_v1([bad])))

@unittest.skipUnless(MODEL_ENV, "model environment")
class PartialBoard(unittest.TestCase):
    def test_total_only(self):
        from gambling.pipeline.nba import reproduce_nba_run, run_nba_daily
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "board.md"
            path.write_text("| Game | Away spread | Home spread | Away ML | Home ML | Total | Tip |\n"
                            "|---|---|---|---|---|---|---|\n"
                            "| ORL @ WAS | - | - | - | - | 219.5 O/U +120/-140 | 2026-11-29T00:00:00Z |")
            board = nb.load_board(path, as_of_utc=AS_OF, slate="2026-11-28", scoring_db=None)
            run = root / "out"
            run_nba_daily("2026-11-28", path, root, None, board=board, run_dir=run, base_history=HISTORY,
                          authority=registry_authority())
            rows = read(run / "betsheet_v1.csv")
            self.assertEqual(len(rows), 12)
            priced = [r for r in rows if r["research_ev"]]
            self.assertEqual(sorted(r["side"] for r in priced), ["Over", "Under"])
            self.assertTrue(all(not r["ev"] and not r["adjusted_kelly"] for r in rows))
            replay = reproduce_nba_run(run)
            self.assertEqual(replay["result"], "REPRODUCED", replay)

    def test_mixed_capture_retains_native_and_research_boundaries(self):
        from gambling.pipeline.nba_run import run_nba_board
        from gambling.pipeline.nba import reproduce_nba_run
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cap = root / "quotes.csv"
            quotes = read(CAPTURE)
            first = quotes[0]["event_id"]
            for q in quotes:
                if q["event_id"] == first and q["market"] == "Moneyline" and q["side"] == "Away":
                    q.update(odds_american="", odds_decimal="", price_id="", quote_status="NOT_OFFERED")
            nb.write_capture(quotes, cap)
            run = run_nba_board(cap, root, None, dates=["2026-11-28"],
                                base_history=HISTORY, authority=registry_authority())
            folder = Path(run["run_dir"])
            rows = read(folder / "betsheet_v1.csv")
            partial = [r for r in rows if r["event_id"] == first]
            self.assertEqual(len(partial), 12)
            self.assertEqual(len([r for r in partial if r["research_ev"]]), 4)
            self.assertFalse(any(r["ev"] or r["nba_qualification"] == "Production-qualified" for r in partial))
            self.assertTrue(any(r["model_status"] == "SCORED" for r in rows if r["event_id"] != first))
            replay = reproduce_nba_run(folder / "slates" / "2026-11-28")
            self.assertEqual(replay["result"], "REPRODUCED", replay)
