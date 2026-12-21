"""Synthetic tests for Phase 3 retrospective V4/V5 comparisons (research only)."""

import copy
import unittest

from gambling.betsheets.ncaabb_operational.comparison_input import (
    summarize,
    validate_terms,
)
from gambling.betsheets.ncaabb_operational.retrospective import compare

FP = "f" * 64


def contract(
    game,
    market,
    side,
    line,
    odds,
    model,
    ev=0.05,
    seg="SEG-A Early",
    status="RESEARCH ONLY - quote timing unverified",
):
    row = [None] * 30
    row[2], row[3], row[5], row[6], row[7] = market, side, line, odds, model
    row[11], row[15], row[17], row[24] = ev, status, seg, game
    return row


def hist(*rows, complete=True):
    return dict(
        fingerprint=FP, rows=list(rows), span=(None, None, None, None, complete)
    )


def acct(
    ref,
    net,
    market="Spread",
    four=True,
    year=True,
    decision="Line or odds differ",
    segment=None,
    state="SETTLED",
):
    return dict(
        ref=ref,
        decision=decision,
        state=state,
        segment=segment,
        market=market,
        net=net,
        four=four,
        year=year,
    )


def ticket(
    ref,
    market="Spread",
    side="Away",
    line=-3.5,
    odds=-110,
    regime="Early",
    v4=(0.04, "SEG-A Early"),
    v5=(None, ""),
):
    return dict(
        ref=ref,
        market=market,
        side=side,
        line=line,
        odds=odds,
        regime=regime,
        V4=dict(ev=v4[0], segment=v4[1]),
        V5=dict(ev=v5[0], segment=v5[1]),
    )


def packet(*tickets):
    return dict(fingerprint=FP, tickets=list(tickets))


