import unittest
from ml_paste_coverage import prices


class ChatPairs(unittest.TestCase):
    sample = "Win\n+114\n-122\nTotal\no 6\n-102\nu 6\n-118\nPhiladelphia Flyers\nBoston Bruins\n"

    def test_heading(self):
        self.assertEqual(prices(self.sample, "PHI", "BOS"), ("+114", "-122"))

    def test_no_heading(self):
        self.assertEqual(prices(self.sample.replace("Win", "").replace("Total", ""), "PHI", "BOS"),
                         ("+114", "-122"))

    def test_bad_board(self):
        for text in (self.sample*2, self.sample.replace("o 6", "6"), self.sample.replace("-122", "")):
            with self.assertRaises(ValueError):
                prices(text, "PHI", "BOS")

    def test_wrong_order(self):
        with self.assertRaises(ValueError):
            prices(self.sample, "BOS", "PHI")
