"""Forecast Card games-page capture: availability, chronology, team matching, EV and missing-data handling.

The fixture markup mirrors the real structure of theforecastcard.com/nba/<date> (verified live 2026-12-26, see
gambling/pipeline/nba_forecastcard.py's module docstring for the exact source facts); values are invented except
where noted. Forecast Card content itself is not committed (site terms/attribution not reviewed for redistribution).
"""
import copy
import unittest
import urllib.error

from gambling.pipeline import nba_forecastcard as fc
from gambling.scoring.pricing import net_multiple


def _team_row(fav_underdog, abbr, nickname, win_p=None, actual=None):
    nums = (f'<span class="team-actual">{actual}</span>' if actual is not None else
            f'<span class="team-winprob team-winprob--hero">{win_p}</span>' if win_p else '')
    return (f'<div class="team-row {fav_underdog}" style="--team-color: #000;"><div class="team-id">'
            f'<span class="team-logo-wrap"><img class="team-logo" alt=""><span class="team-logo-fallback" '
            f'style="display:none;">{abbr}</span></span><span class="team-rank" title="Model rank">#1</span>'
            f'<span class="team-name" title="{nickname}">{nickname}</span></div><div class="team-nums">{nums}'
            f'</div></div><div class="win-prob-bar"><span></span></div>')


def _card(game_id, away, home, kickoff_utc, rows, started=False, final_text="Final"):
    time_html = (f'<time class="card-kickoff card-kickoff--started" data-final="{kickoff_utc}" '
                f'datetime="{kickoff_utc}">{final_text}</time>' if started else
                f'<time class="card-kickoff" data-kickoff="{kickoff_utc}" datetime="{kickoff_utc}">Sat</time>')
    return (f'<div class="game-card game-card--sheet" id="g-{game_id}" '
            f'data-search="x y z {away.lower()} {home.lower()}"><div class="card-head">{time_html}</div>'
            + "".join(rows) + '</div>')


RUN_STATUS = '<div class="run-status">Updated <span data-relative-time="2026-12-26T02:07:53.985636+00:00">3h ago</span></div>'
PAGE = ("<html><body>" + RUN_STATUS + "<div data-view-panel=\"games\"><div class=\"game-grid\">"
        + _card("0022600438", "POR", "WAS", "2026-12-26T18:00:00+00:00",
                [_team_row("is-favorite", "POR", "Trail Blazers", win_p="66.9%"),
                 _team_row("is-underdog", "WAS", "Wizards", win_p="33.1%")])
        + _card("0022600439", "CHA", "ATL", "2026-12-26T20:30:00+00:00",
                [_team_row("is-underdog", "CHA", "Hornets", win_p="39.8%"),
                 _team_row("is-favorite", "ATL", "Hawks", win_p="60.2%")])
        + _card("0022600400", "WAS", "BKN", "2026-12-20T20:00:00+00:00",
                [_team_row("is-underdog is-loser", "WAS", "Wizards", actual="102"),
                 _team_row("is-favorite is-winner", "BKN", "Nets", actual="105")], started=True)
        + "</div></div></body></html>")
CAPTURED = "2026-12-26T15:00:00Z"
EVENTS = {"e1": ("Portland Trail Blazers", "Washington Wizards", "2026-12-27T00:00:00Z"),
          "e2": ("Charlotte Hornets", "Atlanta Hawks", "2026-12-27T01:30:00Z"),
          "e3": ("Washington Wizards", "Brooklyn Nets", "2026-12-21T01:00:00Z")}


def _fm(event, market, side, odds, quote="2026-12-26T16:00:00Z", line=None):
    return {"Event ID": event, "Market": market, "Side": side, "Line": line, "American Odds": odds,
            "Quote As-Of UTC": quote, "P(Win)": 0.5, "Original Tier": "B", "Full Kelly": 0.02, "Adjusted Kelly": 0.01,
            "Forecast Card EV": None, "Forecast Card Status": "UNAVAILABLE: default"}


