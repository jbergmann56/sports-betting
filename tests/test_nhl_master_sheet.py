import csv
import json
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nhl import master_sheet as ms

FIELDS = ("tip_ct,start_utc,game,market,selection,line,american_odds,model,role,tier,internal_ev,p_win,p_push,"
          "full_kelly_diagnostic,adjusted_kelly,momentum_ev,puckcast_ev,scoring_status,authorized_stake_usd,"
          "quote_source,forecast_version,quote_status,segment,actual_pnl_usd,actual_bets,actual_pnl_per_bet,"
          "paper_pnl_units,paper_bets,paper_pnl_per_bet,paper_coverage,actual_cutoff").split(",")


def row(**kw):
    base = dict.fromkeys(FIELDS, "")
    base.update(tip_ct="2026-12-18 18:00 CT", start_utc="2026-12-19T00:00:00Z", game="NSH @ NYR", market="ML",
                selection="NSH", american_odds="120", model="Day0", role="challenger", tier="A",
                internal_ev="0.05", p_win="0.48", p_push="0", full_kelly_diagnostic="0.04",
                authorized_stake_usd="0", quote_source="paste", quote_status="OFFERED")
    base.update(kw)
    return base


class MasterSheet(unittest.TestCase):
    def test_columns_in_standard_order_and_values_copied(self):
        rows = [row(), row(selection="NYR", american_odds="-140", internal_ev="-0.02"),
                row(market="OU", selection="Over", line="6.5", internal_ev="0.01", p_win="0.45", p_push="0.1",
                    puckcast_ev="", actual_pnl_usd="12.5", actual_bets="4", actual_pnl_per_bet="3.125")]
        sheet = ms.build(rows, score_time_utc="2026-12-18T19:18:41Z")
        self.assertEqual(ms.LABELS[:24], ms.STANDARD)
        self.assertEqual(len(ms.STANDARD), 24)
        self.assertEqual(len(sheet), 2)
        ml = next(r for r in sheet if r["Market"] == "Moneyline")
        self.assertEqual(ml["EV"], 0.05)
        self.assertEqual(ml["Adjusted Kelly"], ms.DASH)
        self.assertEqual(ml["Actual Cash P&L"], ms.DASH)
        self.assertEqual(ml["Qualification"], "Challenger (not wager-authorized)")
        self.assertEqual(ml["Score Time CT"], "2026-12-18 13:18 CT")
        ou = next(r for r in sheet if r["Market"] == "Total")
        self.assertAlmostEqual(ou["P(loss)"], 0.45)
        self.assertEqual(ou["Look-back Cash P&L (research)"], 12.5)

    def test_rows_print_the_accounts_and_link_run_behind_their_cash(self):
        actual = {"run_id": 9, "sheet_links": {"accounts_run_id": 9, "link_run_id": 10, "links": [], "spans": []},
                  "tickets": None, "tickets_cutoff": None}
        sheet = ms.build([row()], score_time_utc="2026-12-18T19:18:41Z", actual=actual)
        self.assertEqual((sheet[0]["Cash import"], sheet[0]["Cash link run"]), (9, 10))
        self.assertLess(ms.LABELS.index("4W Window CT"), ms.LABELS.index("Cash import"))
        without = ms.build([row()], score_time_utc="2026-12-18T19:18:41Z")
        self.assertEqual((without[0]["Cash import"], without[0]["Cash link run"]), (ms.DASH, ms.DASH))

    def test_signal_status_against_previous_run(self):
        prev = [row(), row(selection="NYR", internal_ev="0.03"), row(game="DET @ PHI", selection="DET")]
        cur = [row(), row(selection="NYR", internal_ev="0.04"), row(game="ANA @ MIN", selection="MIN"),
               row(game="DET @ PHI", selection="PHI", internal_ev="-0.01"),
               ]
        prev.append(row(game="BOS @ TOR", selection="BOS", start_utc="2026-12-18T00:00:00Z"))  # earlier slate
        st = {(r["Matchup"], r["Selection"]): r["Signal Status"] for r in ms.build(cur, previous=prev)}
        self.assertEqual(st, {("NSH @ NYR", "NSH"): "EXISTING", ("NSH @ NYR", "NYR"): "CHANGED",
                              ("ANA @ MIN", "MIN"): "NEW", ("DET @ PHI", "DET"): "REMOVED"})

    def test_write_files_notes_and_count_gate(self):
        with tempfile.TemporaryDirectory() as d:
            r = ms.write(Path(d), [row(), row(selection="NYR", internal_ev="-0.1")], run_id="x")
            self.assertEqual((r["rows"], r["positive_rows"]), (1, 1))
            with open(Path(d) / "master_betsheet_pos_ev.csv", newline="") as fh:
                self.assertEqual(next(csv.reader(fh)), ms.LABELS)
            with open(Path(d) / "betsheet_v1.csv", newline="") as fh:
                self.assertEqual(sum(1 for _ in fh), 3)
            notes = json.loads((Path(d) / "master_betsheet_notes.json").read_text())
            self.assertIn("Actual Cash P&L", notes["unavailable_columns"])


if __name__ == "__main__":
    unittest.main()
