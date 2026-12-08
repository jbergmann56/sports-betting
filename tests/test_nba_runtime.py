"""Offline NBA scoring runtime and package exporter (gambling.pipeline.nba_runtime / nba_export).

Runs in the repository and inside the exported NBA_SCORING_RUNTIME package. The runtime adds no model code, so
its rows must equal the daily pipeline's golden full-market rows on the same board.
"""
import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from gambling.config import PACKAGE_ROOT
from gambling.models.nba import fullmarket as fm
from gambling.pipeline import nba_runtime as rt
from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures"
GOLDEN = FIX / "nba_consolidated_20261128"
HANDOFF = FIX / "nba_20261128_handoff"
HISTORY = HANDOFF / "inputs" / "nba_history_through_2026-11-27.csv"
IN_PACKAGE = (PACKAGE_ROOT / rt.MANIFEST_NAME).is_file()
IN_GIT = (PACKAGE_ROOT / ".git").exists()


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


GAME = ["2026-11-28", "Orlando Magic @ Washington Wizards", "Orlando Magic", "Washington Wizards",
        -4.0, -105, -115, -165, 140, 218.5, -110, -110]


class QuoteValidation(unittest.TestCase):
    def load(self, games, as_of="2026-11-28T17:17:00Z"):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "q.json"
            p.write_text(json.dumps(games), encoding="utf-8")
            return rt.quotes_from_json(p, as_of)

    def test_native_and_object_forms(self):
        games, cap, slate = self.load([GAME])
        self.assertEqual((slate, len(games), len(cap)), ("2026-11-28", 1, 6))
        obj = dict(zip(rt.FIELDS, GAME), start_utc="2026-11-28T22:00:00Z", event_id="33964625")
        games2, cap2, _ = self.load([obj])
        self.assertEqual(games2, games)
        self.assertEqual({c["event_id"] for c in cap2}, {"33964625"})
        spread = {c["side"]: c["line"] for c in cap if c["market"] == "Spread"}
        self.assertEqual(spread, {"Away": -4.0, "Home": 4.0})
        self.assertEqual({c["quote_status"] for c in cap}, {"USER_SUPPLIED_UNVERIFIED"})

    def test_rejections(self):
        bad = {
            "invalid American odds": [GAME[:5] + [-50] + GAME[6:]],
            "not a number": [GAME[:7] + ["abc"] + GAME[8:]],
            "missing or non-numeric line": [GAME[:4] + [None] + GAME[5:]],
            "not a whole or half point": [GAME[:9] + [218.3] + GAME[10:]],
            "12 fields": [GAME[:11]],
            "duplicate game": [GAME, GAME],
            "one slate date": [GAME, ["2026-11-29", "A @ B", "A", "B"] + GAME[4:]],
            "identical": [GAME[:2] + ["X", "X"] + GAME[4:]],
            "does not match": [GAME[:1] + ["Wrong @ Game"] + GAME[2:]],
        }
        for msg, games in bad.items():
            with self.subTest(msg=msg), self.assertRaisesRegex(rt.RuntimeInputError, msg):
                self.load(games)
        with self.assertRaisesRegex(rt.RuntimeInputError, "UTC offset"):
            self.load([GAME], as_of="2026-11-28T17:17:00")
        late = dict(zip(rt.FIELDS, GAME), start_utc="2026-11-28T17:00:00Z")
        with self.assertRaisesRegex(rt.RuntimeInputError, "pregame only"):
            self.load([late])




