"""NBA migration N7: dual run against ChatGPT's own recorded NBA runs (V4.14 live platform ledger).

Fixtures: two ChatGPT batches (Nov 22 19:48 UTC, Nov 23 13:45 UTC) with the exact Bovada board, the history ChatGPT
used and every prediction it recorded. ``daily NBA`` on the same board and the same history must reproduce every
ChatGPT row: P(win/push/loss), EV, Full Kelly and tier, original-tier and broad bases, R4 and R3.
"""
import tempfile
import unittest
from pathlib import Path

from gambling.pipeline import nba_dualrun as dr
from tests.test_nba_adapter import MODEL_ENV, registry_authority

FIX = Path(__file__).parent / "fixtures" / "chatgpt_v414_nba"


class SplitIdentityRule(unittest.TestCase):
    def test_clippers_blocked_only_while_history_is_split(self):
        import csv
        from gambling.pipeline.nba import _split_identity_games
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "h.csv"
            for names, want in ((["Los Angeles Clippers", "LA Clippers"], ["Los Angeles Clippers @ Houston Rockets"]),
                                (["Los Angeles Clippers"], [])):
                with open(p, "w", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["away", "home"])
                    for n in names:
                        w.writerow([n, "Houston Rockets"])
                self.assertEqual(_split_identity_games(p, ["Los Angeles Clippers @ Houston Rockets",
                                                           "Phoenix Suns @ New Orleans Pelicans"]), want)


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class SameBoardSameHistory(unittest.TestCase):
    def test_every_chatgpt_row_reproduced(self):
        for batch, n in (("0507e090db46448dbee606da", 86), ("e50793d0f367aaaebc88a28c", 122)):
            with self.subTest(batch=batch), tempfile.TemporaryDirectory() as d:
                rep = dr.dual_run(FIX / batch, Path(d) / "out", None, authority=registry_authority(),
                                  variants=("same_history",))
                r = rep["same_history"]
                self.assertEqual((r["n"], r["matches"], r["max_abs_diff"], r["tier_differences"]), (n, n, 0.0, 0))
                self.assertEqual(r["unmatched"], [])
                self.assertEqual(r["positive_ev_only_chatgpt"], [])
                self.assertEqual(r["positive_ev_only_app"], [])


if __name__ == "__main__":
    unittest.main()
