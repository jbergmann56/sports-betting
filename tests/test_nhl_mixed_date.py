import unittest
from gambling.betsheets.nhl.mixed_date import partition
from test_nhl_late_update import PASTE, GS


class MixedDateTests(unittest.TestCase):
    def test_preserves_all_tokens_and_keeps_aggregate_with_date(self):
        other = PASTE.replace('12/07/2026','12/08/2026')
        result = partition((other+GS+PASTE+'American Odds\n').encode())
        self.assertEqual(list(result),['2026-12-07','2026-12-08'])
        self.assertEqual(result['2026-12-07'],(GS+PASTE).encode())
        self.assertEqual(result['2026-12-08'],other.encode())

    def test_duplicate_matchup_same_date_rejected(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):
            partition((PASTE+PASTE).encode())

    def test_orphan_and_duplicate_aggregate_rejected(self):
        for raw in (GS,GS+GS+PASTE,GS+PASTE.replace('12/07/2026','12/08/2026')):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                partition(raw.encode())

    def test_missing_date_and_truncated_blocks_rejected(self):
        for raw in (PASTE.split('\n',1)[1],PASTE.rsplit('+ 186',1)[0]):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                partition(raw.encode())

    def test_explicit_missing_prices_are_preserved_for_partial_parser(self):
        missing = PASTE.replace('-215','N/A')
        self.assertEqual(partition(missing.encode())['2026-12-07'],missing.encode())


if __name__ == '__main__':
    unittest.main()
