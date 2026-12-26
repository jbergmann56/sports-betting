"""NCAABB master_betsheet_pos_ev parity extension (2026-12-26): vetted T-Rank/cash/note keys, separate 4W and
Tracked YTD columns, conditional-probability basis, zero lines, UTC sort and ``payload_only``. Synthetic rows only.

Run: python -m unittest tests.test_ncaabb_master_parity
"""
from __future__ import annotations

import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.ncaabb import master_sheet as ms

BASE = dict(
    sport="NCAABB", event_id="SYN0001", start_time_utc="2026-12-30T23:00:00+00:00",
    start_time_ct="2026-12-30 05:00 PM CT", away="Alpha", home="Beta", market="Spread", side="Away",
    selection="Alpha", line="-3.5", american_odds="-110", bookmaker="Bovada", quote_status="OFFERED_PREGAME",
    model_release_id="SYN_RELEASE", release_role="", release_wager_authorized="", recorded_role="CHAMPION",
    original_tier="Lean", ev_basis="UNCONDITIONAL", p_win="0.55", p_push="0.02", ev="0.01",
    full_kelly="0.01", adjusted_kelly="0.005", adjusted_kelly_method="SYN", status="QUALIFIED_NOT_WAGER_AUTHORIZED",
    new_vs_previous="NEW",
)
CASH = dict(external_ev="0.012", four_bets="4", four_pnl="-12.5", year_bets="20", year_pnl="42.5",
            cash_start="2026-09-20", cash_as_of="2026-12-24", history_note="verified windows",
            comparison_note="similar tickets, retrospective")


def one(**over) -> dict:
    return ms.build([{**BASE, **over}])[0]


class Layout(unittest.TestCase):
    def test_original_24_columns_and_additions_keep_order_and_new_columns_append(self):
        self.assertEqual(ms.LABELS[:len(ms.STANDARD)], ms.STANDARD)
        self.assertEqual(len(ms.STANDARD), 24)
        self.assertEqual(ms.LABELS[24:24 + len(ms.NCAABB_ADDITIONS)], ms.NCAABB_ADDITIONS)
        self.assertEqual(ms.LABELS[-len(ms.COMMON_ADDITIONS):], ms.COMMON_ADDITIONS)
        self.assertEqual(ms.COMMON_ADDITIONS[:8], ["4W Bets", "4W P&L", "Tracked YTD Bets", "Tracked YTD P&L",
                                                    "Verified Start", "History Note", "Research Comparisons",
                                                    "Original Row Status"])
        self.assertEqual(len(set(ms.LABELS)), len(ms.LABELS))


class VettedCashAndTRank(unittest.TestCase):
    def test_vetted_keys_fill_real_values(self):
        row = one(**CASH)
        self.assertEqual(row["External baseline EV (T-Rank)"], 0.012)
        self.assertEqual((row["Actual Cash P&L"], row["Historical Bet Count"]), (42.5, 20))
        self.assertAlmostEqual(row["Cash P&L per Bet"], 2.125)
        self.assertEqual(row["P&L Current To"], "2026-12-24")
        self.assertEqual((row["4W Bets"], row["4W P&L"]), (4, -12.5))
        self.assertEqual((row["Tracked YTD Bets"], row["Tracked YTD P&L"]), (20, 42.5))
        self.assertEqual(row["Verified Start"], "2026-09-20")
        self.assertEqual(row["History Note"], "verified windows")

    def test_missing_keys_are_dash_never_zero(self):
        row = one()
        for col in ("External baseline EV (T-Rank)", "Actual Cash P&L", "Cash P&L per Bet", "Historical Bet Count",
                    "P&L Current To", "4W Bets", "4W P&L", "Tracked YTD Bets", "Tracked YTD P&L", "Verified Start",
                    "History Note", "Research Comparisons", "Original Row Status"):
            self.assertEqual(row[col], ms.DASH, col)

    def test_real_zero_pnl_is_kept_not_dashed(self):
        row = one(year_bets="3", year_pnl="0")
        self.assertEqual((row["Tracked YTD P&L"], row["Cash P&L per Bet"]), (0.0, 0.0))

    def test_invalid_values_are_dashed(self):
        row = one(four_bets="2.5", four_pnl="nan", year_bets="-1", year_pnl="abc", external_ev="inf",
                  cash_as_of="not-a-date")
        for col in ("4W Bets", "4W P&L", "Tracked YTD Bets", "Tracked YTD P&L", "Actual Cash P&L",
                    "External baseline EV (T-Rank)", "P&L Current To", "Cash P&L per Bet"):
            self.assertEqual(row[col], ms.DASH, col)

    def test_zero_tickets_with_nonzero_dollars_shows_neither(self):
        row = one(year_bets="0", year_pnl="10")
        self.assertEqual((row["Tracked YTD Bets"], row["Tracked YTD P&L"]), (ms.DASH, ms.DASH))

    def test_start_before_2026_09_19_blocks_ytd_cash(self):
        row = one(**{**CASH, "cash_start": "2026-09-18"})
        for col in ("Verified Start", "Tracked YTD Bets", "Tracked YTD P&L", "Actual Cash P&L"):
            self.assertEqual(row[col], ms.DASH, col)
        self.assertEqual(row["4W Bets"], 4)  # the independent four-week window is untouched

    def test_as_of_before_start_is_dashed(self):
        self.assertEqual(one(**{**CASH, "cash_as_of": "2026-09-01"})["P&L Current To"], ms.DASH)

    def test_comparison_text_is_labelled_research(self):
        self.assertEqual(one(**CASH)["Research Comparisons"], "Research only: similar tickets, retrospective")
        self.assertEqual(one(comparison_note="Research comparison: x")["Research Comparisons"],
                         "Research comparison: x")


