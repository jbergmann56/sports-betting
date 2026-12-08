"""Balance-chain exception: an offsetting casino-session snapshot pair is explained; anything else stays a break."""
import unittest

from gambling.accounts.exports import OFFSETTING_CASINO_SNAPSHOT, balance_chain


def tx(i, ts, delta, bal, cat):
    return {"id": i, "timestamp": ts, "aggregate": {"wallet": {"currency": "USD", "category": cat,
            "delta": {"total": delta}, "balance": {"total": bal}}}}


class OffsettingCasinoSnapshot(unittest.TestCase):
    def chain(self, mid_cat):
        # 2026-12-04 pattern: casino record reports $4 low, the next record restores the chain
        items = [tx("a", "2026-12-04T05:37:14.085Z", 19.26, 490.89, "BGS-SB-ST"),
                 tx("b", "2026-12-04T05:37:14.918Z", 45.0, 531.89, mid_cat),
                 tx("c", "2026-12-04T05:46:02.053Z", 0, 535.89, "BGS-SB-ST"),
                 tx("d", "2026-12-04T05:46:03.658Z", -5.0, 530.89, "CA-ST")]
        return balance_chain(items, by_category=False)["ALL|USD"]

    def test_casino_pair_is_explained(self):
        c = self.chain("CA-ST")
        self.assertEqual((c["breaks"], c["breaks_not_same_timestamp"], c["breaks_explained"]), (2, 0, 2))
        self.assertTrue(all(b["explained_by"] == OFFSETTING_CASINO_SNAPSHOT for b in c["break_details"]))

    def test_same_pattern_outside_casino_stays_unexplained(self):
        c = self.chain("BGS-SB-ST")
        self.assertEqual((c["breaks_not_same_timestamp"], c["breaks_explained"]), (2, 0))


if __name__ == "__main__":
    unittest.main()
