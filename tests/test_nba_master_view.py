"""master_betsheet_pos_ev: the NBA authoritative fields (2026-12-08) presented from betsheet_run_v1 rows."""
import csv
import json
import re
import tempfile
import unittest
from pathlib import Path

from gambling.pipeline.nba_master import COLUMNS, NOTE, master_rows, unavailable_reasons, write_master


def row(**kw):
    base = dict(ev_signal_basis="ORIGINAL_MODEL", start_time_ct="2026-12-06 08:00 PM CT",
                start_time_utc="2026-12-07T02:00:00+00:00", away="Sacramento Kings", home="Los Angeles Clippers",
                event_id="1", side="Away", market="Moneyline", selection="Sacramento Kings", line="",
                model_release_id="NBA_R4_V27_20261030", release_role="CHAMPION", original_tier="B+",
                status="PRODUCTION_QUALIFIED", ev=0.2878, full_kelly=0.0501, adjusted_kelly=0.0501, research_ev=0.01,
                research_full_kelly=0.002, research_tier="B", cash_pnl=-5.0, cash_pnl_per_bet=-5.0, cash_n_bets=1,
                cash_retro_pnl=65.44, cash_retro_pnl_per_bet=1.68, cash_retro_n_bets=39,
                nba_qualification="Production-qualified", nba_bet_status="NOT_BET", nba_signal_status="NEW",
                nba_dunks_threes_status="NOT_SUPPLIED: no timestamped pregame D&T forecast")
    return {**base, **kw}


RESEARCH = row(ev_signal_basis="RESEARCH_BROAD_V3", market="Total", selection="Over", line="216.5", side="Over",
               away="Washington Wizards", home="New York Knicks", original_tier="Pass", status="PASS",
               start_time_ct="2026-12-06 05:00 PM CT", start_time_utc="2026-12-06T23:00:00+00:00", ev="",
               full_kelly="", adjusted_kelly="", research_ev=0.0003, research_full_kelly=0.0003, research_tier="B",
               cash_pnl="", cash_pnl_per_bet="", cash_n_bets="", nba_qualification="Research",
               cash_coverage="NOT_APPLICABLE: no original tier on this side")


