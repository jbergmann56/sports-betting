import importlib.util
"""NCAAFB sealed-run rows, ticket linking and 4W/YTD cash cells (synthetic fixtures only; no account data)."""
import csv
import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.accounts import ncaafb_rows
from gambling.accounts.sheet_links import classify, load_sheet_rows
from gambling.accounts.cash_windows import FIELDS as FIELDS_W, HEADERS as HEADERS_W
from gambling.betsheets.ncaafb import cash_view

P6 = "NCAAFB_JOINT_ANALOG_P6_20261219_V1"
P7 = "NCAAFB_P7_JOINT_TILT_20261219_V1"
START = "2026-12-22T22:30:00+00:00"
FIELDS = ["matchup", "market", "side", "line", "odds", "model_version", "tier", "segment", "p_win", "p_push", "ev",
          "numeric_score_status", "event_id", "start_utc", "quote_id", "quote_status", "quote_as_of_utc", "score_utc",
          "conditional_probability"]
FIRST = {"NCAAFB": datetime(2026, 12, 19, tzinfo=timezone.utc)}


def ledger_row(model=P6, ev="0.10", odds="320", score="2026-12-22T13:00:18+00:00", **kw):
    row = dict(matchup="Toledo @ Georgia Southern", market="Moneyline", side="Away", line="", odds=odds,
               model_version=model, tier="Research only", segment="", p_win="0.3", p_push="0", ev=ev,
               numeric_score_status="SCORED_EV" if ev else "EVALUATED_NO_PROBABILITY", event_id="500", start_utc=START,
               quote_id="Q1", quote_status="OFFERED_PREGAME", quote_as_of_utc="2026-12-22T13:00:03+00:00",
               score_utc=score, conditional_probability="")
    row.update(kw)
    return row


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def make_run(root, day, run, rows, layout="daily_betsheet", seal=True):
    folder = Path(root) / "daily" / "NCAAFB" / day / run
    sheet = folder / layout if layout != "." else folder
    sheet.mkdir(parents=True)
    with open(sheet / "all.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    (sheet / "extra.json").write_text("{}", encoding="utf-8")
    if seal:
        name = "receipt.json" if layout != "." else "run_receipt.json"
        (sheet / name).write_text(json.dumps({
            "selection_utc": "2026-12-22T13:00:11+00:00",
            "files": {"all.csv": sha(sheet / "all.csv"), "extra.json": sha(sheet / "extra.json")}}), encoding="utf-8")
    return sheet


def ticket(**kw):
    leg = {"event_id": 500, "event_date": START, "period": "Game"}
    t = dict(bovada_reference="T1", placed_utc="2026-12-22T15:00:00+00:00", settled_utc="2026-12-23T03:00:00+00:00",
             ticket_status="SETTLED", bet_type="Single", sport="NCAAFB", market="Moneyline", is_live=0,
             away="Toledo", home="Georgia Southern", selection="Toledo", direction="Away", price_american=320.0,
             risk_cents=1000, net_pnl_cents=3200, result="WIN", period="Game", legs_json=json.dumps([leg]))
    t.update(kw)
    return t


class SealedRows(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_seal_states(self):
        intact = make_run(self.root, "2026-12-22", "R1", [ledger_row()])
        self.assertEqual(ncaafb_rows.seal_status(intact, "receipt.json"), "INTACT")
        (intact / "extra.json").write_text('{"x":1}', encoding="utf-8")
        self.assertEqual(ncaafb_rows.seal_status(intact, "receipt.json"), "MODIFIED")
        (intact / "extra.json").unlink()
        self.assertEqual(ncaafb_rows.seal_status(intact, "receipt.json"), "MODIFIED")
        self.assertEqual(ncaafb_rows.seal_status(intact, "missing.json"), "UNSEALED")
        unsealed = make_run(self.root, "2026-12-22", "R2", [ledger_row()], seal=False)
        self.assertEqual(ncaafb_rows.seal_status(unsealed, "receipt.json"), "UNSEALED")

    def test_both_layouts_load_and_keep_the_receipt_start(self):
        make_run(self.root, "2026-12-22", "R1", [ledger_row()])
        make_run(self.root, "2026-12-21", "R0", [ledger_row()], layout=".")
        rows, seals = ncaafb_rows.load_rows(self.root)
        self.assertEqual(sorted(seals.values()), ["INTACT", "INTACT"])
        self.assertEqual(len(rows), 2)
        r = next(x for x in rows if x["_run_key"].endswith("daily_betsheet"))
        self.assertEqual((r["sport"], r["away"], r["home"], r["model_release_id"], r["original_tier"]),
                         ("NCAAFB", "Toledo", "Georgia Southern", P6, "Research only"))
        self.assertEqual((r["ev"], r["_started"], r["_seal"]), ("0.10", "2026-12-22T13:00:11+00:00", "INTACT"))

    def test_unscored_ev_is_never_carried(self):
        make_run(self.root, "2026-12-22", "R1", [ledger_row(ev="", p_win="0.9")])
        (row,), _ = ncaafb_rows.load_rows(self.root)
        self.assertIsNone(row["ev"])
        self.assertIsNone(row["p_win"])

    def test_missing_scoring_database_still_reads_runs(self):
        make_run(self.root, "2026-12-22", "R1", [ledger_row()])
        import sqlite3
        db = self.root / "g.sqlite"
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE pipeline_runs (run_key, sport, run_dir, started_utc)")
        con.execute("CREATE TABLE pipeline_sheet_rows (run_key, row_no, quote_id, model_release_id, row_json)")
        con.commit()
        con.close()
        rows, seals = load_sheet_rows(db, self.root, ("NCAAFB",))
        self.assertEqual(len(rows), 1)
        self.assertEqual(list(seals.values()), ["INTACT"])


class Linking(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def link(self, rows_by_run, **ticket_kw):
        for n, (day, rows, kw) in enumerate(rows_by_run, 1):
            make_run(self.root, day, f"R{n}", rows, **kw)
        rows, _ = ncaafb_rows.load_rows(self.root)
        return classify(ticket(**ticket_kw), rows, FIRST)

    def test_exact_signal(self):
        (lk,) = self.link([("2026-12-22", [ledger_row()], {})])
        self.assertEqual((lk["attribution_class"], lk["reason_code"], lk["release_id"], lk["segment"]),
                         ("SHEET_SIGNAL_EXACT", "SIGNAL_EXACT", P6, "Research only"))
        self.assertEqual((lk["archive_status"], lk["chronology"], lk["row_source"]), ("INTACT", "VERIFIED", "SEALED_FILE"))

    def test_price_difference_is_flagged_not_dropped(self):
        (lk,) = self.link([("2026-12-22", [ledger_row()], {})], price_american=300.0)
        self.assertEqual(lk["attribution_class"], "SHEET_SIGNAL_PRICE_DIFF")

    def test_each_release_view_is_credited_once_with_one_primary(self):
        links = self.link([("2026-12-22", [ledger_row(P6), ledger_row(P7, ev="0.05")], {})])
        self.assertEqual({lk["release_id"] for lk in links}, {P6, P7})
        self.assertEqual(len(links), 2)

    def test_latest_run_before_placement_gets_the_credit(self):
        early = ledger_row(odds="300", score="2026-12-22T10:00:00+00:00", quote_as_of_utc="2026-12-22T09:59:00+00:00")
        late = ledger_row(odds="320")
        links = self.link([("2026-12-22", [early], {}), ("2026-12-22", [late], {})])
        self.assertEqual([lk["price_scored"] for lk in links], [320.0])

    def test_scored_after_placement_is_not_pre_bet_evidence(self):
        (lk,) = self.link([("2026-12-22", [ledger_row()], {})], placed_utc="2026-12-22T12:00:00+00:00")
        self.assertEqual((lk["attribution_class"], lk["reason_code"]), ("NOT_ON_SHEET", "SCORED_AFTER_PLACEMENT"))

    def test_placed_before_first_sealed_run(self):
        (lk,) = self.link([("2026-12-22", [ledger_row()], {})], placed_utc="2026-12-01T12:00:00+00:00")
        self.assertEqual(lk["reason_code"], "PRE_ARCHIVE")

    def test_modified_run_gives_no_strict_link(self):
        sheet = make_run(self.root, "2026-12-22", "R1", [ledger_row()])
        (sheet / "extra.json").write_text('{"x":1}', encoding="utf-8")
        rows, _ = ncaafb_rows.load_rows(self.root)
        (lk,) = classify(ticket(), rows, FIRST)
        self.assertEqual((lk["reason_code"], lk["archive_status"]), ("SEAL_BROKEN", "MODIFIED"))

    def test_row_without_probability_is_unattributed_not_against_model(self):
        (lk,) = self.link([("2026-12-22", [ledger_row(ev="")], {})])
        self.assertEqual((lk["attribution_class"], lk["reason_code"]), ("SHEET_SCORED_NOT_SIGNAL", "MISSING_PROBABILITY"))

    def test_negative_ev_row_is_against_model(self):
        (lk,) = self.link([("2026-12-22", [ledger_row(ev="-0.04")], {})])
        self.assertEqual(lk["reason_code"], "AGAINST_MODEL_EV")

    def test_different_side_or_line_is_not_linked(self):
        (lk,) = self.link([("2026-12-22", [ledger_row()], {})], direction="Home", selection="Georgia Southern")
        self.assertEqual(lk["reason_code"], "MISMATCHED_LINE_OR_SIDE")

    def test_parlay_is_never_linked(self):
        (lk,) = self.link([("2026-12-22", [ledger_row()], {})], bet_type="Parlay")
        self.assertEqual(lk["attribution_class"], "MULTI_LEG")


def window_context(links, end="2026-12-22T16:00:00+00:00"):
    return {"run_id": 7, "sheet_links": {
        "accounts_run_id": 7, "link_run_id": 3, "spans": [("2026-01-01T00:00:00+00:00", end)], "links": links}}


def settled(release, settled_utc, cents, market="Moneyline", segment="Research only", ref="A"):
    return dict(release_id=release, market=market, segment=segment, settled_utc=settled_utc, cents=cents,
                stake=10.0, pnl=cents / 100, bovada_reference=ref)


class CashCells(unittest.TestCase):
    def rows(self):
        return [dict(ledger_row(), **{"tier": "Research only"}), dict(ledger_row(P7, ev="-0.1"))]

    def test_windows_count_only_the_rows_own_cohort(self):
        actual = window_context([
            settled(P6, "2026-12-10T03:00:00+00:00", 3200), settled(P6, "2026-12-21T20:00:00+00:00", -1000, ref="B"),
            settled(P7, "2026-12-10T03:00:00+00:00", 9999, ref="C"),
            settled(P6, "2026-12-10T03:00:00+00:00", 500, market="Spread", ref="D")])
        w = cash_view.row_windows(actual, self.rows()[0])
        self.assertEqual((w["4w_status"], w["4w_bets"], w["4w_pnl"]), ("VERIFIED", 1, 32.0))
        self.assertEqual((w["ytd_status"], w["ytd_bets"], w["ytd_pnl"]), ("VERIFIED_TRACKED", 2, 22.0))  # 2026 tracked start

    def test_a_row_without_a_positive_ev_has_no_cash(self):
        w = cash_view.row_windows(window_context([settled(P7, "2026-12-10T03:00:00+00:00", 100)]), self.rows()[1])
        self.assertEqual((w["4w_status"], w["ytd_status"]), ("NOT_APPLICABLE", "NOT_APPLICABLE"))
        self.assertIsNone(w["ytd_pnl"])

    def test_no_linked_ticket_is_a_dash_not_zero(self):
        w = cash_view.row_windows(window_context([]), self.rows()[0])
        self.assertEqual((w["4w_status"], w["ytd_status"]), ("NO_VERIFIED_LINKS", "NO_VERIFIED_LINKS"))
        self.assertIsNone(w["ytd_pnl"])

    def test_incomplete_coverage_blocks_figures(self):
        actual = window_context([settled(P6, "2026-12-10T03:00:00+00:00", 3200)])
        actual["sheet_links"]["spans"] = [("2026-12-01T00:00:00+00:00", "2026-12-22T16:00:00+00:00")]
        w = cash_view.row_windows(actual, self.rows()[0])
        self.assertEqual(w["ytd_status"], "INCOMPLETE_COVERAGE")
        self.assertIsNone(w["ytd_pnl"])

    def test_missing_database_leaves_every_cell_empty_and_never_raises(self):
        rows, summary = cash_view.apply(self.rows(), Path("/nonexistent/accounts.sqlite"))
        self.assertEqual(summary["status"], "ACCOUNTS_DB_NOT_FOUND")
        for r in rows:
            self.assertIsNone(cash_view.cell(r, "four"))
            self.assertIsNone(cash_view.cell(r, "year"))
            self.assertEqual(r["cash_attribution_status"] if "cash_attribution_status" in r else None, None)

    def test_blocked_link_run_leaves_cells_empty(self):
        actual = window_context([settled(P6, "2026-12-10T03:00:00+00:00", 3200)])
        actual["sheet_links"]["blocked"] = "RELINK_REQUIRED"
        w = cash_view.row_windows(actual, self.rows()[0])
        self.assertEqual(w["ytd_status"], "RELINK_REQUIRED")

    def test_tracked_ytd_status_is_shown(self):
        row = dict(self.rows()[0])
        w = dict.fromkeys(FIELDS_W)
        w.update({"ytd_status": "VERIFIED_TRACKED", "ytd_bets": 1, "ytd_pnl": -3.0, "4w_status": "NO_VERIFIED_LINKS"})
        row.update({h: w[k] for h, k in zip(HEADERS_W, FIELDS_W)})
        self.assertEqual(cash_view.cell(row, "year"), {"bets": 1, "pnl": -3.0})
        self.assertIsNone(cash_view.cell(row, "four"))

    def test_cell_reads_verified_windows_only(self):
        actual = window_context([settled(P6, "2026-12-10T03:00:00+00:00", 3200)])
        row = dict(self.rows()[0])
        w = cash_view.row_windows(actual, row)
        from gambling.accounts.cash_windows import FIELDS, HEADERS
        row.update({h: w[k] for h, k in zip(HEADERS, FIELDS)})
        self.assertEqual(cash_view.cell(row, "four"), {"bets": 1, "pnl": 32.0})
        self.assertEqual(cash_view.cell(row, "year"), {"bets": 1, "pnl": 32.0})


class WorkbookDatapoints(unittest.TestCase):
    def test_report_tables_state_cohorts_and_coverage(self):
        actual = window_context([settled(P6, "2026-12-10T03:00:00+00:00", 3200)])
        original = cash_view.load
        cash_view.load = lambda db: (actual, "LINK_RUN_READ")
        try:
            rows = [dict(ledger_row(), tier="Research only", segment="Research only"), ledger_row(P7, ev="-0.1")]
            tables = cash_view.report_tables(rows, None)
        finally:
            cash_view.load = original
        cohorts = tables[cash_view.CASH_SHEET]
        self.assertEqual(len(cohorts), 1)
        self.assertEqual((cohorts[0]["Release"], cohorts[0]["YTD bets"], cohorts[0]["YTD P&L ($)"]), (P6, 1, 32.0))
        self.assertEqual(cohorts[0]["4W status"], "VERIFIED")
        self.assertEqual(tables[cash_view.COVERAGE_SHEET][-1]["Attribution class"], "NOTE")

    def test_report_tables_without_a_database_say_why(self):
        tables = cash_view.report_tables([ledger_row()], Path("/nonexistent/accounts.sqlite"))
        self.assertEqual(tables[cash_view.CASH_SHEET][0]["YTD status"], "ACCOUNTS_DB_NOT_FOUND")

    def test_workbook_writes_typed_cash_cells_and_both_sheets(self):
        from openpyxl import load_workbook
        from gambling.betsheets.ncaafb_workbook import write_workbook
        cols = ["Time CT", "Bet", "Model", "EV", "4W bets", "4W P&L ($)", "YTD bets", "YTD P&L ($)", "4W coverage"]
        rows = [{"Time CT": None, "Bet": "x", "Model": "Phase 6", "EV": 0.1, "4W bets": "", "4W P&L ($)": "",
                 "YTD bets": "1", "YTD P&L ($)": "-3.0", "4W coverage": "NO_VERIFIED_LINKS"}]
        export = {"columns": cols, "rows": rows, "reports": {
            cash_view.CASH_SHEET: [{"Release": "r", "YTD bets": 1}],
            cash_view.COVERAGE_SHEET: [{"Attribution class": "NOTE", "Reason": "n", "Tickets": None}]}}
        with tempfile.TemporaryDirectory() as d:
            path = write_workbook({}, export, {"k": "v"}, Path(d) / "w.xlsx")
            wb = load_workbook(path)
        sheet = wb["Positive EV"]
        header = [c.value for c in sheet[1]]
        values = dict(zip(header, [c.value for c in sheet[2]]))
        self.assertEqual((values["YTD bets"], values["YTD P&L ($)"]), (1, -3.0))
        self.assertIsNone(values["4W bets"])
        self.assertIn(cash_view.CASH_SHEET, wb.sheetnames)
        self.assertIn(cash_view.COVERAGE_SHEET, wb.sheetnames)


class ModelComparisonSheets(unittest.TestCase):
    def rows(self):
        from gambling.betsheets.ncaafb.r13_contract_audit import KEY
        base = dict(matchup="A @ B", market="Moneyline", side="Away", line="", odds="320", tip="2026-12-22 12:30 CT",
                    quote_source="Bovada", event_id="e1", quote_id="q1", quote_as_of_utc="2026-12-22T13:00:03+00:00",
                    published_spplus_status="NORMALIZED_UNVERIFIED", published_spplus_board_second_probability="0.30",
                    published_spplus_board_second_margin="-6", published_spplus_ml_ev_research="0.20")
        for k in KEY:
            base.setdefault(k, "x")
        return [dict(base, model_version=P6, ev="0.10", p_win="0.28", numeric_score_status="SCORED_EV"),
                dict(base, model_version=P7, ev="-0.05", p_win="0.24", numeric_score_status="SCORED_EV"),
                dict(base, model_version="EXISTING-W8PLUS-ML-UNCHANGED", ev="", p_win="",
                     numeric_score_status="EVALUATED_NO_PROBABILITY", status_reason="Original ML eligibility not met")]

    def test_comparison_keeps_every_role_status_and_blank_is_not_zero(self):
        from gambling.betsheets.ncaafb import model_comparison as mc
        table = mc.comparison(self.rows())
        row = table[0]
        self.assertEqual((row["Phase 6 EV"], row["Phase 7 EV"]), (0.10, -0.05))
        self.assertIsNone(row["ML rule EV"])
        self.assertIn("eligibility not met", row["ML rule status"])
        self.assertEqual(row["Champion status"], "NO_ROW_FOR_CONTRACT")
        self.assertEqual((row["Models scored"], row["Models positive"], row["Agreement"]), (2, 1, "MIXED"))

    def test_pinned_release_ids_match_the_research_stack_when_available(self):
        try:
            from gambling.betsheets.ncaafb import morning_report
        except ImportError:
            self.skipTest("research stack (numpy) not installed")
        from gambling.betsheets.ncaafb import model_comparison as mc
        self.assertEqual(mc.RESEARCH, morning_report.RESEARCH)

    def test_benchmark_is_separate_and_hides_mismatched_forecasts(self):
        from gambling.betsheets.ncaafb import model_comparison as mc
        row = mc.benchmark(self.rows())[0]
        self.assertAlmostEqual(row["Phase 6 p_win − SP+"], -0.02)
        self.assertIsNone(row["ML rule p_win"])
        rows = [dict(r, published_spplus_status="TIME_OR_FORECAST_MISMATCH") for r in self.rows()]
        row = mc.benchmark(rows)[0]
        self.assertIsNone(row["SP+ win probability"])
        self.assertIsNone(row["Phase 6 p_win − SP+"])


class MasterSheet(unittest.TestCase):
    def test_standard_columns_in_order_and_dashes_with_reasons(self):
        from gambling.betsheets.ncaafb import master_sheet as ms
        rows, _ = cash_view.apply([dict(ledger_row(), ev="0.1", numeric_score_status="SCORED_EV", event_id="e1",
                                        side="Away", odds="320", production="NO", tier="Research only")], None)
        table = ms.table(rows, [], None)
        self.assertEqual(list(table[0])[:24], list(ms.STANDARD))
        row = table[0]
        self.assertEqual((row["Adjusted Kelly"], row["Qualification"], row["Signal Status"]), (ms.DASH, "Research", "NO_PRIOR_RUN"))
        self.assertEqual(row["Bet Status"], "UNKNOWN: ACCOUNTS_DB_NOT_FOUND")
        self.assertEqual(table[-1]["Matchup"], "NOTE")
        self.assertIn("joint portfolio optimizer", table[-1]["Selection"])

    def test_non_positive_and_unscored_rows_are_excluded(self):
        from gambling.betsheets.ncaafb import master_sheet as ms
        rows = [dict(ledger_row(), ev="-0.1", numeric_score_status="SCORED_EV"),
                dict(ledger_row(), ev="", numeric_score_status="EVALUATED_NO_PROBABILITY")]
        self.assertEqual(len(ms.table(rows, [], None)), 1)  # only the NOTE row

    def test_combined_projection_rejects_reordered_quotes_and_handles_no_positive(self):
        from gambling.betsheets.ncaafb import master_sheet as ms
        source = dict(ledger_row(), quote_id="a", ev="-0.1", numeric_score_status="SCORED_EV")
        row = dict(quote_id="b", EV=-0.1, model_version=source["model_version"])
        export = dict(rows=[row], columns=["EV"], consensus_indices=[])
        with self.assertRaisesRegex(ValueError, "ledger order"):
            ms.combined([source], [], None, export)
        row["quote_id"] = "a"
        export["columns"] = ["EV"]
        result = ms.combined([source], [], None, export)
        self.assertEqual(len(result[ms.SHEET]), 1)
        self.assertEqual(row[ms.CONSENSUS], "No")
        self.assertEqual(row["Bet Status"], "UNKNOWN: ACCOUNTS_DB_NOT_FOUND")

    def test_removed_signal_is_listed_with_dashes(self):
        from gambling.betsheets.ncaafb import master_sheet as ms
        change = dict(event_id="e9", matchup="A @ B", market="Moneyline", side="Away", model=P6, change="PRICE",
                      signal="DROPPED_POSITIVE", old_line="", line="", old_odds="300", odds="250", old_ev="0.2", ev="-0.01")
        rows = ms.table([], [change], None)
        self.assertEqual(len(rows), 2)  # REMOVED row and the NOTE row
        self.assertEqual((rows[0]["Signal Status"], rows[0]["Adjusted Kelly"], rows[0]["Qualification"]), ("REMOVED", ms.DASH, "Pass"))
        self.assertEqual(ms.removed_rows([change], {("e9", "Moneyline", "Away", P6)}), [])

    def test_signal_and_bet_status_rules(self):
        from gambling.betsheets.ncaafb import master_sheet as ms
        row = dict(event_id="e1", market="Moneyline", side="Away", model_version=P6, line="", odds="320",
                   quote_as_of_utc="2026-12-22T13:00:00+00:00")
        key = dict(event_id="e1", market="Moneyline", side="Away", model=P6)
        self.assertEqual(ms.signal_status(row, [dict(key, signal="NEW_POSITIVE", change="ADDED")]), "NEW")
        self.assertEqual(ms.signal_status(row, [dict(key, signal="STILL_POSITIVE", change="PRICE")]), "CHANGED")
        self.assertEqual(ms.signal_status(row, [dict(key, signal="STILL_POSITIVE", change="UNCHANGED")]), "EXISTING")
        tickets = {("e1", "Moneyline", "Away"): [dict(ticket_status="SETTLED", result="LOSS", line_placed=None, price_placed=425.0)]}
        self.assertEqual(ms.bet_status(row, tickets, "2026-12-22T16:00:00+00:00", "x"), "SETTLED_LOSS (bet at +425)")
        self.assertEqual(ms.bet_status(row, {}, "2026-12-22T16:00:00+00:00", "x"), "NOT_BET")


class RunSeal(unittest.TestCase):
    def test_seal_detects_later_change_and_never_raises(self):
        import tempfile
        from pathlib import Path as P
        from gambling import cli
        from gambling.pipeline import run_archive
        with tempfile.TemporaryDirectory() as d:
            run = P(d)
            (run / "daily_betsheet").mkdir()
            (run / "daily_betsheet" / "all.csv").write_text("a\n1\n", encoding="utf-8")
            cli._seal_ncaafb_run(run)
            self.assertEqual(run_archive.verify(run)["status"], "INTACT")
            (run / "daily_betsheet" / "all.csv").write_text("a\n2\n", encoding="utf-8")
            self.assertEqual(run_archive.verify(run)["status"], "MODIFIED")
        cli._seal_ncaafb_run(P(d) / "missing")  # must not raise


class RefreshErrorRecord(unittest.TestCase):
    @unittest.skipUnless(__import__('importlib').util.find_spec('numpy'), 'numpy not installed (offline CI)')
    def test_failed_publication_leaves_the_cause_in_the_run_folder(self):
        import argparse, importlib.util, tempfile
        from pathlib import Path as P
        from unittest import mock
        from gambling import cli
        with tempfile.TemporaryDirectory() as d:
            run = P(d)
            args = argparse.Namespace(replay=None, include_phases=True)
            with mock.patch("gambling.betsheets.ncaafb.bowls.refresh", return_value={"output": str(run), "status": "OK"}), \
                    mock.patch("gambling.betsheets.ncaafb.morning_phases.publish_daily", side_effect=ValueError("boom")):
                try:
                    rc = cli.cmd_ncaafb_refresh(args, None)
                except ImportError as exc:
                    self.skipTest(f"optional dependency missing: {exc}")
            self.assertEqual(rc, cli.EXIT_CHECK_FAILED)
            self.assertIn("boom", (run / "refresh_error.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
