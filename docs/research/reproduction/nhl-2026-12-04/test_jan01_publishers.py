import unittest
from datetime import datetime as dt

from jan01_publishers import receipt_times


class TestPublisherReceipt(unittest.TestCase):
    cutoff = dt.fromisoformat("2027-01-01T19:00:00Z")

    def record(self, minute, status=200):
        return dict(status=status, requested="2027-01-01T18:57:00Z",
                    received="2027-01-01T"+minute+":00Z")

    def test_separate_times(self):
        times = receipt_times({"a": self.record("18:58"), "b": self.record("18:59")}, self.cutoff)
        self.assertLess(times["a"], times["b"])

    def test_cutoff_and_errors(self):
        for bad in [self.record("19:00"), self.record("18:56"), self.record("18:59", 404)]:
            with self.assertRaises(ValueError):
                receipt_times({"a": bad}, self.cutoff)