class TeamIdentity(unittest.TestCase):
    def board(self, away="LA Clippers", home="Washington Wizards", event_id=None):
        g = dict(zip(rt.FIELDS, GAME), away=away, home=home, game=f"{away} @ {home}")
        if event_id is not None:
            g["event_id"] = event_id
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "q.json"
            p.write_text(json.dumps([g]), encoding="utf-8")
            games, cap, _ = rt.quotes_from_json(p, "2026-11-28T17:17:00Z")
            return games, cap

    def test_alias_and_manual_identity_normalized(self):
        games, cap = self.board()
        audit = rt.normalize_team_identity(games, cap, {"Los Angeles Clippers", "Washington Wizards"})
        self.assertEqual(games[0][2], "Los Angeles Clippers")
        self.assertEqual(len(audit), 1)
        self.assertEqual({q["description"] for q in cap}, {"Los Angeles Clippers @ Washington Wizards"})
        self.assertEqual({q["event_id"] for q in cap}, {"MANUAL:2026-11-28:Los Angeles Clippers @ Washington Wizards"})
        self.assertEqual({q["selection"] for q in cap if q["side"] == "Away"}, {"Los Angeles Clippers"})

    def test_provider_identity_preserved(self):
        games, cap = self.board(event_id="provider-123")
        rt.normalize_team_identity(games, cap, {"Los Angeles Clippers", "Washington Wizards"})
        self.assertEqual({q["event_id"] for q in cap}, {"provider-123"})

    def test_split_history_only_blocks_ambiguous_matchup(self):
        known = {"LA Clippers", "Los Angeles Clippers", "Orlando Magic", "Washington Wizards"}
        games, cap = self.board(away="Orlando Magic")
        self.assertEqual(rt.normalize_team_identity(games, cap, known), [])
        games, cap = self.board()
        with self.assertRaisesRegex(rt.RuntimeInputError, "split Clippers identity"):
            rt.normalize_team_identity(games, cap, known)

    def test_unknown_and_duplicate_alias_rejected(self):
        games, cap = self.board(away="Unknown Team")
        with self.assertRaisesRegex(rt.RuntimeInputError, "unknown team"):
            rt.normalize_team_identity(games, cap, {"Los Angeles Clippers", "Washington Wizards"})
        a, b = self.board()
        c, d = self.board(away="Los Angeles Clippers")
        with self.assertRaisesRegex(rt.RuntimeInputError, "duplicate or identical"):
            rt.normalize_team_identity(a+c, b+d, {"Los Angeles Clippers", "Washington Wizards"})


