import unittest
from gambling.betsheets.ncaafb.paste_board import parse

DAY = "2026-12-04"
BLOCK = "7:00 PM\n+3\n-110\n-3\n-110\n+125\n-145\no 45\nEVEN\nu 45\n-120\nAway (#19)\nHome"

class PasteBoardTests(unittest.TestCase):
    def test_valid(self):
        r, = parse(BLOCK, DAY)
        self.assertEqual((r["away"], r["away_line"], r["over_odds"], r["tip"]), ("Away (#19)", "3", "100", DAY+" 19:00 CT"))
    def test_missing_moneyline(self):
        r, = parse(BLOCK.replace("+125\n-145", "-\n-"), DAY)
        self.assertEqual((r["away_ml"],r["home_ml"]), ("",""))
    def test_duplicate(self):
        with self.assertRaises(ValueError): parse(BLOCK+"\n"+BLOCK, DAY)
    def test_missing_tip(self):
        with self.assertRaises(ValueError): parse(BLOCK.split("\n",1)[1], DAY)
    def test_incomplete(self):
        with self.assertRaises(ValueError): parse(BLOCK.rsplit("\n",1)[0], DAY)
    def test_nonmirrored(self):
        with self.assertRaises(ValueError): parse(BLOCK.replace("-3\n","-4\n"), DAY)
    def test_mismatched_total(self):
        with self.assertRaises(ValueError): parse(BLOCK.replace("u 45","u 46"), DAY)
    def test_wrong_date(self):
        with self.assertRaises(ValueError): parse("12/05/2026\n"+BLOCK, DAY)
    def test_bad_odds(self):
        with self.assertRaises(ValueError): parse(BLOCK.replace("+125","+99"), DAY)
