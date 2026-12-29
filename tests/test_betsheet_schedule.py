import json
import re
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "scripts" / "betsheet_schedule.json").read_text(encoding="utf-8"))
TIME = re.compile(r"^(1[0-2]|[1-9]):[0-5][0-9] (AM|PM)$")


class BetsheetSchedule(unittest.TestCase):
    """The schedule setting (owner 2026-12-22) and the installers that must agree with it."""

    def test_every_sport_has_a_regular_season_window_and_times(self):
        self.assertEqual(CFG["format"], "betsheet-schedule/1")
        self.assertEqual(set(CFG["sports"]), {"NBA", "NHL", "NCAABB", "NFL", "NCAAFB"})
        for sport, s in CFG["sports"].items():
            start, end = date.fromisoformat(s["season"]["start"]), date.fromisoformat(s["season"]["end"])
            self.assertLess(start, end, sport)
            self.assertTrue(s["season"]["source"], sport)
            self.assertTrue(s["times"] and all(TIME.match(t) for t in s["times"]), sport)
            for task, times in s["tasks"].items():
                self.assertTrue(task.startswith("Gambling "), task)
                self.assertTrue(set(times) <= set(s["times"]), task)

    def test_owner_times(self):
        sp = CFG["sports"]
        self.assertEqual(sp["NFL"]["times"], ["7:30 AM"])
        self.assertEqual(sp["NCAAFB"]["times"], ["7:30 AM"])
        for sport in ("NBA", "NHL", "NCAABB"):
            self.assertEqual(sp[sport]["times"], ["7:00 AM", "4:30 PM"], sport)
        self.assertEqual(sp["NBA"]["tasks"], {"Gambling NBA morning": ["7:00 AM"], "Gambling NBA intraday": ["4:30 PM"]})

    def test_installers_match_the_setting(self):
        nfl = (ROOT / "scripts/register_nfl_task.ps1").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"-Daily -At '([^']+)'", nfl), ["7:30 AM"])
        self.assertIn(f"$end = '{CFG['sports']['NFL']['season']['end']}T23:59:59'", nfl)
        ncaafb = (ROOT / "scripts/install_ncaafb_refresh.ps1").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"-Daily -At '([^']+)'", ncaafb), ["07:30"])
        self.assertIn(f"'{CFG['sports']['NCAAFB']['season']['end']}T23:59:59'", ncaafb)
        nba = (ROOT / "scripts/install_nba_intraday.ps1").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"-Daily -At '([^']+)'", nba), ["4:30 PM"])
        self.assertIn(f"'{CFG['sports']['NBA']['season']['end']}T23:59:59'", nba)
        self.assertEqual(CFG["sports"]["NHL"]["tasks"], {"Gambling NHL morning": ["7:00 AM", "4:30 PM"]})
        nhl = (ROOT / "scripts/register_nhl_task.ps1").read_text(encoding="utf-8")
        self.assertIn("betsheet_schedule.json", nhl)
        self.assertIn("gambling nhl morning", (ROOT / "scripts/morning_nhl.bat").read_text(encoding="utf-8"))
        self.assertEqual(CFG["sports"]["NCAABB"]["tasks"], {"Gambling NCAABB": ["7:00 AM", "4:30 PM"]})
        self.assertEqual(CFG["sports"]["NCAABB"]["season"]["end"], "2027-03-14")
        ncaabb = (ROOT / "scripts/register_ncaabb_task.ps1").read_text(encoding="utf-8")
        self.assertIn("betsheet_schedule.json", ncaabb)
        bat = (ROOT / "scripts/morning_ncaabb.bat").read_text(encoding="utf-8")
        self.assertIn("gambling fetch --sports NCAABB", bat)
        self.assertIn("gambling daily NCAABB --date %SLATE%", bat)
        self.assertIn("'Gambling NHL morning'", bat)       # waits for the other database writers
        deploy = (ROOT / "scripts/deploy_runtime_main.ps1").read_text(encoding="utf-8")
        self.assertIn("'Gambling NCAABB'", deploy)        # the deploy moves it onto the shared runtime
        sched = (ROOT / "scripts/set_betsheet_schedule.ps1").read_text(encoding="utf-8")
        self.assertIn("betsheet_schedule.json", sched)
        self.assertIn("Disable-ScheduledTask", sched)


if __name__ == "__main__":
    unittest.main()
