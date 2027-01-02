import gzip
from io import BytesIO
import unittest
from zipfile import ZipFile

import schedule_identity as si


class ScheduleIdentityTests(unittest.TestCase):
    def setUp(self):
        self.ids={b"12960112"}
        self.event=dict(type="GAMEEVENT",sport="HCKY",competitionId="23142",
            competitors=[dict(home=True,name="Carolina Hurricanes"),
                         dict(home=False,name="New Jersey Devils")],
            description="New Jersey Devils @ Carolina Hurricanes",startTime=720000)
        self.game=dict(away_abbr="NJD",home_abbr="CAR",start_time_utc="1970-01-01T00:00:00Z")

    def test_exact_numeric_boundaries(self):
        for d in (b"912960112",b"129601120",b"1296011",b"0129601122"):
            self.assertFalse(si.candidates(d,self.ids))
        for d in (b"12960112",b"id=12960112&",b'"12960112"',b"12960112,12960112"):
            self.assertEqual(si.candidates(d,self.ids),{"12960112"})

    def test_nested_scope(self):
        stream=BytesIO()
        with ZipFile(stream,"w") as z:
            z.writestr("board.gz",gzip.compress(b"id=12960112"))
            z.writestr("accounts/info.csv",b"12960112")
        _,counts,hits=si.inspect(stream.getvalue(),self.ids)
        self.assertEqual(counts,dict(checked=1,excluded=1))
        self.assertEqual(hits,[(si.sha(b"id=12960112"),"12960112")])

    def test_corrupt(self):
        self.assertEqual(si.inspect(b"PK\x03\x04bad",self.ids)[1],dict(failed=1))

    def test_identify(self):
        self.assertEqual(si.identify(self.event,[self.game]),self.game)

    def test_league_type(self):
        for key in ("competitionId","type","sport"):
            with self.assertRaises(AssertionError):
                si.identify({**self.event,key:"other"},[self.game])

    def test_unique_order(self):
        for games in ([],[self.game,self.game],[dict(self.game,home_abbr="NJD",away_abbr="CAR")]):
            with self.assertRaises(ValueError):
                si.identify(self.event,games)

    def test_max_delay(self):
        self.assertEqual(si.identify(dict(self.event,startTime=3600000),[self.game]),self.game)
        with self.assertRaises(ValueError):
            si.identify(dict(self.event,startTime=3600001),[self.game])

    def test_ambiguous_numeric_match_fails_closed(self):
        row=["outputs","file",8,"unrelated",{"checked":1},[["payload","12960112"]]]
        with self.assertRaises(AssertionError):
            si.report([row],[])

    def test_copies_do_not_multiply_evidence(self):
        row=["outputs","file",8,"board",{"checked":1},[["payload","12960112"]]]
        [s]=si.report([row,row],[dict(event="12960112",response_sha256="board")])
        self.assertEqual((s["hits"],s["unique_body_ids"]),(2,1))

    def test_missing_control(self):
        with self.assertRaises(AssertionError):
            si.report([],[dict(event="12960112",response_sha256="board")])
