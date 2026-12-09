"""Ticket -> sealed sheet-row attribution (docs/betsheets/attribution-spec.md, D1-D5)."""
import json
import unittest
from datetime import datetime, timezone

from gambling.accounts.sheet_links import classify, ev_bucket, research_segment

FIRST = {"NBA": datetime(2026, 11, 28, tzinfo=timezone.utc)}


def ticket(**kw):
    leg = {"event_id": 100, "event_date": "2026-12-10T00:00:00Z", "period": "Game"}
    t = dict(bovada_reference="T1", placed_utc="2026-12-09T20:00:00+00:00", settled_utc="2026-12-10T03:00:00+00:00",
             ticket_status="SETTLED", bet_type="Single", sport="NBA", market="Spread", is_live=0,
             away="Boston Celtics", home="Atlanta Hawks", selection="Boston Celtics -5", direction="Away",
             price_american=-110.0, risk_cents=11000, net_pnl_cents=10000, result="WIN", period="Game",
             legs_json=json.dumps([leg]))
    t.update(kw)
    return t


def row(run, scored, **kw):
    r = dict(sport="NBA", event_id="100", market="Spread", side="Away", line="-5.0", american_odds="-110.0",
             away="Boston Celtics", home="Atlanta Hawks", start_time_utc="2026-12-10T00:00:00+00:00",
             model_release_id="NBA_R4_V27_20261030", release_role="CHAMPION", original_tier="B",
             model_status="EVALUATED", ev="0.05", research_ev="", research_release_id="NBA_V3_FULL_MARKET_20261122",
             quote_as_of_utc=scored, score_as_of_utc=scored, _run_key=f"NBA:2026-12-10:{run}", _run_dir=run,
             _seal="INTACT", _started=scored)
    r.update(kw)
    return r


class Classify(unittest.TestCase):
    def test_exact_signal_latest_run_before_placement(self):                         # D1
        rows = [row("A", "2026-12-09T14:00:00+00:00"), row("B", "2026-12-09T18:00:00+00:00"),
                row("C", "2026-12-09T21:00:00+00:00")]                                   # C is after the bet
        [lk] = classify(ticket(), rows, FIRST)
        self.assertEqual((lk["attribution_class"], lk["run_dir"], lk["segment"]), ("SHEET_SIGNAL_EXACT", "B", "B"))

    def test_price_difference_still_counts(self):                                      # D2
        [lk] = classify(ticket(price_american=-115.0), [row("A", "2026-12-09T14:00:00+00:00")], FIRST)
        self.assertEqual(lk["attribution_class"], "SHEET_SIGNAL_PRICE_DIFF")
        self.assertIn("placed -115", lk["reason"])

    def test_two_releases_each_credited_native_first(self):                            # D3
        s = "2026-12-09T14:00:00+00:00"
        rows = [row("A", s, model_release_id="NBA_R3_20261029", release_role="CHALLENGER", ev="", original_tier="NONE",
                    model_status="NOT_EVALUATED_BY_MODEL", research_ev="0.03"),
                row("A", s)]
        links = classify(ticket(), rows, FIRST)
        self.assertEqual([(lk["release_id"], lk["signal_basis"]) for lk in links],
                         [("NBA_R4_V27_20261030", "ORIGINAL_MODEL"),
                          ("NBA_V3_FULL_MARKET_20261122", "RESEARCH_BROAD_V3")])
        self.assertEqual(links[1]["segment"], "V3 EV 2-5%")

    def test_research_repeated_under_r4_and_r3_is_one_view(self):
        s = "2026-12-09T14:00:00+00:00"
        common = dict(ev="", original_tier="NONE", model_status="NOT_EVALUATED_BY_MODEL", research_ev="0.08")
        rows = [row("A", s, **common), row("A", s, model_release_id="NBA_R3_20261029", release_role="CHALLENGER",
                                           **common)]
        self.assertEqual(len(classify(ticket(), rows, FIRST)), 1)

    def test_against_model(self):                                                      # D4
        [lk] = classify(ticket(), [row("A", "2026-12-09T14:00:00+00:00", ev="-0.03", original_tier="Pass")], FIRST)
        self.assertEqual((lk["attribution_class"], lk["segment"]), ("SHEET_SCORED_NOT_SIGNAL", "Pass"))

    def test_other_classes(self):
        s = "2026-12-09T14:00:00+00:00"
        rows = [row("A", s)]
        self.assertEqual(classify(ticket(bet_type="Parlay"), rows, FIRST)[0]["attribution_class"], "MULTI_LEG")
        self.assertEqual(classify(ticket(sport="NHL"), rows, FIRST)[0]["reason"], "sport not in the first build (D5)")
        self.assertEqual(classify(ticket(is_live=1), rows, FIRST)[0]["reason"], "live bet")
        self.assertEqual(classify(ticket(placed_utc="2026-11-20T00:00:00+00:00"), rows, FIRST)[0]["attribution_class"],
                         "PRE_ARCHIVE")
        self.assertEqual(classify(ticket(selection="Boston Celtics -4.5"), rows, FIRST)[0]["reason"],
                         "game on a recorded sheet, but not this side and line scored before placement")
        other_game = json.dumps([{"event_id": 999, "event_date": "2026-12-11T00:00:00Z", "period": "Game"}])
        self.assertEqual(classify(ticket(legs_json=other_game, away="X", home="Y"), rows, FIRST)[0]["reason"],
                         "no recorded run covered this game (gap in the run archive)")
        self.assertEqual(classify(ticket(), [row("A", "2026-12-09T21:00:00+00:00")], FIRST)[0]["attribution_class"],
                         "NOT_ON_SHEET")                                                  # scored after the bet

    def test_broken_seal_is_not_used(self):
        [lk] = classify(ticket(), [row("A", "2026-12-09T14:00:00+00:00", _seal="MODIFIED")], FIRST)
        self.assertEqual((lk["attribution_class"], lk["reason"]),
                         ("NOT_ON_SHEET", "seal broken on the only matching run"))

    def test_buckets(self):
        self.assertEqual([ev_bucket(x) for x in (0.005, 0.03, 0.07, 0.2)], ["0-2%", "2-5%", "5-10%", "10%+"])
        self.assertEqual(research_segment("NBA_V3_FULL_MARKET_20261122", 0.0875), "V3 EV 5-10%")


if __name__ == "__main__":
    unittest.main()
