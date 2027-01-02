"""Measure selected v4 Bovada quote coverage by NHL schedule date."""
import csv
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def summarize(schedule, selected):
    games = {row["game_id"]: row for row in schedule}
    if len(games) != len(schedule):
        raise ValueError("Duplicate scheduled game")
    dates = defaultdict(list)
    for game in schedule:
        dates[(game["season_label"], game["date"])].append(game)
    quotes = {}
    for row in selected:
        game = games[row["game_id"]]
        captured = datetime.strptime(row["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        if (row["game_id"] in quotes or game["season_label"] != row["season"]
                or captured >= datetime.fromisoformat(game["start_time_utc"])):
            raise ValueError("Invalid selected game or capture time")
        quotes[row["game_id"]] = (captured, row["original_url"], row["response_sha256"])
    for (season, date), members in sorted(dates.items()):
        first = min(datetime.fromisoformat(g["start_time_utc"]) for g in members)
        captured = [quotes[g["game_id"]] for g in members if g["game_id"] in quotes]
        before = sum(q[0] < first for q in captured)
        yield (season, date, len(members), len(captured), before, len(set(captured)),
               int(len(captured) == len(members)), int(before == len(members)))


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("season","league_date","scheduled_games","selected_games",
                     "selected_before_first_start","distinct_selected_responses",
                     "full_date","full_before_first_start"))
    writer.writerows(summarize(read("historical_market_recovery_index.csv"),
                               read("wayback_pregame_boards_v4_selection.csv")))
