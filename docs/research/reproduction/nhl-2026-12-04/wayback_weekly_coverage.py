"""Count physical games by season phase and ISO week of the league slate date."""
from collections import Counter
from datetime import date
import csv
import sys

from wayback_v4_slate_coverage import read


def coverage(schedule, selected):
    seen = set()
    scheduled = Counter()
    observed = Counter()
    for row in schedule:
        game = row["game_id"]
        if game in seen:
            raise ValueError("Duplicate scheduled game")
        seen.add(game)
        phase = {"02": "regular", "03": "playoffs"}[game[4:6]]
        year, week, _ = date.fromisoformat(row["date"]).isocalendar()
        key = (row["season_label"], phase, f"{year}-W{week:02}")
        scheduled[key] += 1
        observed[key] += int(game in selected)
    if selected - seen:
        raise ValueError("Selected game outside schedule")
    for key in sorted(scheduled):
        yield (*key, scheduled[key], observed[key])


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("season","phase","iso_week","scheduled_games","selected_games"))
    writer.writerows(coverage(read("historical_market_recovery_index.csv"),
                              {r["game_id"] for r in read("wayback_pregame_boards_v4_selection.csv")}))