class NoInference(unittest.TestCase):
    def test_bet_status_never_inferred(self):
        row = one(**CASH, original_row_status="ORIGINAL", bet_status="PLACED", new_vs_previous="NEW")
        self.assertEqual(row["Bet Status"], ms.DASH)

    def test_original_row_status_only_from_explicit_key(self):
        self.assertEqual(one(**CASH)["Original Row Status"], ms.DASH)  # comparison_note present, no inference
        self.assertEqual(one(original_row_status="ORIGINAL_FROZEN")["Original Row Status"], "ORIGINAL_FROZEN")

    def test_blocked_or_unverified_never_becomes_approved(self):
        for status in ("BLOCKED", "UNVERIFIED_QUOTE", "UNSCORED"):
            self.assertEqual(one(release_wager_authorized="True", status=status)["Qualification"],
                             "Blocked/unverified (not wager-authorized)", status)
        self.assertEqual(one(release_wager_authorized="True", original_row_status="BLOCKED")["Qualification"],
                         "Blocked/unverified (not wager-authorized)")
        # the flag alone (this row's status is QUALIFIED_NOT_WAGER_AUTHORIZED) must not promote it
        self.assertEqual(one(release_wager_authorized="True")["Qualification"], "Qualified, not wager-authorized")
        self.assertEqual(one(release_wager_authorized="True", status="PRODUCTION_QUALIFIED")["Qualification"],
                         "Production-qualified")


class ConditionalProbability(unittest.TestCase):
    def test_conditional_loss_not_derived(self):
        row = one(probability_basis="conditional", p_win="0.6", p_push="0.05", p_loss="")
        self.assertEqual(row["Probability Basis"], "CONDITIONAL")
        self.assertEqual(row["P(win)"], 0.6)
        self.assertEqual(row["P(loss)"], ms.DASH)  # NOT 1-0.6-0.05
        self.assertEqual(row["P(push)"], 0.05)

    def test_conditional_uses_supplied_loss_and_never_assumes_push_zero(self):
        row = one(probability_basis="conditional", p_win="0.6", p_loss="0.4", p_push="")
        self.assertEqual((row["P(loss)"], row["P(push)"]), (0.4, ms.DASH))

    def test_conditional_via_ev_basis(self):
        row = one(ev_basis="CONDITIONAL_DECISIVE", p_win="0.6", p_push="0.05", p_loss="")
        self.assertEqual(row["P(loss)"], ms.DASH)
        self.assertEqual(row["Probability Basis"], "CONDITIONAL_DECISIVE")

    def test_unconditional_unchanged(self):
        row = one(p_win="0.6", p_push="0.0")
        self.assertAlmostEqual(row["P(loss)"], 0.4)
        self.assertEqual(row["Probability Basis"], "UNCONDITIONAL")

    def test_impossible_unconditional_probabilities_have_no_loss(self):
        self.assertEqual(one(p_win="0.9", p_push="0.3")["P(loss)"], ms.DASH)


