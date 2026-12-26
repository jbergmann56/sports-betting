"""Offline contract tests for official NHL schedule normalization."""
import hashlib
import json
import unittest
from gambling.betsheets.nhl.official_schedule import normalize, verify_saved
from gambling.betsheets.nhl import run_paste
from pathlib import Path
from tempfile import TemporaryDirectory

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

    def test_saved_evidence_and_runner_reject_tampering(self):
        body=raw(game())
        schedule=normalize(body,DATE,CAPTURE)
        self.assertEqual(verify_saved(body,schedule),schedule)
        schedule["games"][0]["official_game_id"]=123
        with self.assertRaisesRegex(ValueError,"evidence mismatch"):
            verify_saved(body,schedule)
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ("archive.zip","paste.txt","nhl.sqlite","accounts.sqlite"):
                (root/name).touch()
            (root/"schedule.json").write_text(json.dumps(schedule))
            (root/"official_raw.json").write_bytes(body)
            out=root/"run"
            with self.assertRaisesRegex(ValueError,"evidence mismatch"):
                run_paste.main(["--date",DATE,"--archive",str(root/"archive.zip"),
                    "--paste",str(root/"paste.txt"),"--schedule",str(root/"schedule.json"),
                    "--nhl-db",str(root/"nhl.sqlite"),"--accounts-db",str(root/"accounts.sqlite"),
                    "--output",str(out),"--csv-only"])
            self.assertFalse(out.exists())

    def test_schedule_endpoint_gameweek_schema(self):
        body=json.dumps({"gameWeek":[{"date":DATE,"games":[game()]},
                                     {"date":"2026-12-01","games":[game(2026020099,"OTT","NSH","2026-12-02T00:00:00Z")]}]}).encode()
        url=f"https://api-web.nhle.com/v1/schedule/{DATE}"
        result=normalize(body,DATE,CAPTURE,source_url=url)
        self.assertEqual([g["official_game_id"] for g in result["games"]],[2026020001])
        self.assertEqual(result["source"],"NHL official schedule API")
        self.assertEqual(verify_saved(body,result),result)
        with self.assertRaises(ValueError):
            normalize(json.dumps({"gameWeek":[{"date":"2026-12-01","games":[game()]}]}).encode(),DATE,CAPTURE,source_url=url)
        with self.assertRaises(ValueError):
            normalize(json.dumps({"games":[game()]}).encode(),DATE,CAPTURE)

    def test_capture_sends_browser_headers(self):
        from unittest import mock
        from gambling.betsheets.nhl import official_schedule as mod
        seen={}
        class Resp:
            def __enter__(self): return self
            def __exit__(self,*a): return False
            def read(self,n): return raw(game())
        def fake_urlopen(req,timeout):
            seen["ua"]=req.get_header("User-agent"); seen["accept"]=req.get_header("Accept"); seen["url"]=req.full_url
            return Resp()
        with TemporaryDirectory() as d, mock.patch.object(mod,"urlopen",fake_urlopen), \
             mock.patch.object(mod.dt,"datetime",wraps=mod.dt.datetime) as dtm:
            dtm.now.return_value=mod.dt.datetime(2026,11,30,8,0,tzinfo=mod.dt.timezone.utc)
            self.assertEqual(mod.main(["--date",DATE,"--output",str(Path(d)/"out")]),0)
            saved=json.loads((Path(d)/"out"/"schedule.json").read_text())
        self.assertTrue(seen["ua"] and "urllib" not in seen["ua"].lower())
        self.assertEqual(seen["accept"],"application/json")
        self.assertEqual(seen["url"],f"https://api-web.nhle.com/v1/score/{DATE}")
        self.assertEqual(saved["source"],"NHL official score API")