class IncompleteBoard(unittest.TestCase):
    def test_failed_results_refresh_blocks_before_scoring(self):
        from unittest.mock import patch
        from gambling.results import espn

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            quotes = root / "quotes.json"
            quotes.write_text(json.dumps([GAME]), encoding="utf-8")
            results_db = root / "results.sqlite"
            results_db.touch()
            with patch.object(espn, "refresh_nba_history", side_effect=espn.ResultsError("unresolved test event")) as refresh, \
                 patch.object(fm, "run_frozen") as scorer:
                with self.assertRaisesRegex(rt.RuntimeInputError, "BLOCKED: history refresh: unresolved test event"):
                    rt.score(quotes, root / "run", HISTORY, "2026-11-28T17:17:00Z", results_db=results_db)
            self.assertEqual(refresh.call_args.args[1:], (HISTORY, "2026-11-27"))
            scorer.assert_not_called()
            self.assertFalse((root / "run").exists())

    def test_failed_basketball_reference_refresh_blocks_before_scoring(self):
        from unittest.mock import patch
        from gambling.results import basketball_reference as bref

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            quotes = root / "quotes.json"
            quotes.write_text(json.dumps([GAME]), encoding="utf-8")
            with patch.object(bref, "refresh_nba_history", side_effect=bref.ResultsError("score overlap mismatch")) as refresh, \
                 patch.object(fm, "run_frozen") as scorer:
                with self.assertRaisesRegex(rt.RuntimeInputError, "BLOCKED: Basketball-Reference history refresh: score overlap mismatch"):
                    rt.score(quotes, root / "run", HISTORY, "2026-11-28T17:17:00Z", basketball_reference=True)
            self.assertEqual(refresh.call_args.args, (HISTORY, "2026-11-27"))
            scorer.assert_not_called()
            self.assertFalse((root / "run").exists())

    def test_basketball_reference_refresh_archives_raw_page_and_manifest_provenance(self):
        from unittest.mock import patch
        from gambling.results import basketball_reference as bref

        body = b"<html>captured BRef monthly schedule</html>"
        capture = bref.Capture("2026-11", bref.month_url(2026, 11), "2026-11-28T17:18:00+00:00", body)
        feed = dict(base_last_date="2026-11-27", rows=[], duplicates=[], unknown_teams=[],
                    alias_corrections=[], split_team_identities=[], through="2026-11-27")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            quotes = root / "quotes.json"
            quotes.write_text(json.dumps([GAME]), encoding="utf-8")
            def write_book(path, *args):
                Path(path).write_bytes(b"test workbook")
            with patch.object(bref, "refresh_nba_history", return_value=(feed, [capture])) as refresh, \
                 patch.object(fm, "run_frozen", return_value=[]), \
                 patch.object(rt.fmp, "build_rows", return_value=([], [])), \
                 patch.object(rt.fmp, "write_workbook", side_effect=write_book):
                result = rt.score(quotes, root / "run", HISTORY, "2026-11-28T17:17:00Z",
                                  basketball_reference=True)
            refresh.assert_called_once_with(HISTORY, "2026-11-27")
            raw = root / "run" / "inputs" / "basketball_reference_2026-11.html"
            self.assertEqual(raw.read_bytes(), body)
            self.assertEqual(result["manifest"]["runtime"], rt.RUNTIME_ID)
            self.assertEqual(result["manifest"]["history_check"]["mode"], "BASKETBALL_REFERENCE_MONTHLY")
            self.assertEqual(result["manifest"]["history_check"]["checks"][0]["url"], capture.url)
            self.assertEqual(result["manifest"]["history_check"]["checks"][0]["body_sha256"], capture.body_sha256)

    def test_split_clippers_blocks_only_affected_quotes(self):
        from openpyxl import load_workbook
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            history = root / "history.csv"
            with history.open("w", encoding="utf-8", newline="") as handle:
                handle.write("date,away,home\n")
                for away in ("LA Clippers", "Los Angeles Clippers", GAME[2]):
                    handle.write(f"2026-11-27,{away},{GAME[3]}\n")
            affected = GAME.copy()
            affected[1:3] = [f"LA Clippers @ {GAME[3]}", "LA Clippers"]
            quotes = root / "quotes.json"
            quotes.write_text(json.dumps([GAME, affected]), encoding="utf-8")
            accounts, scoring = root / "accounts.sqlite", root / "scoring.sqlite"
            cash = dict(run_id=1, by_market={"Spread": dict(n=1, stake=10, pnl=-10)}, by_segment={},
                        attribution_status="STRICT_PREBET_LINKS", coverage_last_placed_utc=None)
            with patch.object(fm, "run_frozen", return_value=[]) as scorer, \
                 patch.object(rt.fmp, "actual_attributable", return_value=cash) as reconcile:
                result = rt.score(quotes, root / "run", history, "2026-11-28T17:17:00Z",
                                  accounts_db=accounts, scoring_db=scoring)
            reconcile.assert_called_once_with(accounts, scoring, settled_through_utc="2026-11-28T17:17:00+00:00")
            self.assertEqual(result["manifest"]["actual_market_groups"], 1)
            self.assertEqual(result["manifest"]["actual_segment_groups"], 0)
            self.assertEqual(scorer.call_count, 2)
            self.assertEqual(result["manifest"]["complete_games"], 1)
            self.assertEqual(result["manifest"]["blocked_identity_games"], [affected[1]])
            workbook = load_workbook(result["workbook"], read_only=True)
            try:
                lines = list(workbook["Current Lines"].values)
                self.assertTrue(any(-10 in row and "USD" in row for row in workbook["P&L Summary"].values))
                status = lines[0].index("Quote Status")
                self.assertEqual(sum(r[status] == "BLOCKED_SPLIT_TEAM_IDENTITY" for r in lines[1:]), 6)
            finally:
                workbook.close()

    def test_mixed_board_preserves_every_selection(self):
        missing = ["2026-11-28", "Boston Celtics @ Chicago Bulls", "Boston Celtics", "Chicago Bulls",
                   None, None, None, -150, 130, 220.5, -110, None]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "q.json"
            p.write_text(json.dumps([GAME, missing]), encoding="utf-8")
            games, cap, slate = rt.quotes_from_json(p, "2026-11-28T17:17:00Z", allow_incomplete=True)
            self.assertEqual(games, [GAME])
            self.assertEqual(len(cap), 12)
            self.assertEqual(slate, GAME[0])
            blocked = [r for r in cap if r["description"] == missing[1]]
            self.assertEqual(sum(r["quote_status"] == "MISSING_QUOTE" for r in blocked), 3)
            self.assertEqual(sum(r["quote_status"] == "BLOCKED_INCOMPLETE_GAME" for r in blocked), 3)
            self.assertIsNone(next(r for r in blocked if r["side"] == "Under")["odds_american"])
            self.assertEqual(next(r for r in blocked if r["market"] == "Moneyline" and r["side"] == "Away")["odds_american"], -150)
            missing[7] = -50
            p.write_text(json.dumps([GAME, missing]), encoding="utf-8")
            with self.assertRaisesRegex(rt.RuntimeInputError, "invalid American odds"):
                rt.quotes_from_json(p, "2026-11-28T17:17:00Z", allow_incomplete=True)

    def test_all_incomplete_workbook_never_calls_frozen_scorer(self):
        from unittest.mock import patch
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            q = root / "q.json"
            missing = GAME.copy()
            missing[10] = None
            q.write_text(json.dumps([missing]), encoding="utf-8")
            structural = dict(Game=GAME[1], Model_Home_Margin=5.2, Predicted_Total=210.3,
                              Structural_Home_Win_P=.61)
            with patch.object(fm, "run_frozen", side_effect=AssertionError("must not score")), \
                 patch.object(fm, "structural_forecasts", return_value=[structural]):
                result = rt.score(q, root / "run", HISTORY, as_of_utc="2026-11-28T17:17:00Z")
            m = result["manifest"]
            self.assertEqual((m["complete_games"], m["incomplete_games"], m["missing_quote_sides"]), (0, 1, 1))
            self.assertEqual(m["partial_research_games"], 1)
            self.assertEqual(m["production_qualified"], 0)
            self.assertGreater(len(result["rows"]), 0)
            self.assertEqual(m["native_tiers_not_replayed"], len(result["rows"]))
            self.assertEqual(m["tier_mismatches"], 0)
            self.assertEqual({r["Market"] for r in result["rows"]}, {"Spread", "Moneyline"})
            self.assertTrue(all(r["Adjusted Kelly"] is None and r["Production Qualification"] == "RESEARCH_ONLY_PARTIAL_BOARD" for r in result["rows"]))
            wb = load_workbook(result["workbook"], read_only=True)
            try:
                lines = list(wb["Current Lines"].values)
                self.assertEqual(len(lines), 7)
                col = lines[0].index("Quote Status")
                self.assertEqual(sum(row[col] == "MISSING_QUOTE" for row in lines[1:]), 1)
                self.assertEqual(sum(row[col] == "BLOCKED_INCOMPLETE_GAME" for row in lines[1:]), 1)
                self.assertEqual(sum(row[col] == "AVAILABLE_PARTIAL_RESEARCH" for row in lines[1:]), 4)
            finally:
                wb.close()


