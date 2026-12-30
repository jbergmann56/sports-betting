"""Frozen V11 CSVs written in cp1252 (12/29 4:30 PM NHL failure: byte 0x97, an em dash) are read, not fatal."""
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nhl import inline_export, master_sheet, partial_day0
from gambling.betsheets.nhl.v11_text import read_csv, read_text

LINE = "matchup,history_label\r\nA @ B,MARKET/SIDE ONLY \u2014 NOT MODEL\r\n"


class V11Text(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, encoding):
        p = self.d / name
        p.write_bytes(LINE.encode(encoding))
        return p

    def test_cp1252_em_dash_is_decoded(self):
        p = self.write("all_scored_with_pnl.csv", "cp1252")
        self.assertIn(b"\x97", p.read_bytes())
        fields, rows = read_csv(p)
        self.assertEqual(fields, ["matchup", "history_label"])
        self.assertEqual(rows[0]["history_label"], "MARKET/SIDE ONLY \u2014 NOT MODEL")

    def test_utf8_and_bom_are_read_unchanged(self):
        for enc in ("utf-8", "utf-8-sig"):
            self.assertEqual(read_csv(self.write(f"f_{enc}.csv", enc))[1][0]["history_label"],
                             "MARKET/SIDE ONLY \u2014 NOT MODEL")

    def test_every_nhl_reader_of_v11_output_accepts_cp1252(self):
        p = self.write("all_scored_with_pnl.csv", "cp1252")
        self.assertEqual(inline_export.read(p)[1][0]["matchup"], "A @ B")
        self.assertEqual(master_sheet.read_rows(p)[0]["matchup"], "A @ B")
        self.assertEqual(partial_day0.read(p)[0]["matchup"], "A @ B")

    def test_ascii_bytes_decode_identically(self):
        p = self.d / "a.csv"
        p.write_bytes(b"x,y\r\n1,2\r\n")
        self.assertEqual(read_text(p), "x,y\r\n1,2\r\n")


if __name__ == "__main__":
    unittest.main()


class DataRoot(unittest.TestCase):
    def test_relative_data_folder_becomes_absolute_for_v11_steps(self):
        import os
        from gambling.betsheets.nhl.morning import data_root
        with tempfile.TemporaryDirectory() as d:
            cwd = os.getcwd()
            os.chdir(d)
            try:
                root = data_root("data")
                self.assertTrue(root.is_absolute())
                self.assertEqual(root, (Path(d) / "data").resolve())
            finally:
                os.chdir(cwd)
