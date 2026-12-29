"""Source coverage only, separate from the elapsed-phase comparison."""
from collections import Counter
from unittest import TestCase

from direct_day0 import saved
from week_inputs import PHASE


class WeekPriceGaps(TestCase):
    def test_earlier_over_coverage(self):
        selected = {r["game_id"] for r in saved("week_source_phase.csv",PHASE) if r["season_end"]=="2021"}
        self.assertEqual(len(selected),339)

        def join(file,digest):
            rows = [r for r in saved(file+".csv",digest) if r["game_id"] in selected]
            self.assertEqual(Counter(r["game_id"] for r in rows),{k:1 for k in selected})
            return {r["game_id"]:r for r in rows}

        gap = join("pre2023_original_field_disposition",
                   "dc38e3994705f0bcf0df6fde6531d9c69e8933c720768be9daae9a595c0b6974")
        pairs = join("publisher_orientation_games",
                     "2103c35e912679b83e99a80df6c4cd691d55a6272f75bcda29b5fd11d8ebab77")
        mirror = join("sbro_publisher_gap",
                      "48b599fe8745587c2bab4f2e1be6f2b06fae8fb1cef58cad3c5d5ae96589e518")
        timed = saved("wayback_pre2023_multisport_side_observations.csv",
                      "e9f3cb2f4f914d1dd9e6f454c42b6085878aa9a0797dab42d4935e7914d24542")
        self.assertEqual(len(timed),120)
        self.assertTrue(selected.isdisjoint(r["game_id"] for r in timed))
        for i,g in gap.items():
            p,m = pairs[i],mirror[i]
            self.assertEqual((g["original_missing_field"],g["original_after_audit"]),("over_price","MISSING"))
            self.assertEqual(g["date"],p["date"])
            self.assertEqual(g["publisher_workbook"],p["file"])
            self.assertEqual(g["visitor_excel_row"],p["visitor_row"])
            self.assertEqual(g["publisher_raw_value"],p["close_v_price"])
            self.assertEqual((p["date"],p["away"],p["home"]),(m["date"],m["away"],m["home"]))
            self.assertEqual((m["mirror_status"],m["result_status"],p["scores_agree"]),("match","match","1"))
            self.assertEqual((p["close_v_line"],p["close_h_line"]),(p["line"],p["line"]))
            self.assertTrue(p["under"] and p["under"]==p["close_h_price"] and not p["over"])
            if i=="2020020759":
                self.assertEqual((g["publisher_status"],p["close_v_price"]),("INVALID_PUBLISHER_PRICE","a100"))
            else:
                self.assertEqual(g["publisher_status"],"SECONDARY_ONLY")