class PreviousRunComparison(unittest.TestCase):
    def setUp(self):
        import hashlib
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.previous = Path(self.temp.name)
        self.slate = "2026-11-28"
        self.old_time = "2026-11-28T17:00:00Z"
        self.new_time = "2026-11-28T18:00:00Z"
        self.row = {"Game": GAME[1], "Market": "Spread", "Side": "Away",
                    "Release ID": fm.RELEASE_ID["R4"], "Signal Class": "Broad-market research",
                    "Line": -4, "American Odds": -105, "EV (per 1u risked)": -.02,
                    "Quote As-Of UTC": self.old_time}
        self.hash = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

    def save(self, rows):
        path = self.previous / "all_scored.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(self.row))
            w.writeheader()
            w.writerows(rows)
        manifest = self.previous / "run_manifest.json"
        manifest.write_text(json.dumps(dict(slate=self.slate, all_scored_sha256=self.hash(path))), encoding="utf-8")
        return path, manifest

    def current(self, **changes):
        return {**self.row, "Quote As-Of UTC": self.new_time, **changes}

    def test_line_price_ev_and_new_removed_signals(self):
        old = [self.row, {**self.row, "Side": "Home", "Line": 4, "EV (per 1u risked)": .03},
               {**self.row, "Release ID": fm.RELEASE_ID["R3"]}]
        path, manifest = self.save(old)
        before = self.hash(path), self.hash(manifest)
        new = [self.current(Line=-3.5, **{"EV (per 1u risked)": .04}),
               self.current(**{"Release ID": fm.RELEASE_ID["R3"], "American Odds": -110}),
               self.current(Market="Moneyline", Line=None, **{"EV (per 1u risked)": .01})]
        rows, digest = rt.compare_previous_run(self.previous, self.slate, new)
        by = {(r["Market"], r["Side"], r["Release ID"]): r for r in rows}
        a = by[("Spread","Away",fm.RELEASE_ID["R4"])]
        self.assertEqual((a["Status"],a["Signal Change"]), ("CHANGED_LINE","NEW_POSITIVE"))
        self.assertAlmostEqual(a["EV Change"], .06)
        self.assertEqual(by[("Spread","Away",fm.RELEASE_ID["R3"])]["Status"], "CHANGED_PRICE")
        b = by[("Spread","Home",fm.RELEASE_ID["R4"])]
        self.assertEqual((b["Status"],b["Signal Change"]), ("REMOVED","NO_LONGER_POSITIVE"))
        self.assertIsNone(b["Current EV"])
        self.assertIsNone(b["EV Change"])
        self.assertEqual(by[("Moneyline","Away",fm.RELEASE_ID["R4"])]["Status"], "NEW")
        self.assertEqual(digest, before[1])
        self.assertEqual((self.hash(path), self.hash(manifest)), before)

    def test_reject_wrong_slate_tampering_reversed_time_and_duplicates(self):
        path, _ = self.save([self.row])
        with self.assertRaisesRegex(rt.RuntimeInputError,"same slate"):
            rt.compare_previous_run(self.previous, "2026-11-29", [self.current()])
        with self.assertRaisesRegex(rt.RuntimeInputError,"precede"):
            rt.compare_previous_run(self.previous, self.slate, [self.row])
        with self.assertRaisesRegex(rt.RuntimeInputError,"ambiguous duplicate"):
            rt.compare_previous_run(self.previous, self.slate, [self.current(), self.current()])
        path.write_bytes(path.read_bytes()+b" ")
        with self.assertRaisesRegex(rt.RuntimeInputError,"hash mismatch"):
            rt.compare_previous_run(self.previous, self.slate, [self.current()])

