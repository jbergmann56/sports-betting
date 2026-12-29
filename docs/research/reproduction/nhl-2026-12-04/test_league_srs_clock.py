"""Check the published SRS timing screen without private input archives."""
import csv
import unittest
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def read(name):
    with Path(__file__).with_name(name + ".csv").open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


class LeagueClockTest(unittest.TestCase):
    def test_end_times_and_coverage(self):
        reports = {r["game_id"]: r for r in read("league_srs_end_reports")}
        self.assertEqual(len(reports), 105)
        overlaps = 0
        for row in read("all_editions_previous_game_clock"):
            source = reports.get(row["previous_game_id"])
            if source and row["end_minute_utc"]:
                self.assertEqual(row["end_minute_utc"], source["end_minute_utc"])
                overlaps += 1
        self.assertEqual(overlaps, 31)
        rows = read("league_srs_clock")
        self.assertEqual(len(rows), 218)
        self.assertEqual({r["game_id"] for r in rows}, {r["game_id"] for r in read("selected_game_boards")})
        for row in rows:
            capture = datetime.strptime(row["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertEqual(bool(row["late_games"]), float(row["gap_delta"]) != 0)
            for gid in row["late_games"].split():
                self.assertEqual(row["regime"], "current_season_pregame")
                self.assertGreater(datetime.fromisoformat(reports[gid]["end_minute_utc"]), capture)
        first = [r for r in rows if r["team_clock_pass"] == "1"]
        kept = [r for r in first if not r["late_games"]]
        flagged = {r["game_id"]: r["capture_utc"] for r in first if r["late_games"]}
        for quote in read("historical_market_reference_all_editions"):
            if quote["game_id"] in flagged:
                self.assertLessEqual(quote["capture_utc"], flagged[quote["game_id"]])
        self.assertEqual((len(first), len(kept)), (206, 175))
        self.assertEqual(sum(len(r["matches"].split()) for r in first), 409)
        self.assertEqual(Counter(m for r in kept for m in r["matches"].split()),
                         {"ML": 175, "PL": 104, "OU": 64})
        complete = {r["date"] for r in rows if r["population"] == "complete_date"}
        complete -= {r["date"] for r in rows if r not in kept}
        self.assertEqual(len(complete), 23)
        self.assertEqual(sum(len(r["matches"].split()) for r in kept if r["date"] in complete), 256)


if __name__ == "__main__":
    unittest.main()
