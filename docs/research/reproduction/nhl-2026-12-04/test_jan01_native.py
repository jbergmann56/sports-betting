"""Guard chronology and identities in the January 1 freeze."""
import unittest
import jan01_native as n


class NativeFreeze(unittest.TestCase):
    def setUp(self):
        self.prior = dict(id="1", state="FUT", status="NO_EARLY_PAIR_FOUND",
                          last_check="2027-01-01T12:45:00Z", start_utc="2027-01-01T19:00:00Z")
        self.row = dict(id="1", start_utc=self.prior["start_utc"], day0_release=n.D0,
                        v15_release=n.V15, day0_sha256="a", v15_sha256="b",
                        away_through="2026-12-31", home_through="2026-12-29",
                        received="2027-01-01T13:09:28Z", registered="2027-01-01T13:09:45Z",
                        delivery_received="2027-01-01T13:18:03Z")
        for key in ("day0", "v15", "week8"):
            self.row[key+"_registered"] = self.row["registered"]
            self.row[key+"_received"] = "2027-01-01T13:17:12Z"

        self.row["v15_received"] = "2027-01-01T13:17:13Z"

    def test_shared_read(self):
        with self.assertRaises(AssertionError):
            self.verify(v15_received=self.row["day0_received"])

    def verify(self, **changes):
        n.check_pair(dict(self.row, **changes), self.prior, "2027-01-01T13:17:29Z")

    def test_valid(self):
        self.verify()

    def test_earlier_freeze(self):
        self.prior["status"] = "FROZEN_PAIR_PENDING_ACTUAL_START"
        with self.assertRaises(AssertionError):
            self.verify()

    def test_deadline(self):
        with self.assertRaises(AssertionError):
            self.verify(delivery_received=self.prior["start_utc"])

    def test_inconsistent_sources(self):
        for change in (dict(v15_release=n.D0), dict(home_through=n.DAY), dict(id="2"),
                       dict(day0_sha256="b"), dict(day0_received=self.row["received"]),
                       dict(v15_registered=self.row["delivery_received"])):
            with self.subTest(change=change), self.assertRaises(AssertionError):
                self.verify(**change)
