"""Rebuild date clocks without private files and reject overlaps and wrong body hashes."""
import unittest

import gs_count_clock as clock


class ScheduleTiming(unittest.TestCase):
    def test_previous_league_dates(self):
        reports = clock.records(clock.local(clock.HERE/"gs_count_reports.csv",
            "54910d017c34b3b0835cd3f8e9cc1600105dd75f388646d8b7a8232bba6f5f6a"))
        keys = ("full_minutes_clear","first_utc","target_date")
        by_id = {r["game_id"]:{k:v for k,v in r.items() if k not in keys} for r in reports}
        def source(r):
            return by_id[r["game_id"]]
        checks,replay = clock.audit(source)
        self.assertEqual(clock.table(replay),clock.table(reports))
        self.assertEqual(clock.table(checks).encode(),clock.local(clock.HERE/"gs_count_clock.csv",
            "71c6e05af3053ee550d9319ef1a4d2cf3935551dcfb6871d52c49f9189a788f1"))
        self.assertEqual([(r["date"],r["reports"]) for r in checks if r["reports"]],[("2023-11-19",3)])
        self.assertEqual(min(r["full_minutes_clear"] for r in replay),420)
        with self.assertRaises(AssertionError):
            clock.audit(lambda r:dict(source(r),end_minute_utc="2023-11-19T13:00:00+00:00"))
        with self.assertRaises(AssertionError):
            clock.audit(lambda r:dict(source(r),sha256="0"*64))
