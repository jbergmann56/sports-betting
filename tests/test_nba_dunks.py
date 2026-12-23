"""D&T games-page capture: availability, chronology, contract matching, EV and missing-data handling.

The fixture is synthetic markup in the structure of dunksandthrees.com/games (verified 2026-12-22); values are
invented. D&T content itself is not committed (site terms restrict redistribution).
"""
import copy
import unittest
import urllib.error

from gambling.pipeline import nba_dunks as nd
from gambling.scoring.pricing import net_multiple

LOCK = ('<a href="/subscribe" class="not-link" aria-label="Premium feature"><svg class="lucide-lock">'
        '<rect></rect></svg></a>')


def _row(status, away_id, home_id, game_id, win=None, pred=None, locked=False):
    def team(tid):
        abbr = nd.TEAMS[tid][0]
        return (f'<div class="flex h-7 items-center"><img alt="{abbr} logo"> <span>9</span> '
                f'<a href="/teams/{tid}"><span>{abbr}</span></a></div>')
    if locked:
        wcell = f'<div class="flex h-14 items-center justify-end">{LOCK}</div>'
    else:
        a, h = win or ("", "")
        wcell = (f'<div class="flex h-7 items-center justify-end">{f"<span>{a}</span>" if a else ""}</div>'
                 f'<div class="flex h-7 items-center justify-end">{f"<span>{h}</span>" if h else ""}</div>')
    pa, ph = pred or ("", "")
    return (f'<tr class="border-b"><td><div class="min-w">{status}</div></td><td>{team(away_id)}{team(home_id)}</td>'
            f'<td>{wcell}</td><td><div class="flex h-7 items-center">{pa}</div>'
            f'<div class="flex h-7 items-center">{ph}</div></td><td><div class="flex h-7"></div></td>'
            f'<td><div class="relative h-14">{LOCK if locked else ""}</div></td><td></td>'
            f'<td><a href="/games/{game_id}" aria-label="Game page">Game</a></td></tr>')


DET, ATL, HOU, LAC, POR, CHA = 1610612765, 1610612737, 1610612745, 1610612746, 1610612757, 1610612766
PAGE = ("<html><body><table><tbody>"
        + _row("6:00 PM  Upd 7:11p", DET, ATL, "22600423", locked=True)
        + _row("7:00 PM  Upd 7:11p", HOU, LAC, "22600424", win=("", "62%"), pred=("108", "112"))
        + _row("9:30 PM", POR, CHA, "22600425", win=("55%", ""), pred=("111", "109"))
        + _row("Final", 1610612755, 1610612741, "22600400", win=("", "56%"), pred=("106", "108"))
        + "</tbody></table></body></html>")
CAPTURED = "2026-12-23T15:00:00Z"
EVENTS = {"e1": ("Detroit Pistons", "Atlanta Hawks", "2026-12-24T00:00:00Z"),
          "e2": ("Houston Rockets", "LA Clippers", "2026-12-24T01:00:00Z"),
          "e3": ("Portland Trail Blazers", "Charlotte Hornets", "2026-12-24T03:30:00Z"),
          "e4": ("Philadelphia 76ers", "Chicago Bulls", "2026-12-23T01:00:00Z")}


def _fm(event, market, side, odds, quote="2026-12-23T16:00:00Z", line=None):
    return {"Event ID": event, "Market": market, "Side": side, "Line": line, "American Odds": odds,
            "Quote As-Of UTC": quote, "P(Win)": 0.5, "Original Tier": "B", "Full Kelly": 0.02, "Adjusted Kelly": 0.01,
            "Dunks & Threes EV": None, "Dunks & Threes Status": "UNAVAILABLE: default"}


class Parse(unittest.TestCase):
    def test_games_states_locks_and_probabilities(self):
        g = {x["game_id"]: x for x in nd.parse_games_page(PAGE)}
        self.assertEqual(len(g), 4)
        self.assertEqual((g["22600423"]["state"], g["22600423"]["win_locked"], g["22600423"]["home_win_p"]),
                         ("UPCOMING", True, None))
        self.assertEqual(g["22600423"]["forecast_updated_text"], "7:11p")
        self.assertAlmostEqual(g["22600424"]["home_win_p"], 0.62)    # % on the home line belongs to home
        self.assertAlmostEqual(g["22600425"]["home_win_p"], 0.45)    # % on the away line -> home = 1 - p
        self.assertEqual(g["22600424"]["pred_score"], ["108", "112"])
        self.assertEqual(g["22600400"]["state"], "FINAL")
        self.assertEqual((g["22600424"]["away"], g["22600424"]["home"]), ("HOU", "LAC"))

    def test_capture_keeps_bytes_url_time_and_hash(self):
        cap = nd.load_page(PAGE.encode(), CAPTURED, "https://dunksandthrees.com/games?date=2026-12-23")
        self.assertEqual(cap["bytes"], PAGE.encode())
        self.assertEqual(cap["captured_utc"], "2026-12-23T15:00:00+00:00")
        self.assertEqual(len(cap["sha256"]), 64)
        self.assertIsNone(cap["error"])

    def test_not_a_games_page_and_naive_time(self):
        self.assertIn("PARSE_FAILED", nd.load_page(b"<html>login</html>", CAPTURED, "u")["error"])
        with self.assertRaises(ValueError):
            nd.load_page(PAGE.encode(), "2026-12-23T15:00:00", "u")