class MasterView(unittest.TestCase):
    def test_external_comparisons_stay_separate(self):
        from gambling.pipeline.nba_master import write_inline
        import json
        data = [row(nba_forecastcard_ev=0.13, nba_dunks_threes_ev=-0.05)]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "inline.html"
            write_inline(path, data, data)
            payload = json.loads(path.read_text(encoding="utf8").split("data-source>")[1].split("</script>")[0])
        self.assertEqual(payload["benchmark"], "Forecast Card")
        self.assertEqual(payload["rows"][0]["external"], 0.13)
        self.assertEqual(master_rows(data)[0]["D&T EV"], -0.05)

    def test_required_fields_in_order(self):
        self.assertEqual(COLUMNS[:22], [
            "Date", "Game Time CT", "Matchup", "Selection", "American Odds", "Market", "Model", "Model Role", "Segment/Tier",
            "EV Basis", "EV", "Forecast Card EV", "Actual Cash P&L", "Cash P&L per Bet", "Historical Bet Count",
            "P&L Current To", "Full Kelly", "Adjusted Kelly", "Adjusted Kelly Basis", "Qualification", "Bet Status",
            "Signal Status"])
        self.assertEqual(COLUMNS[22:26], ["4W bets", "4W P&L ($)", "YTD bets", "YTD P&L ($)"])
        self.assertTrue(all(c.endswith("(research)") for c in COLUMNS[-3:]))

    def test_pnl_current_to(self):
        from gambling.pipeline.nba_v1 import pnl_current_to
        actual = dict(run_id=6, exposure=dict(coverage_to="2026-12-08T05:42:59+00:00"))
        # the last weekly summary's cutoff (the export's end), the same whatever the row's quote time
        got = pnl_current_to({"quote_as_of_utc": "2026-12-09T13:00:00+00:00"}, actual)
        self.assertEqual(master_rows([row(cash_current_to_utc=got)])[0]["P&L Current To"], "12/07/2026 11:42 PM CT")
        self.assertEqual(pnl_current_to({"quote_as_of_utc": "2026-12-07T20:00:00+00:00"}, actual), got)
        self.assertIsNone(pnl_current_to({}, None))
        # the run passes the date once: every row shows it, whatever the per-row field says
        out = master_rows([row(), row(cash_current_to_utc=None)], pnl_current_to="2026-12-08T05:42:59+00:00")
        self.assertEqual({r["P&L Current To"] for r in out}, {"12/07/2026 11:42 PM CT"})
        self.assertIsNone(master_rows([row()])[0]["P&L Current To"])

    def test_native_and_research_rows(self):
        research, native = master_rows([row(), RESEARCH])          # chronological: 5 PM before 8 PM
        self.assertEqual((native["Date"], native["Game Time CT"], native["Matchup"], native["Selection"]),
                         ("12/06", "8:00 PM", "SAC @ LAC", "SAC ML"))
        self.assertEqual((native["Model"], native["Model Role"], native["Segment/Tier"], native["EV Basis"]),
                         ("R4 (NBA_R4_V27_20261030)", "Champion", "ML B+", "Native tier (frozen)"))
        # actual (strict pre-bet) cash and the look-back research figures stay in separate columns
        self.assertEqual((native["Actual Cash P&L"], native["Historical Bet Count"],
                          native["Look-back Cash P&L (research)"], native["Look-back Bet Count (research)"]),
                         (-5.0, 1.0, 65.44, 39.0))
        self.assertEqual((native["Qualification"], native["Bet Status"], native["Signal Status"]),
                         ("Production-qualified", "NOT_BET", "NEW"))
        self.assertEqual((research["Selection"], research["EV Basis"], research["EV"], research["Segment/Tier"],
                          research["Actual Cash P&L"], research["Model"], research["Model Role"]),
                         ("Over 216.5", "Broad V3 calibrated (research)", 0.0003,
                          "V3 broad Total (frozen tier: R4 B)", None, "V3 (NBA_V3_FULL_MARKET_20261122)",
                          "Research"))
        self.assertAlmostEqual(research["Adjusted Kelly"], 0.0003 * 0.25)
        self.assertEqual(research["Adjusted Kelly Basis"], "Shadow: 1/4 x Full Kelly (uncalibrated)")
        self.assertEqual(native["Adjusted Kelly"], 0.0501)
        self.assertTrue(native["Adjusted Kelly Basis"].startswith("Release value"))

    def test_challenger_role_and_label(self):
        r3 = row(model_release_id="NBA_R3_20261029", release_role="CHALLENGER", status="QUALIFIED_NOT_WAGER_AUTHORIZED",
                 market="Spread", line="14.0", nba_qualification="Challenger")
        [out] = master_rows([r3])
        self.assertEqual((out["Selection"], out["Model Role"], out["Qualification"], out["Adjusted Kelly"],
                          out["Adjusted Kelly Basis"]),
                         ("SAC +14", "Challenger", "Challenger", 0.0501, "Release value, not wager-authorized"))

    def test_research_signal_shown_once(self):
        r4 = {**RESEARCH, "research_tier": "Pass"}
        r3 = {**RESEARCH, "model_release_id": "NBA_R3_20261029", "release_role": "CHALLENGER", "research_tier": "NONE"}
        rows = master_rows([r4, r3])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Segment/Tier"], "V3 broad Total (frozen tier: R4 Pass, R3 NONE)")

    def test_research_signal_once_when_status_and_ev_differ(self):
        """12/25: the line moved, so the R3 row was CHANGED and the R4 row NEW, with V3 EV 2.22% vs 2.18%."""
        r3 = {**RESEARCH, "model_release_id": "NBA_R3_20261029", "release_role": "CHALLENGER", "research_tier": "Pass",
              "nba_signal_status": "CHANGED", "research_ev": 0.0222}
        r4 = {**RESEARCH, "research_tier": "Pass", "nba_signal_status": "NEW", "research_ev": 0.0218}
        rows = master_rows([r3, r4])
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["Signal Status"], rows[0]["EV"]), ("CHANGED", 0.0218))
        self.assertEqual(rows[0]["Segment/Tier"], "V3 broad Total (frozen tier: R3 Pass, R4 Pass)")

    def test_removed_signals_are_listed(self):
        gone = row(nba_signal_status="REMOVED", ev=-0.01)
        off = row(away="Utah Jazz", home="Phoenix Suns", selection="Utah Jazz", event_id="2")
        rows = master_rows([RESEARCH], removed=[off], all_rows=[RESEARCH, gone])
        self.assertEqual([r["Signal Status"] for r in rows], ["NEW", "REMOVED", "REMOVED"])
        self.assertEqual(sorted(r["Selection"] for r in rows[1:]), ["SAC ML", "UTA ML (off board)"])

    def test_unknown_start_time_is_blank_not_guessed(self):
        [out] = master_rows([row(start_time_ct="", start_time_utc="")])
        self.assertEqual((out["Date"], out["Game Time CT"]), ("—", "—"))

    def test_unavailable_values_have_reasons(self):
        rows = master_rows([row(), RESEARCH])
        notes = unavailable_reasons(rows, [row(), RESEARCH])
        self.assertTrue(any(n.startswith("D&T EV unavailable: NOT_SUPPLIED") for n in notes))
        self.assertTrue(any(n.startswith("Actual Cash P&L unavailable: NOT_APPLICABLE") for n in notes))

    def test_files(self):
        with tempfile.TemporaryDirectory() as d:
            paths = write_master(Path(d), [row(american_odds=250), RESEARCH], all_rows=[row(), RESEARCH])
            self.assertEqual([p.name for p in paths[:2]], ["master_betsheet_pos_ev.csv", "master_betsheet_pos_ev.html"])
            with open(paths[0], newline="", encoding="utf-8-sig") as f:
                got = list(csv.reader(f))
            self.assertEqual(got[0], COLUMNS)
            native = got[2]
            self.assertEqual(native[COLUMNS.index("American Odds")], "+250")
            inline = (Path(d) / "nba_inline.html").read_text(encoding="utf8")
            self.assertIn("Reset filters", inline)
            self.assertIn("4W Bets/P&amp;L", inline)
            self.assertIn("YTD Bets/P&amp;L", inline)
            self.assertEqual(native[COLUMNS.index("EV")], "+28.78%")
            self.assertEqual(native[COLUMNS.index("D&T EV")], "—")
            self.assertEqual(native[COLUMNS.index("Actual Cash P&L")], "-$5.00")
            self.assertEqual(native[COLUMNS.index("Look-back Cash P&L (research)")], "$65.44")
            page = paths[1].read_text(encoding="utf-8")
            data = json.loads(re.search(r"ROWS=(\[.*?\]),NOTES", page).group(1))
            self.assertEqual(len(data), 2)
            self.assertIn("New signals only", page)
            if any(p.suffix == ".xlsx" for p in paths):
                from openpyxl import load_workbook
                wb = load_workbook(next(p for p in paths if p.suffix == ".xlsx"))
                ws = wb["Positive EV"]
                self.assertEqual([c.value for c in ws[1]], COLUMNS)
                self.assertEqual(ws.cell(row=3, column=COLUMNS.index("EV") + 1).value, 0.2878)
                self.assertIn(NOTE, [ws.cell(row=i, column=1).value for i in range(1, ws.max_row + 1)])
                wb.close()

    def test_no_positive_rows_still_writes_the_header(self):
        with tempfile.TemporaryDirectory() as d:
            path = write_master(Path(d), [])[0]
            self.assertEqual(path.read_text(encoding="utf-8-sig").strip(), ",".join(COLUMNS))


if __name__ == "__main__":
    unittest.main()
