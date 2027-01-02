"""List alternate complete boards that improve first-start coverage over v4."""
from collections import defaultdict
import csv
import sys
from datetime import datetime, timezone
from wayback_v4_slate_coverage import read

FILES = ("wayback_pregame_boards_v1.csv", "wayback_jan16_verified_sides.csv",
         "wayback_multisport_2022_23_sides.csv", "wayback_2023_25_multisport_sides.csv")


def alternatives():
    schedule = read("historical_market_recovery_index.csv")
    first = {}
    for game in schedule:
        date = game["date"]
        utc = datetime.fromisoformat(game["start_time_utc"]).astimezone(timezone.utc).strftime("%Y%m%d%H%M%S")
        first[date] = min(first.get(date, utc), utc)
    dates = {g["game_id"]: g["date"] for g in schedule}
    selected = {r["game_id"]: r for r in read("wayback_pregame_boards_v4_selection.csv")}
    candidates = defaultdict(list)
    for filename in FILES:
        for row in read(filename):
            key = (row["game_id"], row["capture_utc"], row["original_url"],
                   row["book_event_id"], row["response_sha256"], filename)
            candidates[key].append(row)
    eligible = defaultdict(list)
    sides = {(m, s) for m in ("Moneyline", "Puck Line", "Total") for s in ("OU" if m == "Total" else "AH")}
    for key, rows in candidates.items():
        game, capture, *_ = key
        if capture >= first[dates[game]]:
            continue
        if len(rows) != 6 or {(r["market"], r["side"]) for r in rows} != sides:
            continue
        if any(not r[k] for r in rows for k in ("market_id","outcome_id","price_id","american")):
            continue
        eligible[game].append(key)
    for game, board in sorted(selected.items()):
        if board["capture_utc"] < first[dates[game]] or game not in eligible:
            continue
        best = min(eligible[game], key=lambda k: (-int(k[1]), *k[2:]))
        yield (board["season"], dates[game], game, first[dates[game]], board["capture_utc"], *best[1:])


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("season","league_date","game_id","first_start_utc","v4_capture_utc",
                     "alternate_capture_utc","original_url","book_event_id","response_sha256","source_file"))
    writer.writerows(alternatives())