@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class RuntimeScoring(unittest.TestCase):
    def test_real_mixed_board_runtime_matches_available_full_board_rows(self):
        quotes = HANDOFF / "inputs" / "2026-11-28_nba_quotes.json"
        games = json.loads(quotes.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(games), 2)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            full = rt.score(quotes, root / "full", HISTORY, as_of_utc="2026-11-28T17:17:00Z")
            partial = [g.copy() for g in games]
            target = partial[0][1]
            partial[0][10] = None
            q = root / "partial.json"
            q.write_text(json.dumps(partial), encoding="utf-8")
            mixed = rt.score(q, root / "mixed", HISTORY, as_of_utc="2026-11-28T17:17:00Z")
            key = lambda r: (r["Game"], r["Release ID"], r["Market"], r["Side"], r["Signal Class"])
            expected = {key(r): r for r in full["rows"] if not (r["Game"] == target and r["Market"] == "Total")}
            actual = {key(r): r for r in mixed["rows"]}
            self.assertEqual(set(expected), set(actual))
            for k, row in actual.items():
                old = expected[k]
                for field in ("P(Win)", "P(Push)", "P(Loss)", "EV (per 1u risked)", "Full Kelly"):
                    self.assertAlmostEqual(row[field], old[field], delta=1e-9)
                self.assertEqual(row["Original Tier"], old["Original Tier"])
                if row["Game"] == target:
                    self.assertEqual(row["Production Qualification"], "RESEARCH_ONLY_PARTIAL_BOARD")
                    self.assertIsNone(row["Adjusted Kelly"])
                    self.assertEqual(row["Native Tier Check"], "NOT_REPLAYED")
            self.assertEqual(mixed["manifest"]["partial_research_games"], 1)
            self.assertEqual(mixed["manifest"]["tier_mismatches"], 0)

    def test_available_market_tier_policy_and_native_parity(self):
        quotes = HANDOFF / "inputs" / "2026-11-28_nba_quotes.json"
        games = json.loads(quotes.read_text(encoding="utf-8"))
        v3, cfg = fm.load_v3()
        for model in ("R4", "R3"):
            native = fm.run_frozen(model, quotes, HISTORY)
            for g in games:
                fc = [row for row in native if row["Game"] == g[1]]
                for indices in ((4,5,6), (7,8), (9,10,11)):
                    partial = g.copy()
                    for i in indices:
                        partial[i] = None
                    scores = fm.score_available_markets(v3, cfg, fc[0], partial)
                    tiers = fm.available_market_tiers(model, scores)
                    for (market, side), candidate in tiers.items():
                        line = (g[4] if side == "Away" else -g[4]) if market == "Spread" else g[9]
                        selection = (g[2] if side == "Away" else g[3]) + " ML" if market == "Moneyline" else (
                            f"{g[2] if side == 'Away' else g[3]} {line:+g}" if market == "Spread" else f"{side} {line:g}")
                        match = next((row for row in fc if row["Market"] == market and row["Selection"] == selection), None)
                        self.assertEqual(candidate["tier"], match["Tier"] if match else "Pass")
                        self.assertFalse(candidate["production_authorized"])
                        self.assertIsNone(candidate["adjusted_kelly"])
                        self.assertEqual(candidate["native_tier_check"], "NOT_REPLAYED")

    def test_available_markets_match_complete_v3(self):
        v3, cfg = fm.load_v3()
        structural = dict(Model_Home_Margin=5.2, Predicted_Total=210.3,
                          Structural_Home_Win_P=.61)
        expected = fm.score_game(v3, cfg, structural, GAME)
        for mask in range(8):
            partial = GAME.copy()
            markets = (("Spread", (4, 5, 6)), ("Moneyline", (7, 8)), ("Total", (9, 10, 11)))
            keep = set()
            for i, (market, indices) in enumerate(markets):
                if mask & (1 << i):
                    keep.add(market)
                else:
                    for j in indices:
                        partial[j] = None
            actual = fm.score_available_markets(v3, cfg, structural, partial)
            self.assertEqual(actual, {k: v for k, v in expected.items() if k[0] in keep})
        partial = GAME.copy()
        partial[5] = None
        self.assertEqual(fm.score_available_markets(v3, cfg, structural, partial),
                         {k: v for k, v in expected.items() if k[0] != "Spread"})
        invalid = GAME.copy()
        invalid[10] = -50
        with self.assertRaisesRegex(ValueError, "Invalid supplied market quote"):
            fm.score_available_markets(v3, cfg, structural, invalid)

    def test_quote_free_structural_parity(self):
        quotes = HANDOFF / "inputs" / "2026-11-28_nba_quotes.json"
        games = json.loads(quotes.read_text(encoding="utf-8"))
        matchups = [(g[0], g[2], g[3]) for g in games]
        for model in ("R4", "R3"):
            with self.subTest(model=model):
                expected = {r["Game"]: r for r in fm.run_frozen(model, quotes, HISTORY)}
                actual = fm.structural_forecasts(model, HISTORY, matchups)
                self.assertEqual({r["Game"] for r in actual}, set(expected))
                for row in actual:
                    for field in ("Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P"):
                        self.assertAlmostEqual(row[field], float(expected[row["Game"]][field]), delta=1e-9)
                with self.assertRaisesRegex(ValueError, "Unknown or identical team"):
                    fm.structural_forecasts(model, HISTORY, [(games[0][0], "Unknown", games[0][3])])
                with self.assertRaisesRegex(ValueError, "unique matchups"):
                    fm.structural_forecasts(model, HISTORY, matchups + matchups)

    def test_capture_board_reproduces_the_daily_golden_fullmarket_rows(self):
        man = json.loads((GOLDEN / "MANIFEST.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            res = rt.score(GOLDEN / "inputs" / "quotes.csv", Path(d) / "run", HISTORY, date="2026-11-28",
                           verification="VERIFIED", note="native Bovada capture",
                           scored_utc=man["now_utc"].replace("+00:00", "+00:00")[:19] + "+00:00")
            got, want = read(Path(d) / "run" / "all_scored.csv"), read(GOLDEN / "expected" / "fullmarket.csv")
            from tests.test_nba_consolidated_golden import cash_reporting_reference
            want = cash_reporting_reference(want)
            self.assertEqual(len(got), len(want))
            for g, w in zip(got, want):
                self.assertEqual(list(g), list(w))
                self.assertEqual(g["Total Profit/Loss"], "UNAVAILABLE")
                self.assertEqual(g["Profit/Loss per Bet"], "UNAVAILABLE")
                self.assertEqual(g["Dunks & Threes EV"], "")
                for k in w:
                    if g[k] == w[k]:
                        continue
                    try:
                        self.assertLessEqual(abs(float(g[k]) - float(w[k])), 1e-9, (k, g[k], w[k]))
                    except ValueError:
                        self.fail(f"{k}: {g[k]!r} != {w[k]!r}")
            self.assertTrue(res["workbook"].is_file())
            self.assertEqual(res["manifest"]["production_qualified"], 3)
            self.assertEqual(res["manifest"]["tier_mismatches"], 0)

    def test_supplied_dunks_evidence_reaches_csv_and_workbook(self):
        import hashlib
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            q = root / "quotes.json"
            q.write_text(json.dumps([dict(zip(rt.FIELDS, GAME), event_id="test-event",
                                          start_utc="2026-11-28T22:00:00Z")]), encoding="utf-8")
            p = root / "dunks.json"
            p.write_text(json.dumps([dict(event_id="test-event", market="Spread", side="Away",
                line=-4, captured_utc="2026-11-28T17:00:00Z", tip_utc="2026-11-28T22:00:00Z",
                p_win=.55, p_push=.05, p_loss=.40, source_ref="synthetic-test",
                probability_method="synthetic-test")]), encoding="utf-8")
            out = root / "run"
            res = rt.score(q, out, HISTORY, as_of_utc="2026-11-28T17:17:00Z", dunks_probabilities=p)
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(res["manifest"]["dunks_probabilities_sha256"], digest)
            self.assertEqual((out / "inputs" / "dunks_probabilities.json").read_bytes(), p.read_bytes())
            rows = read(out / "all_scored.csv")
            matched = [r for r in rows if r["Dunks & Threes EV"]]
            self.assertGreater(len(matched), 0)
            self.assertEqual(res["manifest"]["dunks_matched_rows"], len(matched))
            for r in matched:
                self.assertEqual((r["Event ID"], r["Market"], r["Side"], float(r["Line"])),
                                 ("test-event", "Spread", "Away", -4))
                self.assertAlmostEqual(float(r["Dunks & Threes EV"]), .55*100/105-.40)
                self.assertIn("SUPPLIED_UNCERTIFIED", r["Dunks & Threes Status"])
            wb = load_workbook(res["workbook"], read_only=True)
            try:
                sheet = wb["All Scored"]
                data = list(sheet.values)
                col = data[0].index("Dunks & Threes EV")
                self.assertEqual(sum(r[col] is not None for r in data[1:]), len(matched))
            finally:
                wb.close()

    def test_supplied_hoops_evidence_reaches_csv_and_workbook(self):
        import hashlib
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            q = root / "quotes.json"
            q.write_text(json.dumps([dict(zip(rt.FIELDS, GAME), event_id="test-event",
                                          start_utc="2026-11-28T22:00:00Z")]), encoding="utf-8")
            p = root / "hoops.json"
            p.write_text(json.dumps([dict(event_id="test-event", market="Spread", side="Away",
                line=-4, captured_utc="2026-11-28T17:00:00Z", tip_utc="2026-11-28T22:00:00Z",
                p_win=.55, p_push=.05, p_loss=.40, source_ref="synthetic-test",
                probability_method="synthetic-test")]), encoding="utf-8")
            out = root / "run"
            res = rt.score(q, out, HISTORY, as_of_utc="2026-11-28T17:17:00Z", hoops_probabilities=p)
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(res["manifest"]["hoops_probabilities_sha256"], digest)
            self.assertEqual((out / "inputs" / "hoops_probabilities.json").read_bytes(), p.read_bytes())
            rows = read(out / "all_scored.csv")
            self.assertTrue(all(r["Dunks & Threes EV"] == "" for r in rows))
            matched = [r for r in rows if r["Hoops EV"]]
            self.assertGreater(len(matched), 0)
            self.assertEqual(res["manifest"]["hoops_matched_rows"], len(matched))
            for r in matched:
                self.assertEqual((r["Event ID"], r["Market"], r["Side"], float(r["Line"])),
                                 ("test-event", "Spread", "Away", -4))
                self.assertAlmostEqual(float(r["Hoops EV"]), .55*100/105-.40)
                self.assertIn("SUPPLIED_UNCERTIFIED", r["Hoops Status"])
            wb = load_workbook(res["workbook"], read_only=True)
            try:
                sheet = wb["All Scored"]
                data = list(sheet.values)
                col = data[0].index("Hoops EV")
                self.assertEqual(sum(r[col] is not None for r in data[1:]), len(matched))
            finally:
                wb.close()

    def test_manual_json_reproduces_the_handoff_figures(self):
        from tests.test_nba_fullmarket import CHATGPT_REPORTED
        with tempfile.TemporaryDirectory() as d:
            res = rt.score(HANDOFF / "inputs" / "2026-11-28_nba_quotes.json", Path(d) / "run", HISTORY,
                           as_of_utc="2026-11-28T17:17:00Z")
            rows = [r for r in res["rows"] if r["Signal Class"].startswith("Original")]
            got = {(r["Model Name"][:2], r["Betline"].rsplit(" (", 1)[0]): r for r in rows}
            self.assertEqual(set(got), set(CHATGPT_REPORTED))
            for key, (ev, fk) in CHATGPT_REPORTED.items():
                self.assertAlmostEqual(got[key]["EV (per 1u risked)"], ev, delta=0.00005)
                self.assertAlmostEqual(got[key]["Full Kelly"], fk, delta=0.00005)
            self.assertEqual({r["Evidence Category"] for r in res["rows"]}, {"B. Provisional"})
            self.assertEqual({r["Tip CT"] for r in res["rows"]}, {"UNKNOWN (not supplied)"})
            prod = {r["Release ID"] for r in res["rows"] if r["Production Qualification"].startswith("PRODUCTION")}
            self.assertEqual(prod, {fm.RELEASE_ID["R4"]})       # R3 never production


@unittest.skipUnless(IN_PACKAGE, "only inside an exported NBA_SCORING_RUNTIME package")
class InsidePackage(unittest.TestCase):
    def test_package_verifies(self):
        res = rt.verify_package(PACKAGE_ROOT)
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["unlisted_files"], [])


