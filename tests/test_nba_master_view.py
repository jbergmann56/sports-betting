"""master_betsheet_pos_ev: a presentation of the positive-EV rows, with research signals kept apart."""
import csv
import tempfile
import unittest
from pathlib import Path

from gambling.pipeline.nba_master import COLUMNS, NOTE, master_rows, write_master


def row(**kw):
    base = dict(ev_signal_basis="ORIGINAL_MODEL", start_time_ct="2026-12-06 08:00 PM CT", away="Sacramento Kings",
                home="Los Angeles Clippers", market="Moneyline", selection="Sacramento Kings", line="",
                model_release_id="NBA_R4_V27_20261030", original_tier="B+", status="PRODUCTION_QUALIFIED",
                ev=0.2878, full_kelly=0.0501, adjusted_kelly=0.0501, research_ev=0.01, research_full_kelly=0.002,
                cash_pnl=-5.0, cash_pnl_per_bet=-5.0, cash_retro_pnl=65.44, cash_retro_pnl_per_bet=1.68)
    return {**base, **kw}


RESEARCH = row(ev_signal_basis="RESEARCH_BROAD_V3", market="Total", selection="Over", line="216.5",
               away="Washington Wizards", home="New York Knicks", original_tier="Pass", status="PASS",
               start_time_ct="2026-12-06 05:00 PM CT", ev="", full_kelly="", adjusted_kelly="",
               research_ev=0.0003, research_full_kelly=0.0003)


class MasterView(unittest.TestCase):
    def test_rows_match_the_requested_columns(self):
        first, second = master_rows([RESEARCH, row()])        # highest EV first
        self.assertEqual(list(first), COLUMNS)
        self.assertEqual((first["Date"], first["Time CT"], first["Selection"], first["Model"], first["Segment"]),
                         ("12/06", "8:00 PM", "SAC ML", "R4", "ML B+"))
        self.assertEqual((first["EV"], first["Adj. Kelly"], first["Qualification"]), (0.2878, 0.0501, "Qualified"))
        # look-back cash only, under headers that say so; the strict figure (-5.0) is not mixed in
        self.assertEqual((first["Cash P&L (look-back)"], first["P&L/Bet (look-back)"]), (65.44, 1.68))
        self.assertNotIn("Bet status", first)
        self.assertEqual((second["Selection"], second["Segment"], second["EV"], second["Adj. Kelly"],
                          second["Qualification"]),
                         ("WAS/NYK Over 216.5", "Total Pass", 0.0003, None, "Research"))

    def test_unauthorized_release_is_research(self):
        r3 = row(model_release_id="NBA_R3_20261029", status="QUALIFIED_NOT_WAGER_AUTHORIZED", market="Spread",
                 line="14.0")
        [out] = master_rows([r3])
        self.assertEqual((out["Selection"], out["Model"], out["Qualification"]), ("SAC +14", "R3", "Research"))

    def test_unknown_start_time_is_blank_not_guessed(self):
        [out] = master_rows([row(start_time_ct="")])
        self.assertEqual((out["Date"], out["Time CT"]), ("—", "—"))

    def test_files(self):
        with tempfile.TemporaryDirectory() as d:
            paths = write_master(Path(d), [row(), RESEARCH])
            self.assertEqual(paths[0].name, "master_betsheet_pos_ev.csv")
            with open(paths[0], newline="", encoding="utf-8-sig") as f:
                got = list(csv.reader(f))
            self.assertEqual(got[0], COLUMNS)
            self.assertEqual(got[1][5:], ["+28.78%", "—", "—", "$65.44", "$1.68", "5.01%", "5.01%",
                                          "Qualified"])
            if len(paths) > 1:
                from openpyxl import load_workbook
                wb = load_workbook(paths[1])
                ws = wb["Positive EV"]
                self.assertEqual([c.value for c in ws[1]], COLUMNS)
                self.assertEqual(ws["F2"].value, 0.2878)
                self.assertEqual(ws.cell(row=ws.max_row, column=1).value, NOTE)
                wb.close()

    def test_no_positive_rows_still_writes_the_header(self):
        with tempfile.TemporaryDirectory() as d:
            path = write_master(Path(d), [])[0]
            self.assertEqual(path.read_text(encoding="utf-8-sig").strip(), ",".join(COLUMNS))


if __name__ == "__main__":
    unittest.main()
