"""Guard the boundary between a native score and a complete research pair."""
from datetime import date
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from gambling.pipeline import nba_certification as cert
from gambling.pipeline.nba_partial import paired


class MarketPairs(unittest.TestCase):
    def setUp(self):
        self.day = "2026-12-18"
        base = dict(sport="NBA", description="Orlando Magic @ Washington Wizards", event_id="1",
                    start_utc="2026-12-19T00:00:00Z", snapshot_as_of_utc="2026-12-18T19:00:00Z",
                    market="Spread", quote_status="OFFERED_PREGAME", odds_american="-110")
        self.a = dict(base, side="Away", line="-3")
        self.b = dict(base, side="Home", line="3")

    def test_independent_pairs(self):
        g, cap = next(paired([self.a, self.b], self.day))
        self.assertEqual(g[4:], [-3, -110, -110, None, None, None, None, None])
        self.assertEqual(len(cap), 2)
        money = [dict(q, market="Moneyline", line="") for q in (self.a, self.b)]
        self.assertEqual(next(paired(money, self.day))[0][7:9], [-110, -110])
        self.assertFalse(list(paired(money, self.day, {self.a["description"]})))

    def test_no_guessing_or_mixing(self):
        for change in (dict(line="4"), dict(quote_status="SUSPENDED"), dict(live="1"), dict(event_id="2"),
                       dict(snapshot_as_of_utc="2026-12-18T19:01:00Z"), dict(odds_american=""),
                       dict(start_utc=""), dict(physical_game="0")):
            with self.subTest(change=change):
                self.assertFalse(list(paired([self.a, dict(self.b, **change)], self.day)))
        self.assertFalse(list(paired([self.a], self.day)))
        self.assertFalse(list(paired([dict(q, snapshot_as_of_utc=q["start_utc"]) for q in (self.a, self.b)], self.day)))


class MorningChecks(unittest.TestCase):
    def test_failed_or_missing_days_break_streak(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            (data / "logs").mkdir()
            log = data / "logs" / "morning.log"
            block = ('==== Fri 12/{}/2026 7:00 ====\n  "run_id": "20261218T130305Z_4c3c45",\n'
                     'NBA run 20261218T130307Z: dates\nexit {}\n')
            log.write_text(block.format(18, 0) + block.format(17, 1) + block.format(17, 0))
            self.assertEqual(list(cert.attempts(log.read_text()))[0][2:], ("20261218T130307Z", "20261218T130305Z_4c3c45"))
            self.assertEqual(cert.dashboard(data, date(2026, 12, 18))[1], 0)
            def check(data, day, code, *args, **kwargs):
                return {"Result": "CLEAN" if code == "0" else "BLOCKED"}
            with patch.object(cert, "inspect", check):
                self.assertEqual(cert.dashboard(data, date(2026, 12, 18))[1], 1)
                log.write_text("".join(block.format(i, 0) for i in range(12, 19)))
                self.assertEqual(cert.dashboard(data, date(2026, 12, 18))[1], 7)

    def test_audit_attempts_and_late_daily_run(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            (data / "logs").mkdir()
            log = data / "logs" / "morning.log"
            def block(time, kind, code):
                return (f"==== Fri 12/18/2026 {time} ==== \n[nba-origin] {kind}\n"
                        f'  "run_id": "20261218T130305Z_4c3c45",\nexit {code}\n')

            def check(data, day, code, *args, **kwargs):
                return {"Result": "CLEAN" if code == "0" else "BLOCKED"}

            with patch.object(cert, "inspect", check):
                def verify(content, expected):
                    log.write_text(content)
                    rows, streak = cert.dashboard(data, date(2026, 12, 18))
                    self.assertEqual(streak, expected)
                    return rows

                late = block("12:17:18.15", "daily", 0)
                manual = block("20:32:54.50", "manual", 1)
                rows = verify(late + manual + block("21:00:00", "daily", 1), 1)
                self.assertEqual([r["Attempt"] for r in rows[:3]], ["Daily", "Manual", "Extra"])
                self.assertEqual(rows[1]["Result"], "BLOCKED")
                verify(block("12:17:18", "daily", 1) + block("20:00:00", "manual", 0), 0)
                verify(block("11:00:00", "manual", 0), 0)
                verify(block("06:00:00", "daily", 0), 0)
                verify(block("06:00:00", "daily", 1) + late, 1)
                legacy = manual.replace("[nba-origin] manual\n", "")
                verify(late + legacy, 0)
                (data / "logs" / "nba-manual-attempts.jsonl").write_text(
                    '{"start":"Fri 12/18/2026 20:32:54.50","capture":"20261218T130305Z_4c3c45","reason":"test"}\n')
                verify(late + legacy, 1)
                verify(late + legacy.replace("4c3c45", "444444"), 0)