class Retrospective(unittest.TestCase):
    def test_exact_and_similar_cash_reconstructed_in_cents(self):
        rows = [contract("g1", "Spread", "Away", -2.5, -110, "V4")]
        h = hist(acct("A", 1000), acct("B", -1100, four=False), acct("C", 909))
        p = packet(
            ticket("A"),
            ticket("B"),
            ticket("C", regime="Established", v4=(0.02, "OTHER")),
        )
        self.assertEqual(compare(rows, h, p), [[1, 10.0, 2, -1.0, 2, 19.09, 3, 8.09]])

    def test_alignment_unscored_blocked_and_empty_cohorts_are_none(self):
        rows = [
            contract("g1", "Spread", "Away", -2.5, -110, "V4"),
            contract(
                "g1",
                "Spread",
                "Home",
                2.5,
                -110,
                "V4",
                ev=None,
                status="NOT EVALUATED BY MODEL",
            ),
            contract(
                "g1",
                "Total",
                "Over",
                140.5,
                -110,
                "V5",
                ev=0.1,
                status="BLOCKED - stale",
            ),
            contract("g1", "Moneyline", "Away", None, -150, "V4", seg="SEG-M Early"),
        ]
        out = compare(rows, hist(acct("A", 500)), packet(ticket("A")))
        self.assertEqual(len(out), len(rows))
        self.assertTrue(all(len(x) == 8 for x in out))
        self.assertEqual(out[0], [1, 5.0, 1, 5.0, 1, 5.0, 1, 5.0])
        self.assertEqual(out[1:], [[None] * 8] * 3)

    def test_regime_inferred_from_v4_segment_or_keyword_and_blank_never_matches(self):
        rows = [
            contract("g1", "Spread", "Away", -1.5, -110, "V5", seg="SEG-B"),
            contract("g1", "Spread", "Away", -1.5, -110, "V4", seg="X Established"),
            contract("g2", "Spread", "Away", -1.5, -110, "V4", seg=""),
        ]
        t = ticket("A", regime="Established", v4=(0.1, ""), v5=(0.1, "SEG-B"))
        h, p = hist(acct("A", 100)), packet(t)
        out = compare(rows, h, p)
        self.assertEqual(out[0][:4], [1, 1.0, 1, 1.0])  # V5 via game V4 regime
        self.assertEqual(out[1][:4], [None] * 4)  # blank ticket segment
        self.assertEqual(out[2][:4], [None] * 4)  # blank board segment
        self.assertEqual(out[1][4:], [1, 1.0, 1, 1.0])  # similar ignores segment
        self.assertEqual(compare(rows, h, p, board_regime="Early")[0][:4], [None] * 4)
        self.assertEqual(
            compare(rows, h, p, board_regime={"g1": "Established"})[0][:2], [1, 1.0]
        )

    def test_similar_keys_side_and_signs_without_total_price_bucket(self):
        rows = [
            contract("g1", "Spread", "Away", 3.5, -110, "V4"),
            contract("g1", "Moneyline", "Home", None, 120, "V4"),
            contract("g1", "Total", "Under", 150.5, -105, "V4"),
        ]
        h = hist(
            acct("S", 100),
            acct("M", 200, "Moneyline"),
            acct("N", 300, "Moneyline"),
            acct("T", 400, "Total"),
            acct("U", 500, "Total"),
        )
        p = packet(
            ticket("S", line=-3.5),  # wrong sign
            ticket("M", "Moneyline", "Home", None, 150, "Established"),
            ticket("N", "Moneyline", "Home", None, -150),  # wrong sign
            ticket("T", "Total", "Under", 120.5, -130),
            ticket("U", "Total", "Over", 150.5, -105),
        )  # wrong side
        sim = [x[4:6] for x in compare(rows, h, p)]
        self.assertEqual(sim, [[None, None], [1, 2.0], [1, 4.0]])

    def test_models_kept_separate_and_only_positive_ev_supported(self):
        rows = [
            contract("g1", "Spread", "Away", -1.5, -110, "V4"),
            contract("g1", "Spread", "Away", -1.5, -110, "V5"),
        ]
        h = hist(acct("A", 100), acct("B", 200), acct("C", 400))
        p = packet(
            ticket("A", v4=(0.1, "SEG-A Early"), v5=(0.0, "SEG-A Early")),
            ticket("B", v4=(None, "SEG-A Early"), v5=(0.2, "SEG-A Early")),
            ticket("C", v4=(-0.1, "SEG-A Early"), v5=(0.3, "SEG-A Early")),
        )
        out = compare(rows, h, p)
        self.assertEqual(out[0][4:6], [1, 1.0])
        self.assertEqual(out[1][4:6], [2, 6.0])

    def test_incomplete_year_coverage_gives_none_ytd(self):
        rows = [contract("g1", "Spread", "Away", -1.5, -110, "V4")]
        out = compare(
            rows, hist(acct("A", 100, year=None), complete=False), packet(ticket("A"))
        )
        self.assertEqual(out, [[1, 1.0, None, None, 1, 1.0, None, None]])

    def test_rejections(self):
        rows = [contract("g1", "Spread", "Away", -1.5, -110, "V4")]
        good = hist(acct("A", 100))
        cases = [
            (good, dict(packet(ticket("A")), fingerprint="stale")),
            (good, packet(ticket("A"), ticket("A"))),
            (good, packet(ticket("Z"))),
            (
                hist(
                    acct("A", 100, segment="SEG-A Early", decision="Verified original")
                ),
                packet(ticket("A")),
            ),
            (hist(acct("A", 100, decision="Live ticket")), packet(ticket("A"))),
            (hist(acct("A", 100, state="OPEN")), packet(ticket("A"))),
            (hist(acct("A", 100, market="Total")), packet(ticket("A"))),
            (hist(acct("A", 1.0)), packet(ticket("A"))),
            (good, packet(dict(ticket("A"), extra=1))),
            (good, packet(ticket("A", side="Over"))),
            (good, packet(ticket("A", regime="Late"))),
            (good, packet(ticket("A", line=None))),
            (good, packet(ticket("A", v4=(float("inf"), "S")))),
            (hist(acct("A", 1), acct("A", 2)), packet(ticket("A"))),
        ]
        for h, p in cases:
            with self.subTest(p=p, h=h), self.assertRaises(ValueError):
                compare(rows, h, p)

    def test_inputs_not_mutated(self):
        rows = [contract("g1", "Spread", "Away", -1.5, -110, "V4")]
        h, p = hist(acct("A", 100)), packet(ticket("A"))
        before = copy.deepcopy((rows, h, p))
        compare(rows, h, p)
        self.assertEqual((rows, h, p), before)


class ComparisonInput(unittest.TestCase):
    def test_terms_are_checked_against_account(self):
        terms = dict(
            selection="Team -3.5",
            direction="Away",
            price_american=-110,
            market="Spread",
        )
        validate_terms(ticket("A"), terms)
        for key, value in [
            ("direction", "Home"),
            ("selection", "Team -2.5"),
            ("price_american", -115),
            ("market", "Moneyline"),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_terms(ticket("A"), dict(terms, **{key: value}))

    def test_disjoint_ledger_summary_and_overlap(self):
        a = ticket("A", v5=(0.05, "S"))
        b = ticket("B", v4=(None, ""))
        c = ticket("C", v4=(-0.03, ""), v5=(0, ""))
        h = hist(acct("A", 92), acct("B", -600, four=False), acct("C", 0))
        values = summarize([a, b, c], h)
        self.assertEqual(
            values[2:],
            [
                ["Both", 1, 0.92, 1, 0.92],
                ["Neither", 1, 0, 1, 0],
                ["Unresolved", 0, None, 1, -6],
            ],
        )
        self.assertEqual(sum(x[3] for x in values), 3)
        h["span"] = (None, None, None, None, False)
        self.assertTrue(all(x[3:] == [None, None] for x in summarize([a, b, c], h)))

    def test_unknown_model_result_does_not_mean_neither(self):
        with self.assertRaisesRegex(ValueError, "Partial comparison"):
            summarize([ticket("A")], hist(acct("A", 100)))


if __name__ == "__main__":
    unittest.main()
