import unittest
from bovada_paste import parse

class TestPaste(unittest.TestCase):
    def test_markdown_and_missing_prices(self):
        raw='''### Spread
+3.5
-105
-3.5
-115
### Win
### Total
o 140.5
-110
u 140.5
-110
[Team A](https://example.com/a)
[Team B](https://example.com/a)
[+ 131](https://example.com/a)
11/30/20266:30 PM
-2
-110
+2
-110
-120
EVEN
o 142
-115
u 142
-105
Team C
Team D
American Odds'''
        a,b=parse(raw)
        self.assertEqual((a['away_team'],a['home_team']),('Team A','Team B'))
        self.assertIsNone(a['tip_local']);self.assertIsNone(a['away_moneyline']);self.assertIsNone(a['home_moneyline'])
        self.assertEqual((a['away_spread'],a['home_spread'],a['spread_away_odds'],a['spread_home_odds'],a['total_line'],a['over_odds'],a['under_odds']),(3.5,-3.5,-105,-115,140.5,-110,-110))
        self.assertEqual((b['tip_local'],b['away_moneyline'],b['home_moneyline']),('2026-11-30T18:30:00',-120,100))
    def test_plain(self):
        r=parse('11/29/2026\n5:30 PM\n+1\n-105\n-1\n-115\nEVEN\n-120\no 141\n-115\nu 141\n-105\nTeam A\nTeam B\n+ 72')[0]
        self.assertEqual(r['away_moneyline'],100);self.assertEqual(r['tip_local'],'2026-11-29T17:30:00')
    def test_reject_bad_spread(self):
        with self.assertRaises(ValueError):parse('+1\n-105\n-2\n-115\no 141\n-110\nu 141\n-110\nA\nB')
    def test_reject_missing_price(self):
        with self.assertRaises(ValueError):parse('+1\n-105\n-1\n-115\n+100\no 141\n-110\nu 141\n-110\nA\nB')
    def test_duplicate(self):
        raw='+1\n-105\n-1\n-115\no 141\n-110\nu 141\n-110\nA\nB'
        with self.assertRaisesRegex(ValueError,'Duplicate'):parse(raw+'\n'+raw)
    def test_reject_missing_total_price(self):
        with self.assertRaises(ValueError):parse('+1\n-105\n-1\n-115\no 141\n-110\nu 141\nA\nB')
    def test_reject_invalid_tip(self):
        with self.assertRaises(ValueError):parse('13/29/2026\n5:30 PM\n+1\n-105\n-1\n-115\no 141\n-110\nu 141\n-110\nA\nB')
if __name__=='__main__':unittest.main()
