"""Guard historical quote identity, market scope and chronology."""
from datetime import timedelta
from unittest import TestCase

from alternate_bovada_editions import (MARKETS, contracts, history_ok, pin, price_match, price_versions,
                                       prices, teams, utc, verify_receipt)


def fixture():
    stamp = utc("20241009134022")
    group = dict(description="Game Lines", defaultType=True, alternateType=False, markets=[])
    event = dict(type="GAMEEVENT", sport="HCKY", competitionId="23142", status="U", live=False,
                 description="Boston Bruins @ Florida Panthers", displayGroups=[group],
                 competitors=[dict(name="Florida Panthers", home=True, id="H"),
                              dict(name="Boston Bruins", home=False, id="A")],
                 startTime=int(stamp.timestamp()+100)*1000, lastModified=int(stamp.timestamp())*1000)
    for name, (code, key, sides) in MARKETS.items():
        market = dict(id=code, key=key, description=name, status="O",
                      period=dict(live=False, main=True, description="Game"), outcomes=[])
        group["markets"].append(market)
        for side in sides:
            price = dict(id="P"+code+side, american="-110")
            if code == "OU":
                price["handicap"] = "6.5"
            if code == "PL":
                price["handicap"] = "-1.5" if side == "H" else "1.5"
            market["outcomes"].append(dict(id=code+side, type=side, competitorId=side, status="O", price=price))
    return event, stamp


class HistoricalEditions(TestCase):
    def test_side_orientation_and_signed_lines(self):
        event, stamp = fixture()
        self.assertEqual(teams(event), ("BOS", "FLA"))
        pairs = prices(event, stamp)
        target = dict(ML=("H", ""), PL=("H", "-1.5"), OU=("O", "6.5"))
        self.assertEqual(contracts(pairs, target), {"ML", "PL", "OU"})
        target.update(PL=("H", "1.5"), OU=("O", "6"))
        self.assertEqual(contracts(pairs, target), {"ML"})

    def test_late_live_closed_period_and_wrong_team_rejected(self):
        for mode in ("late", "live", "closed", "period", "orientation", "alternate", "missing", "future"):
            with self.subTest(mode=mode):
                event, stamp = fixture()
                group = event["displayGroups"][0]
                market = group["markets"][0]
                if mode == "late":
                    stamp += timedelta(seconds=100)
                elif mode == "live":
                    event["live"] = True
                elif mode == "closed":
                    market["outcomes"][0]["status"] = "S"
                elif mode == "period":
                    market["period"]["main"] = False
                elif mode == "orientation":
                    market["outcomes"][0]["competitorId"] = "H"
                elif mode == "alternate":
                    group["alternateType"] = True
                elif mode == "missing":
                    group["markets"].pop()
                else:
                    event["lastModified"] += 3000
                with self.assertRaises(AssertionError):
                    prices(event, stamp)

    def test_noncomplementary_and_duplicate_prices(self):
        for field, value in (("handicap", "2.5"), ("id", "PPLH")):
            event, stamp = fixture()
            event["displayGroups"][0]["markets"][1]["outcomes"][0]["price"][field] = value
            with self.assertRaises(AssertionError):
                prices(event, stamp)

    def test_capture_retention_and_price_identity(self):
        a = dict(book_event_id="1", market_id="2", outcome_id="3", price_id="4", game_id="5",
                 market="Total", side="O", handicap="6.5", american="-110", capture_utc="20241009134022")
        b = dict(a, capture_utc="20241009181116")
        self.assertEqual(price_versions([a, b])[0]["observations"], 2)
        with self.assertRaises(AssertionError):
            price_versions([a, dict(b, handicap="6")])
        self.assertEqual(price_versions([a, dict(b, handicap="6", price_id="6")])[0]["terms"], 2)

    def test_recheck_earlier_clock_and_end_minute(self):
        cap = utc("20241009134000")
        row = dict(previous_game_id="1", end_minute_utc=cap.isoformat(), end_source_url="url",
                   end_source_sha256="hash", timing="AFTER_END_MINUTE")
        self.assertFalse(history_ok(row, cap + timedelta(seconds=59)))
        self.assertTrue(history_ok(row, cap + timedelta(seconds=60)))

    def test_receipt_digest_and_replay_timestamp(self):
        url = "https://www.bovada.lv/example"
        replay = "https://web.archive.org/web/20241009134022id_/" + url
        r = dict(original_url=url, effective_url=replay, replay_url=replay, capture_utc="20241009134022",
                 curl_exit=0, http_status="200", request_utc="2026-01-01T00:00:00Z",
                 completion_utc="2026-01-01T00:00:01Z", received_sha256=pin(b"x"), expected_sha256=pin(b"x"))
        verify_receipt(r, b"x")
        with self.assertRaises(AssertionError):
            verify_receipt(r, b"y")
        with self.assertRaises(AssertionError):
            verify_receipt(dict(r, capture_utc="20241009134021"), b"x")

    def test_price_track_requires_both_prices_and_same_line(self):
        pair = [dict(side="O", handicap="6.5", american="EVEN"),
                dict(side="U", handicap="6.5", american="-120")]
        self.assertEqual(price_match(pair, "OU", "6.5", ("100", "-120")), "LINE_AND_BOTH_PRICES_MATCH")
        self.assertEqual(price_match(pair, "OU", "6.5", ("100", "-115")), "LINE_ONLY")
        self.assertEqual(price_match(pair, "OU", "6", ("100", "-120")), "DIFFERENT_LINE")
