"""Grand Salami missing-spread intake: only complete supplied pairs score."""
import unittest
from gambling.betsheets.nhl import pasted_board as pb, partial_board

DAY = "2026-11-29"
HEADER = ["Spread", "Win", "EVEN", "-120", "Total", "o 12.5", "-112",
          "u 12.5", "-108", "Away Goals", "Home Goals", "+ 2",
          "NHL Grand Salami - 11/29/26 - All games must go official time"]
GAME = ["11/29/2026", "1:07 PM", "-1.5", "+107", "+1.5", "-128",
        "-245", "+205", "o 6", "-108", "u 6", "-112",
        "Minnesota Wild", "Chicago Blackhawks", "+ 180"]
GAME2 = ["11/29/2026", "4:00 PM", "+1.5", "+102", "-1.5", "-122",
         "+255", "-310", "o 6.5", "-110", "u 6.5", "-110",
         "Vancouver Canucks", "Boston Bruins", "+ 184"]
SCHEDULE = dict(date_ct=DAY, full_slate_attested=True, source="test fixture",
                games=[dict(away="MIN", home="CHI", start_utc="2026-11-29T19:07:00Z", state="PRE"),
                       dict(away="VAN", home="BOS", start_utc="2026-11-29T22:00:00Z", state="PRE")])


def raw(header=HEADER, games=GAME+GAME2):
    return ("\n".join(header+games)+"\nAmerican Odds\n").encode()


class GrandSalamiOmittedSpreadTests(unittest.TestCase):
    def test_missing_spread_complete_slate(self):
        board, spec = pb.parse(raw(), DAY, SCHEDULE)
        self.assertEqual(len(board), 2)
        self.assertEqual([(r["market"],r["selection"],r["line"],r["american_odds"])
                          for r in spec["contracts"]],
                         [("GS ML","Away Goals",None,100),("GS ML","Home Goals",None,-120),
                          ("GS Total","Over",12.5,-112),("GS Total","Under",12.5,-108)])
        self.assertEqual(partial_board.parse(raw(),DAY,SCHEDULE)[:2], (board,spec))

    def test_full_layout_preserved(self):
        header = HEADER[:1]+["-1.5","+125","+1.5","-145"]+HEADER[1:]
        _, spec = pb.parse(raw(header),DAY,SCHEDULE)
        self.assertEqual(len(spec["contracts"]),6)

    def test_partial_slate_blocks_only_supplied_gs(self):
        _, spec, blocked, _ = partial_board.parse(raw(games=GAME),DAY,SCHEDULE)
        self.assertIsNone(spec)
        gs = [r for r in blocked if r["market"].startswith("GS ")]
        self.assertEqual(len(gs),4)
        self.assertTrue(all(r["scoring_status"]=="BLOCKED_GRAND_SALAMI_INCOMPLETE_SLATE" for r in gs))

    def test_invalid_pair_or_single_spread_rejected(self):
        header = HEADER.copy()
        header[7] = "u 13.5"
        for h in (header, HEADER[:1]+["-1.5","+125"]+HEADER[1:]):
            with self.assertRaises(ValueError):
                pb.parse(raw(h),DAY,SCHEDULE)
