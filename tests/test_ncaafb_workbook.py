"""Test workbook value serialization without requiring optional XLSX backend."""
import unittest
from gambling.betsheets.ncaafb_workbook import excel_value

class WorkbookTimeTests(unittest.TestCase):
    def test_winter(self):
        self.assertEqual(excel_value("Time CT","2026-12-05T01:00:00+00:00"),"2026-12-04 19:00 CT")

    def test_summer(self):
        self.assertEqual(excel_value("Time CT","2026-07-05T00:00:00+00:00"),"2026-07-04 19:00 CT")

    def test_local_offset(self):
        self.assertEqual(excel_value("Time CT","2026-12-04T19:00:00-06:00"),"2026-12-04 19:00 CT")

    def test_missing(self):
        self.assertIsNone(excel_value("Time CT",None))
        self.assertEqual(excel_value("Time CT",""),"")

    def test_naive_rejected(self):
        with self.assertRaises(ValueError):
            excel_value("Time CT","2026-12-04T19:00:00")

    def test_invalid_rejected(self):
        with self.assertRaises(ValueError):
            excel_value("Time CT","invalid")

    def test_numeric_preservation(self):
        for column in ("EV","Full Kelly","Adj. Kelly","Hist. P&L","$/Bet","Paper P&L"):
            for value in (None,0,-0.123456789,0.123456789):
                self.assertEqual(excel_value(column,value),value)

if __name__ == "__main__":
    unittest.main()