@unittest.skipUnless(IN_GIT and not IN_PACKAGE, "exporter runs from the repository")
class Exporter(unittest.TestCase):
    def test_export_extract_verify_and_tamper(self):
        from gambling.pipeline import nba_export as ex
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            res = ex.export(d / "out", history=HISTORY, allow_dirty=True)
            zpath = Path(res["zip"])
            self.assertEqual((d / "out" / "NBA_SCORING_RUNTIME.zip.sha256").read_text().split()[0], res["sha256"])
            with zipfile.ZipFile(zpath) as z:
                names = z.namelist()
                man = json.loads(z.read("NBA_SCORING_RUNTIME/PACKAGE_MANIFEST.json"))
                z.extractall(d / "x")
            self.assertFalse([n for n in names if ex.FORBIDDEN.search(n.split("/", 1)[1])
                              and "/data_nba/history/" not in n])
            self.assertEqual(man["history"]["sha256"], "f078a724a407f4bc9af67b77cf9d705dc60233e88918ce3e0af63cf707f3c775")
            self.assertEqual(man["history"]["last_date"], "2026-11-27")
            self.assertEqual(man["releases"]["R3"]["manifest_sha256"], fm.PINNED_MANIFEST["R3"])
            frozen = [f for f in man["files"] if f["frozen"]]
            self.assertTrue(frozen)
            for f in frozen:     # original bytes preserved
                self.assertEqual(f["sha256"], fm._sha(PACKAGE_ROOT / f["path"]), f["path"])
            root = d / "x" / "NBA_SCORING_RUNTIME"
            ok = subprocess.run([sys.executable, str(root / "nba_runtime.py"), "verify"], cwd=root,
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            target = root / "legacy_models" / "nba_r3" / "data" / "v27_coefficients.json"
            target.write_bytes(target.read_bytes() + b" ")
            bad = subprocess.run([sys.executable, str(root / "nba_runtime.py"), "verify"], cwd=root,
                                 capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1)
            self.assertIn("legacy_models/nba_r3/data/v27_coefficients.json", bad.stdout)
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