class ConditionalActualSchema(unittest.TestCase):
    """CONDITIONAL_SCORED rows on the shared schema carry only p_win_given_decisive (no p_win/p_loss/p_push)."""

    def test_decisive_probability_is_shown_as_p_win_without_inventing_push_or_loss(self):
        row = one(probability_basis="CONDITIONAL_DECISIVE", ev_basis="CONDITIONAL_DECISIVE", p_win="", p_push="",
                  p_loss="", p_win_given_decisive="0.61")
        self.assertEqual((row["P(win)"], row["P(push)"], row["P(loss)"]), (0.61, ms.DASH, ms.DASH))
        self.assertEqual(row["Probability Basis"], "CONDITIONAL_DECISIVE")

    def test_decisive_probability_with_no_declared_basis_is_labelled_conditional(self):
        row = one(probability_basis="", ev_basis="", p_win="", p_win_given_decisive="0.61")
        self.assertEqual((row["P(win)"], row["Probability Basis"]), (0.61, "CONDITIONAL_DECISIVE"))

    def test_decisive_field_wins_over_a_copied_p_win_on_a_conditional_row(self):
        row = one(probability_basis="conditional", p_win="0.5", p_win_given_decisive="0.61")
        self.assertEqual(row["P(win)"], 0.61)

    def test_unconditional_row_ignores_decisive_field_and_unscored_has_no_push(self):
        self.assertEqual(one(p_win="0.55", p_win_given_decisive="0.9")["P(win)"], 0.55)
        row = one(p_win="", p_push="", p_loss="", ev_basis="UNCONDITIONAL")
        self.assertEqual((row["P(win)"], row["P(push)"], row["P(loss)"]), (ms.DASH,) * 3)


class VerifiedCashHelper(unittest.TestCase):
    """The one cash rule the master sheet and the inline board both call (``ms.verified_cash``)."""

    def test_zero_count_is_blank_even_with_zero_pnl_in_every_window(self):
        row = one(four_bets="0", four_pnl="0", year_bets="0", year_pnl="0.00", cash_start="2026-09-20")
        for col in ("4W Bets", "4W P&L", "Tracked YTD Bets", "Tracked YTD P&L", "Actual Cash P&L",
                    "Historical Bet Count", "Cash P&L per Bet"):
            self.assertEqual(row[col], ms.DASH, col)

    def test_positive_count_with_zero_pnl_is_valid(self):
        row = one(four_bets="2", four_pnl="0.00", year_bets="3", year_pnl="0", cash_start="2026-09-20")
        self.assertEqual((row["4W Bets"], row["4W P&L"], row["Tracked YTD Bets"], row["Tracked YTD P&L"],
                          row["Cash P&L per Bet"]), (2, 0.0, 3, 0.0, 0.0))

    def test_half_supplied_window_is_withheld_whole(self):
        row = one(year_bets="5", year_pnl="", four_bets="", four_pnl="1.5")
        for col in ("Tracked YTD Bets", "Tracked YTD P&L", "Historical Bet Count", "4W Bets", "4W P&L"):
            self.assertEqual(row[col], ms.DASH, col)

    def test_negative_and_zero_pnl_rows_stay_in_the_sheet_and_ledger_inputs(self):
        # Only the EV filter decides rows; a losing or zero cash history never suppresses a positive-EV row.
        rows = ms.build([{**BASE, **CASH, "year_pnl": "-50"}, {**BASE, "event_id": "Z", "year_bets": "2",
                                                              "year_pnl": "0"}])
        self.assertEqual(len(rows), 2)
        self.assertIn(-50.0, [r["Tracked YTD P&L"] for r in rows])

    def test_helper_values(self):
        got = ms.verified_cash({"four_bets": "1", "four_pnl": "0", "year_bets": "4", "year_pnl": "10",
                                "cash_start": "2026-09-19", "cash_as_of": "2026-12-24"})
        self.assertEqual((got["four"], got["year"], got["year_note"]), ((1, 0.0), (4, 10.0), None))
        self.assertEqual((got["start"].isoformat(), got["as_of"].isoformat()), ("2026-09-19", "2026-12-24"))
        early = ms.verified_cash({"year_bets": "4", "year_pnl": "10", "cash_start": "2026-09-18"})
        self.assertIsNone(early["year"])
        self.assertIn("before the tracked-cash start 2026-09-19", early["year_note"])
        self.assertIn("not a valid date", ms.verified_cash({"year_bets": "4", "year_pnl": "1",
                                                           "cash_start": "soon"})["year_note"])

    def test_invalid_supplied_start_withholds_ytd_but_blank_start_does_not(self):
        self.assertEqual(one(year_bets="2", year_pnl="1", cash_start="soon")["Tracked YTD Bets"], ms.DASH)
        self.assertEqual(one(year_bets="2", year_pnl="1")["Tracked YTD Bets"], 2)


