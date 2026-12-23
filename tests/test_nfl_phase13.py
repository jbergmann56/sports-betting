"""Synthetic account rows only. No private identifiers in report output."""
from datetime import datetime, date
import json
import unittest

from tests.test_nfl_phase8 import ticket
from scripts import nfl_performance as dash


class PerformanceTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime.fromisoformat("2026-09-20T05:00:00Z")
        self.end = datetime.fromisoformat("2026-12-15T14:16:08Z")
        self.season = date(2026, 9, 9)

    def views(self, rows):
        return dash.periods(rows, self.start, self.end, self.season)

    def test_boundaries(self):
        rows = [ticket("early", settled_utc="2026-12-09T05:59:59Z"),
                ticket("first", settled_utc="2026-12-09T06:00:00Z"),
                ticket("last", settled_utc=self.end.isoformat())]
        w = self.views(rows)
        self.assertEqual(w["7 days"]["all"]["bets"], 2)
        self.assertEqual(w["30 days"]["all"]["bets"], 3)
        self.assertEqual(w["60 days"]["coverage"], "Covered")
        for k in ("90 days", "180 days", "365 days", "Season to date", "Lifetime"):
            self.assertEqual(w[k]["coverage"], "Partial")
        with self.assertRaises(ValueError):
            self.views([ticket(settled_utc="2026-12-15T14:16:09Z")])

    def test_primary_and_repeated_releases(self):
        a = ticket("secret-test-ticket")
        b = dict(a, is_primary=0, release_id="shadow", release_role="SHADOW")
        c = ticket("miss", result="LOSS", net_pnl_cents=-200, release_id=None,
                   attribution_class="PRE_ARCHIVE", reason_code="PRE_ARCHIVE",
                   ev_placed=None, expectation_status="NO_MODEL_PROBABILITY")
        d = ticket("push", net_pnl_cents=0, result="PUSH", ev_placed=None,
                   expectation_status="CONDITIONAL_ONLY_PUSH_PROBABILITY_UNKNOWN")
        w = self.views([a,b,c,d,ticket("void", ticket_status="VOID")])["7 days"]
        self.assertEqual(w["all"]["bets"], 3)
        self.assertEqual(w["all"]["pushes"], 1)
        self.assertEqual(w["all"]["pnl_usd"], -.2)
        self.assertEqual(w["all"]["expected_n"], 1)
        self.assertEqual(w["all"]["matched_actual_usd"], 1.8)
        self.assertEqual(w["all"]["matched_expected_usd"], .05)
        self.assertEqual(w["unmatched"]["bets"], 1)
        self.assertEqual(w["signals"]["bets"], 2)
        self.assertEqual(len(w["cohorts"]), 2)
        self.assertNotIn("secret-test-ticket", json.dumps(w))
        with self.assertRaises(ValueError):
            self.views([a,a])
        with self.assertRaises(ValueError):
            self.views([a,dict(b,net_pnl_cents=4)])

    def test_unknowns_and_against_model(self):
        against = ticket(attribution_class="SHEET_SCORED_NOT_SIGNAL", reason_code="AGAINST_MODEL_PASS",
                         signal_basis="NOT_SIGNAL:ORIGINAL_MODEL", ev_placed=None)
        w = self.views([against])["30 days"]
        self.assertEqual(w["against"]["bets"], 1)
        self.assertIsNone(w["all"]["matched_actual_usd"])
        self.assertIsNone(w["unmatched"]["pnl_usd"])
        self.assertEqual(w["signals"]["bets"], 0)
        with self.assertRaises(ValueError):
            self.views([dict(against, chronology="UNKNOWN")])

    def test_dst_and_empty(self):
        w = dash.periods([], self.start, datetime.fromisoformat("2026-11-03T15:00:00Z"), self.season)
        self.assertEqual(w["7 days"]["start"], "2026-10-28T00:00:00-05:00")
        self.assertIsNone(w["7 days"]["all"]["roi"])
        self.assertEqual(w["7 days"]["all"]["bets"], 0)

    def test_authorization_and_safe_render(self):
        row = ticket(release_authorized=False, original_status="QUALIFIED_NOT_WAGER_AUTHORIZED",
                     release_id="</script><img>")
        view = self.views([row])
        auth = view["Lifetime"]["cohorts"][0]["authorization"]
        self.assertEqual(auth, [dict(status=row["original_status"], release_permission="False")])
        page = dash.render({"periods":view})
        self.assertNotIn("</script><img>", page)
        self.assertNotIn("__DATA__", page)

    def test_reconciliation_and_insufficient_coverage(self):
        for n in [7,30,60,90,180,365]:
            data = self.views([ticket(),ticket("B", result="LOSS", net_pnl_cents=-200)])
            w = data[f"{n} days"]
            self.assertEqual(sum(w["daily_cents"].values()), -20)
            self.assertEqual(w["all"]["pnl_per_bet_usd"], -.1)
            self.assertAlmostEqual(w["all"]["roi"], -.05)
        with self.assertRaises(ValueError):
            self.views([ticket(is_primary=0)])
        with self.assertRaises(ValueError):
            self.views([ticket(settled_utc="2026-12-12T01:00:00")])

    def test_research_never_inherits_release_permission(self):
        for prefix in ("", "NOT_SIGNAL:"):
            row = ticket(signal_basis=prefix+"RESEARCH_BROAD_V3",
                         release_authorized=True, original_status="PRODUCTION_QUALIFIED",
                         research_authorization="RESEARCH_ONLY_NOT_AUTHORIZED")
            if prefix:
                row.update(attribution_class="SHEET_SCORED_NOT_SIGNAL", reason_code="AGAINST_MODEL_RESEARCH_EV")
            def auth():
                return self.views([row])["Lifetime"]["cohorts"][0]["authorization"][0]
            self.assertEqual(auth(), dict(status="RESEARCH_ONLY_NOT_AUTHORIZED", release_permission="False"))
            row.pop("research_authorization")
            self.assertEqual(auth(), dict(status="RESEARCH_AUTHORIZATION_MISSING", release_permission="False"))
            row["research_authorization"] = "True"
            with self.assertRaises(ValueError):
                auth()