class Parse(unittest.TestCase):
    def test_games_states_and_probabilities(self):
        g = {x["game_id"]: x for x in fc.parse_games_page(PAGE)}
        self.assertEqual(len(g), 3)
        self.assertEqual((g["0022600438"]["away"], g["0022600438"]["home"], g["0022600438"]["state"]),
                         ("POR", "WAS", "UPCOMING"))
        self.assertAlmostEqual(g["0022600438"]["home_win_p"], 0.331)   # WAS (home) win cell -> home probability
        self.assertAlmostEqual(g["0022600439"]["home_win_p"], 0.602)
        self.assertEqual(g["0022600438"]["home_nickname"], "Wizards")
        self.assertEqual(g["0022600400"]["state"], "STARTED")
        self.assertIsNone(g["0022600400"]["home_win_p"])

    def test_capture_keeps_bytes_url_time_and_hash(self):
        cap = fc.load_page(PAGE.encode(), CAPTURED, "https://theforecastcard.com/nba/2026-12-26")
        self.assertEqual(cap["bytes"], PAGE.encode())
        self.assertEqual(cap["captured_utc"], "2026-12-26T15:00:00+00:00")
        self.assertEqual(len(cap["sha256"]), 64)
        self.assertIsNone(cap["error"])

    def test_not_a_games_page_and_naive_time(self):
        self.assertIn("PARSE_FAILED", fc.load_page(b"<html>login</html>", CAPTURED, "u")["error"])
        with self.assertRaises(ValueError):
            fc.load_page(PAGE.encode(), "2026-12-26T15:00:00", "u")


class Apply(unittest.TestCase):
    def setUp(self):
        self.cap = fc.load_page(PAGE.encode(), CAPTURED, "https://theforecastcard.com/nba/2026-12-26")

    def test_moneyline_ev_uses_the_exact_bovada_price(self):
        rows = [_fm("e1", "Moneyline", "Home", 130), _fm("e1", "Moneyline", "Away", -150)]
        counts = fc.apply_page(rows, self.cap, EVENTS)
        self.assertAlmostEqual(rows[0]["Forecast Card EV"], 1.30 * 0.331 - 0.669)
        self.assertAlmostEqual(rows[1]["Forecast Card EV"], net_multiple(-150) * 0.669 - 0.331)
        self.assertIn("SUPPLIED_UNCERTIFIED: Forecast Card game 0022600438", rows[0]["Forecast Card Status"])
        self.assertEqual(counts["valid"], 2)

    def test_away_line_probability(self):
        rows = [_fm("e2", "Moneyline", "Away", -140)]
        fc.apply_page(rows, self.cap, EVENTS)
        self.assertAlmostEqual(rows[0]["Forecast Card EV"], net_multiple(-140) * 0.398 - 0.602)

    def test_spread_and_total_have_no_conversion(self):
        rows = [_fm("e1", "Spread", "Home", -110, line=-3.5), _fm("e1", "Total", "Over", -110, line=220.5)]
        fc.apply_page(rows, self.cap, EVENTS)
        self.assertTrue(all(r["Forecast Card EV"] is None and r["Forecast Card Status"] == fc.NO_CONVERSION
                            for r in rows))

    def test_chronology_capture_after_quote_is_refused(self):
        rows = [_fm("e1", "Moneyline", "Home", 130, quote="2026-12-26T14:00:00Z")]
        fc.apply_page(rows, self.cap, EVENTS)
        self.assertIsNone(rows[0]["Forecast Card EV"])
        self.assertTrue(rows[0]["Forecast Card Status"].startswith("UNAVAILABLE_CHRONOLOGY"))

    def test_post_tip_value_is_never_used(self):
        rows = [_fm("e3", "Moneyline", "Home", -120, quote="2026-12-20T21:00:00Z")]   # STARTED card: 56% not used
        fc.apply_page(rows, self.cap, EVENTS)
        self.assertIsNone(rows[0]["Forecast Card EV"])
        self.assertTrue(rows[0]["Forecast Card Status"].startswith("UNAVAILABLE_NOT_PREGAME"))
        late = fc.load_page(PAGE.encode(), "2026-12-27T00:30:00Z", "u")   # upcoming on page, captured after tip
        rows = [_fm("e1", "Moneyline", "Home", 130, quote="2026-12-27T00:40:00Z")]
        fc.apply_page(rows, late, EVENTS)
        self.assertTrue(rows[0]["Forecast Card Status"].startswith("UNAVAILABLE_NOT_PREGAME"))

    def test_unverified_tip_uses_the_page_state(self):
        rows = [_fm("e1", "Moneyline", "Home", 130)]
        fc.apply_page(rows, self.cap, {"e1": ("Portland Trail Blazers", "Washington Wizards", "")})
        self.assertIsNotNone(rows[0]["Forecast Card EV"])
        self.assertIn("tip not verified", rows[0]["Forecast Card Status"])

    def test_unmatched_game_and_missing_identity(self):
        rows = [_fm("e9", "Moneyline", "Home", -150),
                _fm("e5", "Moneyline", "Home", -150)]
        fc.apply_page(rows, self.cap, {**EVENTS, "e5": ("Boston Celtics", "Miami Heat", "2026-12-27T00:00:00Z")})
        self.assertIn("identity not available", rows[0]["Forecast Card Status"])
        self.assertIn("not found once", rows[1]["Forecast Card Status"])

    def test_forecast_card_never_changes_model_fields(self):
        rows = [_fm("e1", "Moneyline", "Home", 130), _fm("e2", "Moneyline", "Home", -200)]
        before = copy.deepcopy(rows)
        fc.apply_page(rows, self.cap, EVENTS)
        for a, b in zip(before, rows):
            self.assertEqual({k: v for k, v in a.items() if not k.startswith("Forecast")},
                             {k: v for k, v in b.items() if not k.startswith("Forecast")})


