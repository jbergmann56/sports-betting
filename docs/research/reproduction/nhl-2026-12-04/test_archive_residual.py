"""Checks for historical archive coverage, source identity and non-price evidence."""
import base64
from datetime import datetime
import gzip
from hashlib import sha1
import unittest

import archive_residual as ar


class ArchiveTests(unittest.TestCase):
    def test_compressed_and_archived_bytes(self):
        plain = b'{"data":[],"error":null}'
        raw = gzip.compress(plain)
        digest = lambda data:base64.b32encode(sha1(data).digest()).decode()
        hdr = {"content-encoding":"gzip","x-archive-orig-content-length":str(len(plain))}
        self.assertEqual(ar.decode(raw,digest(raw),{}),(plain,"wire"))
        self.assertEqual(ar.decode(raw,digest(plain),hdr),(plain,"decoded"))
        with self.assertRaises(AssertionError):
            ar.decode(raw,digest(b"wrong"),hdr)
        with self.assertRaises(AssertionError):
            ar.decode(raw,digest(plain),dict(hdr,**{"x-archive-orig-content-length":"5"}))

    def test_missing_window(self):
        a,b = datetime(2020,7,1),datetime(2025,6,30)
        ar.windows([(a,b)])
        for next_day in (datetime(2022,6,30),datetime(2022,7,2)):
            with self.assertRaises(AssertionError):
                ar.windows([(a,datetime(2022,6,30)),(next_day,b)])

    def test_encoded_selector_and_repetition(self):
        url = ar.ROOT+"coupon/events/A/description/specials?"
        self.assertEqual(ar.classify(url+"selectedPaths=1%2C2100",set()),"ORIGINAL")
        self.assertEqual(ar.classify(url+"selectedPaths=1&selectedPaths=23142",set()),"ORIGINAL")
        self.assertEqual(ar.classify(url+"liveOnly=true&liveOnly=false",set()),"AMBIGUOUS_LIVE")
        self.assertEqual(ar.classify(url+"liveOnly=true&selectedPaths=23142",set()),"LIVE_ONLY")

    def test_other_schedule(self):
        path = ar.ROOT+"player-props-gateway/api/schedule?sb=bovada&"
        self.assertEqual(ar.classify(path+"event=12",{"12"}),"KNOWN_EVENT_REFERENCE")
        self.assertEqual(ar.classify(path+"leagueId=141",set()),"LEAGUE_141")
        self.assertEqual(ar.classify(path+"event=122",{"12"}),"OTHER_EVENT_SCHEDULE")

    def test_redirected_edition(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as directory:
            f = Path(directory)/"one.json"
            f.with_suffix(".body").write_bytes(b"")
            f.with_suffix(".headers").write_text('{"Location":"another-edition"}')
            receipt = dict(original=ar.ROOT+"coupon/example",capture="20240302120000",
                           request="2026-12-29T00:00Z",received="2026-12-29T00:01Z",
                           http=302,exact=False,sha256=ar.sha(b""),size=0)
            self.assertEqual(ar.verify_receipt(receipt,f,[],{}),("302","another-edition"))
            receipt["http"] = 200
            with self.assertRaises(KeyError):
                ar.verify_receipt(receipt,f,[],{})

    def test_mixed_response(self):
        item = dict(event="255",leagueId=141,title="National Hockey League",status="OK")
        other = dict(event="156",leagueId=123,title="National Basketball Association",status="OK")
        self.assertEqual(list(ar.nhl_items(dict(error=None,data=[other,item]))),[item])
        with self.assertRaises(AssertionError):
            list(ar.nhl_items(dict(error=None,data=[dict(item,price="100")])))
        with self.assertRaises(AssertionError):
            list(ar.nhl_items(dict(error=None,data=[dict(item,leagueId=999)])))

    def test_clock_is_not_linkage(self):
        boards = [dict(event_id=str(i),game_id=str(i+10),capture_utc="20240302120000",scheduled_utc="2024-03-02T14:00:00Z") for i in range(222)]
        rows = [dict(capture="20240302120000",cdx="x",event="999"),
                dict(capture="20240302115959",cdx="z",event="8")]
        events,ids = ar.reconcile(rows,boards)
        self.assertEqual(events[0]["relative_to_schedule"],"EARLIER")
        self.assertEqual(events[1]["reference"],"UNLINKED")
        self.assertEqual(events[1]["coupon_game_reference"],"")
        self.assertEqual(ids[0]["schedule_precedes_coupon"],1)
        self.assertTrue(all(r["replay"]=="BLOCKED" and r["additional_quotes"]==0 for r in ids))

    def test_conflicting_game_id(self):
        boards = [dict(event_id=str(i),game_id=str(i+10),capture_utc="20240302120000",scheduled_utc="2024-03-02T14:00:00Z") for i in range(222)]
        boards.append(dict(boards[0],game_id="1010"))
        with self.assertRaises(AssertionError):
            ar.reconcile([dict(capture="20240302120000",cdx="x",event="0")],boards)