class Apply(unittest.TestCase):
    def setUp(self):
        self.cap = nd.load_page(PAGE.encode(), CAPTURED, "https://dunksandthrees.com/games?date=2026-12-23")

    def test_moneyline_ev_uses_the_exact_bovada_price(self):
        rows = [_fm("e2", "Moneyline", "Home", -150), _fm("e2", "Moneyline", "Away", 130)]
        counts = nd.apply_page(rows, self.cap, EVENTS)
        self.assertAlmostEqual(rows[0]["Dunks & Threes EV"], net_multiple(-150) * 0.62 - 0.38)
        self.assertAlmostEqual(rows[1]["Dunks & Threes EV"], 1.30 * 0.38 - 0.62)
        self.assertIn("SUPPLIED_UNCERTIFIED: D&T game 22600424", rows[0]["Dunks & Threes Status"])
        self.assertIn("Upd 7:11p", rows[0]["Dunks & Threes Status"])
        self.assertEqual(counts["valid"], 2)

    def test_away_line_probability(self):
        rows = [_fm("e3", "Moneyline", "Away", 110)]
        nd.apply_page(rows, self.cap, EVENTS)
        self.assertAlmostEqual(rows[0]["Dunks & Threes EV"], 1.10 * 0.55 - 0.45)

    def test_locked_cell_is_subscriber_only_not_a_value(self):
        rows = [_fm("e1", "Moneyline", "Home", -200)]
        nd.apply_page(rows, self.cap, EVENTS)
        self.assertIsNone(rows[0]["Dunks & Threes EV"])
        self.assertTrue(rows[0]["Dunks & Threes Status"].startswith("UNAVAILABLE_SUBSCRIBER_ONLY"))

    def test_spread_and_total_have_no_conversion(self):
        rows = [_fm("e2", "Spread", "Home", -110, line=-3.5), _fm("e2", "Total", "Over", -110, line=220.5)]
        nd.apply_page(rows, self.cap, EVENTS)
        self.assertTrue(all(r["Dunks & Threes EV"] is None and r["Dunks & Threes Status"] == nd.NO_CONVERSION
                            for r in rows))

    def test_chronology_capture_after_quote_is_refused(self):
        rows = [_fm("e2", "Moneyline", "Home", -150, quote="2026-12-23T14:00:00Z")]
        nd.apply_page(rows, self.cap, EVENTS)
        self.assertIsNone(rows[0]["Dunks & Threes EV"])
        self.assertTrue(rows[0]["Dunks & Threes Status"].startswith("UNAVAILABLE_CHRONOLOGY"))

    def test_post_tip_value_is_never_used(self):
        rows = [_fm("e4", "Moneyline", "Home", -120)]                  # final game: 56% is visible but post-tip
        nd.apply_page(rows, self.cap, EVENTS)
        self.assertIsNone(rows[0]["Dunks & Threes EV"])
        self.assertTrue(rows[0]["Dunks & Threes Status"].startswith("UNAVAILABLE_NOT_PREGAME"))
        late = nd.load_page(PAGE.encode(), "2026-12-24T01:30:00Z", "u")   # upcoming on page, but captured after tip
        rows = [_fm("e2", "Moneyline", "Home", -150, quote="2026-12-24T01:40:00Z")]
        nd.apply_page(rows, late, EVENTS)
        self.assertTrue(rows[0]["Dunks & Threes Status"].startswith("UNAVAILABLE_NOT_PREGAME"))

    def test_unverified_tip_uses_the_page_state(self):
        rows = [_fm("e2", "Moneyline", "Home", -150)]
        nd.apply_page(rows, self.cap, {"e2": ("Houston Rockets", "LA Clippers", "")})
        self.assertIsNotNone(rows[0]["Dunks & Threes EV"])
        self.assertIn("tip not verified", rows[0]["Dunks & Threes Status"])

    def test_unmatched_game_and_missing_identity(self):
        rows = [_fm("e9", "Moneyline", "Home", -150), _fm("e5", "Moneyline", "Home", -150)]
        nd.apply_page(rows, self.cap, {**EVENTS, "e5": ("Boston Celtics", "Miami Heat", "2026-12-24T00:00:00Z")})
        self.assertIn("identity not available", rows[0]["Dunks & Threes Status"])
        self.assertIn("not found once", rows[1]["Dunks & Threes Status"])

    def test_dt_never_changes_model_fields(self):
        rows = [_fm("e2", "Moneyline", "Home", -150), _fm("e1", "Moneyline", "Home", -200)]
        before = copy.deepcopy(rows)
        nd.apply_page(rows, self.cap, EVENTS)
        for a, b in zip(before, rows):
            self.assertEqual({k: v for k, v in a.items() if not k.startswith("Dunks")},
                             {k: v for k, v in b.items() if not k.startswith("Dunks")})