class Fetch(unittest.TestCase):
    def test_refusal_becomes_a_reason(self):
        def opener(req, timeout):
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)
        cap = fc.fetch_page("2026-12-26", opener=opener)
        self.assertEqual((cap["http_status"], cap["error"]), (403, "HTTP 403"))
        rows = [_fm("e1", "Moneyline", "Home", 130)]
        fc.apply_page(rows, cap, EVENTS)
        self.assertIsNone(rows[0]["Forecast Card EV"])
        self.assertIn("HTTP 403", rows[0]["Forecast Card Status"])

    def test_network_error_becomes_a_reason(self):
        def opener(req, timeout):
            raise urllib.error.URLError("offline")
        self.assertIn("FETCH_FAILED", fc.fetch_page("2026-12-26", opener=opener)["error"])


# One real game card, captured live from theforecastcard.com/nba/2026-12-26 (2026-12-26T02:07Z model run) via the
# built-in browser's DOM serialization; only the whitespace noise between tags was collapsed.
REAL = ('<div class="game-card game-card--sheet" id="g-0022600438" data-search="was wizards washington washington '
        'wizards por trail blazers portland portland trail blazers por was">'
        '<div class="card-head"><time class="card-kickoff" data-kickoff="2026-12-26T18:00:00+00:00" '
        'datetime="2026-12-26T18:00:00+00:00">Sat, Dec 26 · 12:00 PM</time></div>'
        '<div class="team-row is-favorite" style="--team-color: #E03A3E;"><div class="team-id">'
        '<span class="team-logo-wrap"><img class="team-logo" alt="" src="x"><span class="team-logo-fallback" '
        'style="display:none;background:#E03A3E;">POR</span></span><span class="team-rank" title="Model rank: '
        '10th">#10</span><span class="team-name team-name--long" title="Trail Blazers">Trail Blazers</span></div>'
        '<div class="team-nums"><span class="team-winprob team-winprob--hero">66.9%</span>'
        '<span class="team-score team-score--sub">112.7</span></div></div>'
        '<div class="win-prob-bar" title="Win chance: POR 66.9%, WAS 33.1%"><span style="width: 66.9%"></span></div>'
        '<div class="team-row is-underdog" style="--team-color: #002B5C;"><div class="team-id">'
        '<span class="team-logo-wrap"><img class="team-logo" alt="" src="x"><span class="team-logo-fallback" '
        'style="display:none;background:#002B5C;">WAS</span></span><span class="team-rank" title="Model rank: '
        '27th">#27</span><span class="team-name" title="Wizards">Wizards</span></div><div class="team-nums">'
        '<span class="team-winprob team-winprob--hero">33.1%</span><span class="team-score team-score--sub">'
        '106.8</span></div></div></div>')


class RealMarkup(unittest.TestCase):
    def test_real_public_page_card_parses(self):
        g = fc.parse_games_page(REAL)
        self.assertEqual(len(g), 1)
        self.assertEqual((g[0]["game_id"], g[0]["away"], g[0]["home"], g[0]["state"]),
                         ("0022600438", "POR", "WAS", "UPCOMING"))
        self.assertAlmostEqual(g[0]["home_win_p"], 0.331)
        self.assertEqual((g[0]["away_nickname"], g[0]["home_nickname"]), ("Trail Blazers", "Wizards"))


if __name__ == "__main__":
    unittest.main()
