"""Offline contract tests for official NHL schedule normalization."""
import hashlib
import json
import unittest
from gambling.betsheets.nhl.official_schedule import normalize

DATE = "2026-11-30"
CAPTURE = "2026-11-30T08:00:00Z"

def game(gid=2026020001, away="MTL", home="UTA",
         start="2026-12-01T02:30:00Z"):
    return dict(id=gid, gameDate=DATE, startTimeUTC=start,
                gameState="FUT", gameScheduleState="OK",
                awayTeam={"abbrev":away}, homeTeam={"abbrev":home})

def raw(*games, date=DATE):
    return json.dumps(dict(currentDate=date, games=list(games))).encode()

class OfficialScheduleTests(unittest.TestCase):
    def test_midnight_utc_and_provenance(self):
        body=raw(game(),game(2026020002,"OTT","NSH","2026-11-30T18:00:00Z"))
        result=normalize(body,DATE,CAPTURE)
        self.assertTrue(result["full_slate_attested"])
        self.assertEqual(result["raw_sha256"],hashlib.sha256(body).hexdigest())
        self.assertEqual(result["captured_utc"],CAPTURE)
        self.assertEqual([g["official_game_id"] for g in result["games"]],
                         [2026020002,2026020001])
        self.assertEqual(result["games"][1]["start_utc"],"2026-12-01T02:30:00Z")
        self.assertEqual(result["games"][1]["state"],"PRE")
        self.assertEqual(result["games"][1]["source_game_state"],"FUT")

    def test_duplicate_id_or_matchup(self):
        for games in [(game(),game(2026020001,"OTT","NSH")),
                      (game(),game(2026020002))]:
            with self.subTest(games=games), self.assertRaises(ValueError):
                normalize(raw(*games),DATE,CAPTURE)

    def test_nonpregame_and_postponed_rejected(self):
        for changes in ({"gameState":"LIVE"},{"gameState":"FINAL"},
                        {"gameScheduleState":"PPD"}):
            g=game();g.update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                normalize(raw(g),DATE,CAPTURE)
        with self.assertRaises(ValueError):
            normalize(raw(game()),DATE,"2026-12-01T02:30:00Z")

    def test_wrong_date_timezone_or_identity(self):
        for changes in ({"gameDate":"2026-11-29"},
                        {"startTimeUTC":"2026-12-01T07:00:00Z"},
                        {"startTimeUTC":"2026-11-30T18:00:00"},
                        {"awayTeam":{"abbrev":"XXX"}},
                        {"id":True}):
            g=game();g.update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                normalize(raw(g),DATE,CAPTURE)
        with self.assertRaises(ValueError):
            normalize(raw(game(),date="2026-11-29"),DATE,CAPTURE)
        with self.assertRaises(ValueError):
            normalize(raw(game()),DATE,"2026-11-30T08:00:00")
        with self.assertRaises(ValueError):
            normalize(raw(),DATE,CAPTURE)
