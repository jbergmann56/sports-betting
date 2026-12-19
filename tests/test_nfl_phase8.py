"""Synthetic tickets only. No access to private account files."""
from datetime import datetime
from unittest import TestCase

from scripts.research import nfl_phase8 as p


def ticket(ref="A", **kwargs):
    row = dict(bovada_reference=ref, sport="NFL", risk_cents=200, net_pnl_cents=180, ticket_status="SETTLED",
               result="WIN", placed_utc="2026-12-12T12:00:00Z", settled_utc="2026-12-14T05:59:00Z",
               chronology="VERIFIED", archive_status="INTACT", row_source="SEALED_FILE",
               attribution_basis="original_prebet", is_primary=1, release_id="release1", release_role="CHAMPION",
               market="Spread", tier="A", segment="A", attribution_class="SHEET_SIGNAL_EXACT",
               reason_code="SIGNAL_EXACT", expectation_status="AVAILABLE", ev_placed=.025)
    return {**row, **kwargs}


class Phase8(TestCase):
    def test_cash_identity(self):
        raw = [ticket(),ticket("B")]
        csv = [dict(t,stake_usd="2.00",pnl_usd="1.80") for t in raw]
        self.assertEqual(len(p.verify_cash(raw, raw, csv)), 64)
        with self.assertRaisesRegex(ValueError, "nonunique"):
            p.verify_cash(raw,raw+[raw[0]],csv)
        with self.assertRaisesRegex(ValueError, "cash disagreement"):
            p.verify_cash(raw, raw, [dict(csv[0],pnl_usd="1.79"),dict(csv[1],pnl_usd="1.81")])

    def test_shared_release(self):
        x = p.summarize([ticket(), ticket(release_id="r2",release_role="SHADOW",is_primary=0)])
        self.assertEqual(x["primary_signals"]["bets"], 1)
        self.assertEqual(len(x["nonadditive_views"]), 2)
        self.assertEqual(x["all_settled"]["pnl_usd"], 1.8)
        self.assertIsNone(x["other"]["roi"])

    def test_partial_ev(self):
        d = p.stats([ticket(), ticket("B", result="LOSS",net_pnl_cents=-200,ev_placed=None,
                                      expectation_status="CONDITIONAL_ONLY_PUSH_PROBABILITY_UNKNOWN",
                                      attribution_class="SHEET_SIGNAL_PRICE_DIFF")])
        self.assertEqual((d["expected_n"],d["price_changes"]), (1,1))
        self.assertEqual((d["matched_expected_usd"],d["matched_actual_usd"]), (.05,1.8))
        self.assertEqual((d["roi"],d["pnl_per_bet_usd"]), (-.05,-.1))
        with self.assertRaisesRegex(ValueError,"conditional"):
            p.stats([ticket(expectation_status="UNVERIFIED")])

    def test_unverified(self):
        for change in (dict(archive_status="MODIFIED"), dict(chronology="MISSING"),
                       dict(attribution_basis="retrospective"), dict(row_source="RECORDED_ROWS")):
            with self.assertRaisesRegex(ValueError,"unverified"):
                p.summarize([ticket(**change)])

    def test_calendar_and_exclusions(self):
        rows = [ticket(),ticket("B",settled_utc="2026-12-14T06:00:00Z"),ticket("C",ticket_status="VOID")]
        windows = p.rolling(rows,datetime.fromisoformat("2026-09-21T05:00:00+00:00"),
                            datetime.fromisoformat("2026-12-15T08:00:00+00:00"))
        for weeks in (1,4,8,12):
            self.assertEqual(windows[f"2026-12-13/{weeks}w"]["all_settled"]["bets"],1)
        self.assertEqual(windows["to_date"]["all_settled"]["bets"],2)
        self.assertNotIn("2026-12-06/12w",windows)
        self.assertIsNone(windows["2026-12-06/1w"]["all_settled"]["pnl_usd"])
        html = p.render(dict(windows=windows,exports=[dict(to_utc="2026-12-15T08:00:00Z")]))
        self.assertEqual(html.count("<option "),len(windows))
        self.assertEqual(html.count("<section "),len(windows))

    def test_nonsignal_and_price(self):
        r = p.summarize([ticket(attribution_class="SHEET_SCORED_NOT_SIGNAL",reason_code="AGAINST_MODEL_PASS")])
        self.assertEqual(r["other"]["bets"],1)
        self.assertEqual(r["nonadditive_views"][0]["kind"],"against_model")
        self.assertEqual(r["primary_signals"]["bets"],0)