class CentralTimeAndSelection(unittest.TestCase):
    def test_ct_time_and_date_come_from_quoted_ct_else_offset_aware_utc(self):
        row = one(start_time_ct="", start_time_utc="2026-12-31T02:30:00+00:00")  # 8:30 PM CT Dec 30, not Dec 31
        self.assertEqual((row["Date"], row["Game Time CT"]), ("2026-12-30", "2026-12-30 08:30 PM CT"))

    def test_offsetless_utc_without_ct_is_dash_not_assumed(self):
        row = one(start_time_ct="", start_time_utc="2026-12-31T02:30:00")
        self.assertEqual((row["Date"], row["Game Time CT"]), (ms.DASH, ms.DASH))

    def test_moneyline_has_no_line_even_when_the_feed_carries_zero(self):
        row = one(market="Moneyline", line="0.0", selection="Alpha")
        self.assertEqual((row["Line"], row["Market"], row["Selection"]), (ms.DASH, "Moneyline", "Alpha"))

    def test_spread_and_total_keep_their_lines(self):
        self.assertEqual(one(market="Spread", line="-3.5")["Line"], -3.5)
        total = one(market="Total", selection="Over", line="145.5")
        self.assertEqual((total["Line"], total["Selection"]), (145.5, "Over"))


class ManualHistoryDetail(unittest.TestCase):
    MANUAL = dict(history_bets="12", history_stake="120.00", history_cash_pnl="5.40",
                  history_pnl_per_bet="0.45", history_roi="4.5%")

    def test_manual_figures_retained_in_their_own_column_not_the_rolling_windows(self):
        row = one(**self.MANUAL)
        text = row["Manual Historical Detail"]
        for needle in ("bets 12", "stake 120.00", "cash P&L 5.40", "P&L per bet 0.45", "ROI 4.5%", "do not sum"):
            self.assertIn(needle, text)
        for col in ("Actual Cash P&L", "Cash P&L per Bet", "Historical Bet Count", "4W Bets", "Tracked YTD Bets"):
            self.assertEqual(row[col], ms.DASH, col)  # never promoted into the official windows

    def test_absent_manual_figures_are_dash_and_partial_shows_only_present(self):
        self.assertEqual(one()["Manual Historical Detail"], ms.DASH)
        self.assertEqual(one(history_roi="1%")["Manual Historical Detail"].split(": ")[1], "ROI 1%")


class LineHandling(unittest.TestCase):
    def test_zero_line_survives_in_every_form(self):
        for line in (0, 0.0, "0", "0.0", "+0"):
            row = one(line=line)
            self.assertEqual(row["Line"], 0.0, repr(line))
            self.assertNotEqual(row["Contract ID"].split("|")[3], "", repr(line))

    def test_numeric_line_does_not_crash_contract_id(self):
        row = one(line=-3.5, event_id="E", american_odds=-110)
        self.assertEqual(row["Line"], -3.5)
        self.assertEqual(row["Contract ID"], "E|Spread|Alpha|-3.5|-110|SYN_RELEASE")

    def test_blank_line_is_dash_and_string_ids_are_unchanged(self):
        self.assertEqual(one(line="")["Line"], ms.DASH)
        self.assertEqual(one(line=None)["Line"], ms.DASH)
        self.assertEqual(one(line="-3.5")["Contract ID"], "SYN0001|Spread|Alpha|-3.5|-110|SYN_RELEASE")

    def test_zero_line_contract_id_keeps_the_zero(self):
        self.assertEqual(ms.contract_id({**BASE, "line": 0}), "SYN0001|Spread|Alpha|0|-110|SYN_RELEASE")
        self.assertNotEqual(ms.contract_id({**BASE, "line": 0}), ms.contract_id({**BASE, "line": ""}))


