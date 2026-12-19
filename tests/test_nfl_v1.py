"""betsheet_run_v1 for NFL (migration step F3)."""
import csv
import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.betsheets import contract as c
from gambling.betsheets import v1_common
from gambling.pipeline.nfl import STARTED_REASON, run_nfl_week
from gambling.pipeline import nfl_v1
from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
NOW = datetime(2026, 11, 28, 14, 0, tzinfo=timezone.utc)


def make_accounts(path: Path):
    """Minimal accounts DB: one passed run, one settled NFL ticket, coverage through 2026-12-01."""
    c_ = sqlite3.connect(path)
    c_.executescript("""
    create table latest_passed_run(run_id);
    insert into latest_passed_run values (7);
    create table wagers(run_id, sport, market, stake_cents, net_pnl_cents, prebet_evidence_category,
                        settled_utc, placed_utc, wager_key, original_frozen_tier, odds_american);
    create table c_raw_tickets(run_id, sport, market, ticket_status, risk_cents, net_pnl_cents, settled_utc, placed_utc);
    insert into c_raw_tickets values (7,'NFL','Spread','SETTLED',1000,-1000,'2026-11-23T00:00:00+00:00','2026-11-22T17:00:00+00:00');
    insert into c_raw_tickets values (7,'NFL','Total','OPEN',2500,NULL,NULL,'2026-11-28T10:00:00+00:00');
    insert into c_raw_tickets values (7,'NBA','Total','OPEN',9900,NULL,NULL,'2026-11-28T10:00:00+00:00');
    create table coverage_windows(from_utc, to_utc, covers);
    insert into coverage_windows values ('2026-09-01T00:00:00+00:00','2026-12-01T00:00:00+00:00',1);
    """)
    c_.commit()
    c_.close()


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class NflV1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.m = run_nfl_week(12, FIX / "w12_quotes.csv", cls.root / "a", None, FIX / "history.csv",
                             as_of_utc="2026-11-29T19:00:00Z", now=NOW.replace(day=29, hour=19, minute=1))
        cls.rd = Path(cls.m["run_dir"])
        with open(cls.rd / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
            cls.rows = list(csv.DictReader(f))
        with open(cls.rd / "betsheet.csv", newline="", encoding="utf-8") as f:
            cls.legacy = list(csv.DictReader(f))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_outputs_and_stable_columns(self):
        for n in ("betsheet_v1.csv", "betsheet_v1.json", "betsheet_v1_positive_ev.csv"):
            self.assertTrue((self.rd / n).is_file(), n)
        with open(self.rd / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
            self.assertEqual(next(csv.reader(f)), c.NFL_V1_COLUMNS)
        self.assertEqual(c.NFL_V1_COLUMNS[:len(c.CORE_COLUMNS)], list(c.CORE_COLUMNS))
        v1 = self.m["outputs"]["v1"]
        self.assertEqual((v1["contract"], v1["validation_problems"], v1["rows"]), ("betsheet_run_v1", 0, len(self.legacy)))

    def test_rows_match_the_legacy_sheet_untouched(self):
        key = lambda r: (r["quote_id"], r["model_release_id"])
        leg = {key(r): r for r in self.legacy}
        self.assertEqual({key(r) for r in self.rows}, set(leg))
        for r in self.rows:
            for col in ("p_win", "ev", "full_kelly", "adjusted_kelly", "original_tier", "american_odds", "line",
                        "start_time_utc"):
                self.assertEqual(r[col], leg[key(r)][col], (col, key(r)))

    def test_feature_cutoff_comparison_and_unscored_rows(self):
        slate = {self.m["releases"]["champion"], self.m["releases"]["challenger"]}
        by = {(r["quote_id"], r["model_release_id"]): r for r in self.rows}
        for r in self.rows:
            rel = r["model_release_id"]
            self.assertEqual(r["nfl_feature_cutoff"], "SLATE_BOUNDARY" if rel in slate else "FROZEN_ASOF_FALLBACK")
            self.assertEqual(r["nfl_week"], "12")
            if rel in slate:
                self.assertTrue(r["nfl_slate_boundary"])
                other = by[(r["quote_id"], r["nfl_comparison_release_id"])]
                self.assertEqual(r["nfl_comparison_tier"], other["original_tier"])
                self.assertEqual(r["nfl_comparison_ev"], other["ev"])
            else:
                self.assertEqual(r["nfl_comparison_release_id"], "")
            if r["status_reason"] == STARTED_REASON:
                self.assertEqual((r["p_win"], r["ev"], r["full_kelly"], r["nfl_comparison_ev"]), ("",) * 4)
        self.assertTrue(any(r["status_reason"] == STARTED_REASON for r in self.rows))

    def test_provenance_and_no_baseline_by_default(self):
        for r in self.rows:
            self.assertEqual(r["source_kind"], "USER_PASTED")
            self.assertEqual(r["board_sha256"], self.m["inputs"]["capture_quotes_csv"]["sha256"])
            self.assertEqual((r["nfl_baseline_p_win"], r["nfl_baseline_authorization"]), ("", ""))
            self.assertEqual(r["cash_coverage"], "ACCOUNTS_DB_NOT_SUPPLIED")

    def test_baseline_needs_its_authorization_label(self):
        bad = dict.fromkeys(c.NFL_V1_COLUMNS)
        bad.update(quote_id="q", model_release_id="r", nfl_baseline_p_win=0.5)
        self.assertTrue(any(p.startswith("BASELINE_AUTHORIZATION") for p in c.validate_v1([bad])))

    def test_unscored_row_with_a_price_is_rejected(self):
        bad = dict.fromkeys(c.NFL_V1_COLUMNS)
        bad.update(quote_id="q", model_release_id="r", model_status="UNSCORED", ev=0.1)
        self.assertTrue(any(p.startswith("UNSCORED_PRICED") for p in c.validate_v1([bad])))

    def test_accounts_blocks_are_sport_scoped(self):
        db = self.root / "accounts.sqlite"
        make_accounts(db)
        from gambling.pipeline.nba_fullmarket import actual_attributable, exposure_summary
        nfl = exposure_summary(db, as_of_utc="2026-11-29T00:00:00+00:00", sport="NFL")
        nba = exposure_summary(db, as_of_utc="2026-11-29T00:00:00+00:00")
        self.assertEqual((nfl["open_count"], nfl["risk"]), (1, 25.0))
        self.assertEqual((nba["open_count"], nba["risk"]), (1, 99.0))      # default stays NBA
        act = actual_attributable(db, None, sport="NFL")
        self.assertEqual(act["raw_by_market"]["Spread"]["pnl"], -10.0)
        self.assertNotIn("Total", act["raw_by_market"])                    # open ticket is not settled cash
        m = run_nfl_week(12, FIX / "w12_quotes.csv", self.root / "b", None, FIX / "history.csv",
                         as_of_utc="2026-11-28T14:00:00Z", now=NOW, accounts_db=db)
        self.assertEqual(m["accounts"]["run_id"], 7)
        with open(Path(m["run_dir"]) / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertTrue(all(r["open_exposure_status"] == "COVERED" and r["open_exposure_count"] == "1" for r in rows))
        self.assertTrue(all(r["cash_coverage"].startswith(("UNAVAILABLE", "NOT_APPLICABLE")) for r in rows))

    def test_shared_helpers_are_the_ones_nba_uses(self):
        self.assertIs(nfl_v1._exposure, v1_common._exposure)
        self.assertIs(nfl_v1._cash, v1_common._cash)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class DualRunTests(unittest.TestCase):
    """F5: every ChatGPT Authority V1 board, compared at the betsheet_run_v1 level."""
    BOARDS = (("w11", "w11_quotes.csv", 11, "2026-11-22T14:00:00Z"), ("w12", "w12_quotes.csv", 12, "2026-11-28T14:00:00Z"),
              ("n17", "n17_quotes.csv", 11, None), ("n18", "n18_quotes.csv", 11, None))

    def test_all_boards_match_chatgpt_at_v1_level(self):
        from gambling.pipeline.nfl_dualrun import dual_run
        exp = json.loads((FIX / "expected.json").read_text(encoding="utf-8"))["runs"]
        with tempfile.TemporaryDirectory() as d:
            for tag, q, week, as_of in self.BOARDS:
                with self.subTest(board=tag):
                    rep = dual_run(FIX / q, week, as_of, exp[tag]["rows"], FIX / "history.csv", Path(d) / tag, now=NOW)
                    self.assertEqual(rep["mismatches"], [])
                    self.assertEqual(rep["app_only_challenger"], [])
                    self.assertEqual(rep["matches"], len(exp[tag]["rows"]))
                    self.assertTrue(rep["n"] > 0)

    def test_compare_flags_a_changed_probability(self):
        from gambling.pipeline.nfl_dualrun import compare
        want = {"CHAMPION|A@B|Spread": dict(selection="A", tier="T1", p=0.6)}
        self.assertEqual(compare(want, {"CHAMPION|A@B|Spread": dict(selection="A", tier="T1", p=0.6)})["matches"], 1)
        r = compare(want, {"CHAMPION|A@B|Spread": dict(selection="A", tier="T1", p=0.6000001)})
        self.assertEqual(r["mismatches"][0]["verdict"], "DIFF: p")
        self.assertEqual(compare(want, {})["mismatches"][0]["verdict"], "MISSING_IN_APP")


NFELO_HEADER = ("game_id,nfelo_home_probability_close,nfelo_home_line_close,nfelo_home_cover_prob_close,"
                "nfelo_away_cover_prob_close\n")


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class NfeloBaselineTests(unittest.TestCase):
    def _write(self, d, rows):
        csv_path = Path(d) / "nfelo_games.csv"
        csv_path.write_text(NFELO_HEADER + "\n".join(rows) + "\n", encoding="utf-8")
        import hashlib
        (Path(d) / "nfelo_source.json").write_text(json.dumps(dict(
            url="https://raw.githubusercontent.com/greerreNFL/nfelo/" + "a" * 40 + "/output_data/nfelo_games.csv",
            commit="a" * 40, retrieved_utc="2026-11-28T13:00:00+00:00",
            sha256=hashlib.sha256(csv_path.read_bytes()).hexdigest())), encoding="utf-8")
        return csv_path

    def test_baseline_contract_by_market(self):
        from gambling.models.nfl import nfelo as nf
        row = dict(nfelo_home_probability_close="0.8", nfelo_home_line_close="-6.5", nfelo_home_cover_prob_close="0.52",
                   nfelo_away_cover_prob_close="0.48")
        self.assertAlmostEqual(nf.baseline(row, "Moneyline", "Away", None)["p_win"], 0.2)
        self.assertEqual(nf.baseline(row, "Spread", "Home", -6.5), dict(status="EXACT_PUBLISHED_SPREAD", p_win=0.52))
        self.assertEqual(nf.baseline(row, "Spread", "Away", 6.5)["p_win"], 0.48)
        self.assertEqual(nf.baseline(row, "Spread", "Home", -7.0), dict(status="LINE_MISMATCH"))
        self.assertEqual(nf.baseline(row, "Total", "Over", 44.5), dict(status="UNSUPPORTED_TOTAL"))
        self.assertEqual(nf.baseline(None, "Spread", "Home", -6.5), dict(status="NO_NFELO_GAME"))

    def test_hash_mismatch_is_refused(self):
        from gambling.models.nfl import nfelo as nf
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, ["2026_12_ATL_MIN,0.8,-6.5,0.52,0.48"])
            p.write_text(p.read_text() + "\n")
            with self.assertRaises(ValueError):
                nf.load(p, Path(d) / "nfelo_source.json")

    def test_run_with_nfelo_labels_comparison_only_and_records_provenance(self):
        from gambling.models.nfl import nfelo as nf
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, ["2026_12_ATL_MIN,0.8,-6.5,0.52,0.48", "2026_12_CAR_TB,0.4,-2.5,0.5,0.5"])
            m = run_nfl_week(12, FIX / "w12_quotes.csv", Path(d) / "run", None, FIX / "history.csv",
                             as_of_utc="2026-11-28T14:00:00Z", now=NOW, nfelo=nf.load(p, Path(d) / "nfelo_source.json"))
            with open(Path(m["run_dir"]) / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(m["inputs"]["nfelo"]["commit"], "a" * 40)
            self.assertEqual(m["inputs"]["nfelo"]["role"], "EXTERNAL_BASELINE_NOT_AUTHORIZED")
            atl = [r for r in rows if r["away"] == "ATL" and r["market"] == "Moneyline" and r["side"] == "Home"]
            self.assertTrue(atl)
            for r in atl:
                self.assertEqual((r["nfl_baseline_p_win"], r["nfl_baseline_authorization"]),
                                 ("0.8", "EXTERNAL_BASELINE_NOT_AUTHORIZED"))
            tot = [r for r in rows if r["market"] == "Total" and r["away"] in ("ATL", "CAR")]
            self.assertTrue(tot)
            self.assertTrue(all(r["nfl_baseline_status"] == "UNSUPPORTED_TOTAL" and r["nfl_baseline_p_win"] == "" for r in tot))
            # games nfelo does not list stay unsupplied, and no champion number moved because of the baseline
            self.assertTrue(any(r["nfl_baseline_status"] == "NO_NFELO_GAME" for r in rows))
            base = run_nfl_week(12, FIX / "w12_quotes.csv", Path(d) / "run2", None, FIX / "history.csv",
                                as_of_utc="2026-11-28T14:00:00Z", now=NOW)
            with open(Path(base["run_dir"]) / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
                plain = list(csv.DictReader(f))
            self.assertTrue(all(r["nfl_baseline_status"] == "NOT_SUPPLIED" for r in plain))
            self.assertEqual(base["inputs"]["nfelo"], "NONE_SUPPLIED")
            for a, b in zip(rows, plain):
                for col in c.CORE_COLUMNS:
                    self.assertEqual(a[col], b[col], col)
