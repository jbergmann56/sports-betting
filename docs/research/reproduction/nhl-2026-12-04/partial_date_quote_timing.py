"""Classify recovered three-market editions against both scheduled-start cutoffs."""
import csv
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def audit():
    schedule = read("historical_market_recovery_index.csv")
    starts = {}
    games = {}
    for game in schedule:
        day = game["date"]
        start = datetime.fromisoformat(game["start_time_utc"])
        starts[day] = min(starts.get(day, start), start)
        if game["game_id"] in games:
            raise ValueError("Duplicate schedule ID")
        games[game["game_id"]] = game

    complete = {r["game_id"] for r in read("historical_complete_slate_market_pairs_v2.csv")}
    editions = defaultdict(list)
    for row in read("historical_market_reference_all_editions.csv"):
        key = tuple(row[k] for k in ("game_id", "capture_utc", "original_url",
                                     "response_sha256", "book_event_id"))
        editions[key].append(row["market"])
    candidates = defaultdict(list)
    for (game_id, capture, url, digest, event), markets in editions.items():
        if sorted(markets) != ["Moneyline", "Puck Line", "Total"]:
            raise ValueError("Incomplete or ambiguous quote edition")
        time = datetime.strptime(capture, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        candidates[game_id].append((time, url, digest, event))

    if not complete <= candidates.keys():
        raise ValueError("Complete-date game missing from archived editions")
    result = []
    for game_id in sorted(candidates.keys() - complete):
        game = games[game_id]
        start = datetime.fromisoformat(game["start_time_utc"])
        first_start = starts[game["date"]]
        editions_for_game = candidates[game_id]
        before_game = [e for e in editions_for_game if e[0] < start]
        before_slate = [e for e in before_game if e[0] < first_start]
        status = ("BEFORE_SLATE" if before_slate else
                  "BEFORE_GAME_ONLY" if before_game else "NO_PREGAME_EDITION")
        result.append(dict(game_id=game_id, season=game["season_label"], date=game["date"],
                           first_start_utc=first_start.isoformat(), game_start_utc=start.isoformat(),
                           earliest_capture_utc=min(e[0] for e in editions_for_game).isoformat(),
                           editions=len(editions_for_game), before_slate=len(before_slate),
                           before_game=len(before_game), status=status))
    return result


if __name__ == "__main__":
    rows = audit()
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
