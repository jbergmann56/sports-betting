import json
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts.research.nba import lac_shadow as s


class Shadow(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.clock = datetime(2026, 12, 19, 14, 10, tzinfo=timezone.utc)
        self.log = ("==== Sat 12/19/2026  7:00:01.00 ====\n[nba-origin] daily\n"
                    '{"run_id": "20261219T130110Z_ab"}\nNBA run 20261219T130112Z:\nexit 0\n')
        (self.folder/"logs").mkdir()
        (self.folder/"logs/morning.log").write_text(self.log)
        self.pair = dict(day=str(s.FIRST), event="evt", tip="2026-12-19T23:00:00+00:00",
                         pair={"split": {}, "unified": {}})

    def attempt(self):
        with patch.multiple(s, OUT=self.folder, DATA=self.folder), patch.object(
                s, "coverage", return_value=dict(missed=[], matched=[])), patch.object(
                s, "snapshot", return_value=self.pair.copy()), patch.object(s, "datetime", wraps=datetime) as dt:
            dt.now.return_value = self.clock + timedelta(microseconds=len(list((self.folder/"audit").glob("*"))))
            return s.analyze()["status"]

    def test_pins(self):
        s.pins()

    def test_daily(self):
        self.assertEqual(s.daily(self.log, s.FIRST)[0], "20261219T130112Z")
        for log in (self.log.replace("daily", "manual"), self.log.replace("exit 0", "exit 1"),
                    self.log.replace("exit 0", ""), self.log.replace("daily", "other")):
            with self.assertRaises(ValueError):
                s.daily(log, s.FIRST)

    def test_retry(self):
        self.assertEqual(self.attempt(), "FROZEN")
        self.assertEqual(self.attempt(), "ALREADY_FROZEN")
        self.assertEqual(len(s.ledger(self.folder)), 1)
        self.assertEqual(len(list((self.folder/"audit").glob("*"))), 2)

    def test_late(self):
        self.pair["tip"] = self.clock.isoformat()
        self.assertEqual(self.attempt(), "BLOCKED")
        self.assertFalse(s.ledger(self.folder))

    def test_cap(self):
        for i in range(30):
            day = str(s.FIRST + timedelta(days=i))
            row = dict(self.pair, day=day, event=str(i), candidate=s.RC, pin=s.PIN,
                       frozen=day+"T14:01:00+00:00", tip=day+"T19:00:00+00:00")
            s.save(self.folder/"pairs", day, row)
        self.assertEqual(self.attempt(), "WAIT_FINALS")
        self.assertEqual(len(s.ledger(self.folder)), 30)

    def test_tamper(self):
        self.assertEqual(self.attempt(), "FROZEN")
        path = next((self.folder/"pairs").glob("*.json"))
        path.write_text(path.read_text().replace("evt", "edited"))
        self.assertEqual(self.attempt(), "BLOCKED")

    def test_dst(self):
        summer = datetime(2027, 4, 4, 12, tzinfo=timezone.utc)
        self.assertTrue(s.morning_time(summer, summer.date()))
        self.assertFalse(s.morning_time(summer-timedelta(hours=1), summer.date()))
