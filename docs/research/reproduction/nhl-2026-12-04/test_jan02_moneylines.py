"""Pregame receipt order and publisher boundary tests."""
from datetime import datetime as dt
import unittest

from jan02_moneylines import lead_seconds
from jan02_publishers import receipt_times


class JanuaryTwo(unittest.TestCase):
    def lead(self, **overrides):
        params = dict(start="18:00", registration="15:45", day0="15:56", week8="15:57",
                      combined="15:55", delivery="15:59", puck="16:29", momentum="16:30")
        params.update(overrides)
        return lead_seconds(**{k: "2027-01-02T"+v+":00Z" for k, v in params.items()})

    def test_read_order(self):
        self.assertEqual(self.lead(), 5400)
        self.assertEqual(self.lead(combined="15:58"), 5400)
        self.assertEqual(self.lead(puck="15:00", momentum="15:40"), 7260)

    def test_no_shared_model_read(self):
        with self.assertRaises(ValueError):
            self.lead(day0="15:57")

    def test_late_source(self):
        for key in ("puck", "momentum", "delivery", "day0", "combined", "week8"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.lead(**{key: "18:00"})

    def test_registration_bounds(self):
        for key in ("day0", "week8", "combined"):
            for bad in ("15:45", "16:00"):
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    self.lead(**{key: bad})

    def test_publisher_receipt(self):
        deadline = dt.fromisoformat("2027-01-02T18:00:00Z")
        good = dict(requested="2027-01-02T16:29:10Z", received="2027-01-02T16:29:11Z", status=200)
        for bad in (dict(status=403), dict(received=deadline.isoformat()), dict(requested=deadline.isoformat())):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                receipt_times({"publisher": dict(good, **bad)}, deadline)