class Ordering(unittest.TestCase):
    def test_sorted_by_utc_not_by_ct_text(self):
        # "05:00 PM" sorts before "11:00 AM" as text, but 11:00 AM CT (17:00Z) is earlier than 5 PM CT (23:00Z).
        late = {**BASE, "event_id": "L", "start_time_utc": "2026-12-30T23:00:00Z", "start_time_ct": "2026-12-30 05:00 PM CT"}
        early = {**BASE, "event_id": "E", "start_time_utc": "2026-12-30T17:00:00+00:00",
                 "start_time_ct": "2026-12-30 11:00 AM CT"}
        out = ms.build([late, early])
        self.assertEqual([r["Contract ID"].split("|")[0] for r in out], ["E", "L"])

    def test_missing_or_offsetless_utc_sorts_last_not_assumed_utc(self):
        good = {**BASE, "event_id": "G"}
        naive = {**BASE, "event_id": "N", "start_time_utc": "2026-01-01T00:00:00"}
        none = {**BASE, "event_id": "M", "start_time_utc": ""}
        out = ms.build([naive, none, good])
        self.assertEqual(out[0]["Contract ID"].split("|")[0], "G")


class WriteParity(unittest.TestCase):
    def _write(self, **kw):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        run_dir = Path(d.name)
        result = ms.write(run_dir, [{**BASE, **CASH}, {**BASE, "event_id": "Z", "ev": "0"}], run_id="SYN", **kw)
        return run_dir, result

    def test_payload_only_skips_xlsx_but_writes_csv_and_notes(self):
        run_dir, result = self._write(payload_only=True)
        self.assertFalse((run_dir / "master_betsheet_pos_ev.xlsx").exists())
        self.assertTrue((run_dir / "master_betsheet_pos_ev.csv").is_file())
        self.assertTrue((run_dir / "master_betsheet_notes.json").is_file())
        self.assertEqual((result["rows"], result["xlsx"]), (1, "skipped (payload_only)"))

    def test_default_still_writes_xlsx_and_csv_matches_it(self):
        try:
            from openpyxl import load_workbook
        except ImportError:
            self.skipTest("openpyxl not installed")
        run_dir, result = self._write()
        self.assertEqual(result["xlsx"], "written")
        wb = load_workbook(io.BytesIO((run_dir / "master_betsheet_pos_ev.xlsx").read_bytes()))
        xlsx_rows = [[c.value for c in r] for r in wb["master_betsheet_pos_ev"].iter_rows()]
        wb.close()
        with open(run_dir / "master_betsheet_pos_ev.csv", newline="", encoding="utf-8") as fh:
            csv_rows = list(csv.reader(fh))
        self.assertEqual(xlsx_rows[0], ms.LABELS)
        self.assertEqual(csv_rows[0], ms.LABELS)
        self.assertEqual(len(xlsx_rows), len(csv_rows))
        for x, c in zip(xlsx_rows[1:], csv_rows[1:]):
            for xv, cv in zip(x, c):
                self.assertEqual(str(xv) if xv is not None else "", cv)

    def test_payload_only_csv_identical_to_default_csv(self):
        a, _ = self._write(payload_only=True)
        b, _ = self._write()
        self.assertEqual((a / "master_betsheet_pos_ev.csv").read_bytes(), (b / "master_betsheet_pos_ev.csv").read_bytes())

    def test_notes_list_only_dashed_columns(self):
        run_dir, _ = self._write(payload_only=True)
        notes = json.loads((run_dir / "master_betsheet_notes.json").read_text())["unavailable_columns"]
        self.assertIn("Bet Status", notes)
        self.assertIn("Original Row Status", notes)
        self.assertNotIn("Actual Cash P&L", notes)
        self.assertNotIn("External baseline EV (T-Rank)", notes)

    def test_legacy_call_signature_still_works(self):
        with tempfile.TemporaryDirectory() as d:
            result = ms.write(Path(d), [BASE])
            self.assertEqual(result["rows"], 1)


if __name__ == "__main__":
    unittest.main()