class Fetch(unittest.TestCase):
    def test_refusal_becomes_a_reason(self):
        def opener(req, timeout):
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)
        cap = nd.fetch_page("2026-12-23", opener=opener)
        self.assertEqual((cap["http_status"], cap["error"]), (403, "HTTP 403"))
        rows = [_fm("e2", "Moneyline", "Home", -150)]
        nd.apply_page(rows, cap, EVENTS)
        self.assertIsNone(rows[0]["Dunks & Threes EV"])
        self.assertIn("HTTP 403", rows[0]["Dunks & Threes Status"])

    def test_network_error_becomes_a_reason(self):
        def opener(req, timeout):
            raise urllib.error.URLError("offline")
        self.assertIn("FETCH_FAILED", nd.fetch_page("2026-12-23", opener=opener)["error"])

# Three rows of the real 2026-12-23 page (browser DOM, captured 2026-12-23T01:45:32Z; svg/img and class names other
# than h-7/h-14 stripped). Every Win cell is locked, so no D&T values are in it.
REAL = ('<table><tr><td><div>6:00 PM  </div></td><td><div class="h-7"> <span>9</span> <a href="/teams/1610612765"> '
        '<span>DET</span></a></div><div class="h-7"> <span>20</span> <a href="/teams/1610612737"> <span>ATL</span></a>'
        '</div></td><td><div class="h-14"><a href="/subscribe"></a></div></td><td><div class="h-7"></div><div '
        'class="h-7"></div></td><td><div class="h-7"></div><div class="h-7"></div></td><td><div class="h-14"><a '
        'href="/subscribe"> Premium</a></div></td><td></td><td><a href="/games/22600423" class="h-7"> </a></td></tr>'
        '<tr><td><div>6:00 PM  <div>Upd 7:11p</div></div></td><td><div class="h-7"> <span>21</span> <a '
        'href="/teams/1610612766"> <span>CHA</span></a></div><div class="h-7"> <span>19</span> <a '
        'href="/teams/1610612753"> <span>ORL</span></a></div></td><td><div class="h-14"><a href="/subscribe"></a>'
        '</div></td><td><div class="h-7"></div><div class="h-7"></div></td><td><div class="h-7"></div><div '
        'class="h-7"></div></td><td><div class="h-14"><a href="/subscribe"> Premium</a></div></td><td></td><td><a '
        'href="/games/22600424" class="h-7"> </a></td></tr>'
        '<tr><td><div><div>3rd</div> <div>6:33 <span></span></div> </div></td><td><div class="h-7"> <span>15</span> '
        '<a href="/teams/1610612761"> <span>TOR</span></a></div><div class="h-7"> <span>26</span> <a '
        'href="/teams/1610612764"> <span>WAS</span></a></div></td><td><div class="h-14"><a href="/subscribe"></a>'
        '</div></td><td><div class="h-7"></div><div class="h-7"></div></td><td><div class="h-7"><span>68</span></div>'
        '<div class="h-7"><span>63</span></div></td><td><div class="h-14"><a href="/subscribe"> Premium</a></div>'
        '</td><td></td><td><a href="/games/22600420" class="h-7"> </a></td></tr></table>')


class RealMarkup(unittest.TestCase):
    def test_real_public_page_rows_parse_as_locked(self):
        g = nd.parse_games_page(REAL)
        self.assertEqual([(x["game_id"], x["away"], x["home"], x["state"], x["win_locked"], x["home_win_p"])
                          for x in g],
                         [("22600423", "DET", "ATL", "UPCOMING", True, None),
                          ("22600424", "CHA", "ORL", "UPCOMING", True, None),
                          ("22600420", "TOR", "WAS", "LIVE", True, None)])
        self.assertEqual(g[1]["forecast_updated_text"], "7:11p")


if __name__ == "__main__":
    unittest.main()


class SheetHandOff(unittest.TestCase):
    def test_default_placeholder_is_the_only_status_dropped(self):
        from gambling.betsheets import contract as c
        from gambling.pipeline.nba_fullmarket import DUNKS_STATUS
        self.assertTrue(DUNKS_STATUS.startswith(c._DEFAULT_BASELINE_STATUS))
        self.assertFalse(nd.NO_CONVERSION.startswith(c._DEFAULT_BASELINE_STATUS))
