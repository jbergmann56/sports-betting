"""Build one verified six-side historical board per recovered game."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from partial_date_forecast_contracts import read
from wayback_v4_verify_raw import verify

FIELDS = ("game_id", "capture_utc", "response_sha256", "market_id")
RAW_FIELDS = ("original_url", "book_event_id", "book_start_ms", "market", "market_id",
              "outcome_id", "price_id", "side", "handicap", "american")


def sources():
    primary = read("wayback_v4_selected_sides.csv")
    for alt in read("wayback_first_start_alternates.csv"):
        matches = [r for r in read(alt["source_file"])
                   if r["capture_utc"] == alt["alternate_capture_utc"]
                   and all(r[k] == alt[k] for k in ("game_id", "book_event_id", "original_url", "response_sha256"))]
        assert len(matches) == 6
        primary.extend(matches)
    yield "NHL_WAYBACK_COUPON_RECOVERY", primary
    for folder, file in (
        ("NHL_FOUR_TARGET_CDX_20261222T051104Z", "april14_2025_complete_bovada_sides.csv"),
        ("NHL_HOCKEY_EXACT_20261222T051321Z", "jan10_nov14_2024_bovada_sides.csv"),
        ("NHL_MULTISPORT_RETRY_20261222T052214Z", "october_2024_early_multisport_sides.csv"),
    ):
        yield folder, read(file)


def build(cache):
    schedule = {r["game_id"]: r for r in read("historical_market_recovery_index.csv")}
    deadlines = {}
    for game in schedule.values():
        day, start = game["date"], game["start_time_utc"]
        deadlines[day] = min(deadlines.get(day, start), start)
    selected = {}
    for population, filename in (
        ("complete_date", "historical_complete_slate_market_pairs_v2.csv"),
        ("partial_date", "partial_date_forecast_contracts.csv"),
    ):
        for row in read(filename):
            key = tuple(row[k] for k in FIELDS)
            assert key not in selected
            selected[key] = population
    assert Counter(selected.values()) == {"complete_date": 504, "partial_date": 150}
    output = []
    for folder, rows in sources():
        subset = [r for r in rows if tuple(r[k] for k in FIELDS) in selected]
        verify(cache / folder, subset)
        for row in subset:
            game = schedule[row["game_id"]]
            population = selected[tuple(row[k] for k in FIELDS)]
            deadline = deadlines[game["date"]] if population == "complete_date" else game["start_time_utc"]
            capture = datetime.strptime(row["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            assert capture < datetime.fromisoformat(deadline)
            output.append(dict(game_id=row["game_id"], season=game["season_label"], league_date=game["date"],
                               away=game["away_abbr"], home=game["home_abbr"], population=population,
                               cutoff_utc=deadline, game_start_utc=game["start_time_utc"],
                               capture_utc=row["capture_utc"], response_sha256=row["response_sha256"],
                               **{k: row[k] for k in RAW_FIELDS}))
    boards = defaultdict(list)
    for row in output:
        boards[row["game_id"]].append(row)
    expected = {(m, s) for m, sides in (("Moneyline", "AH"), ("Puck Line", "AH"), ("Total", "OU")) for s in sides}
    assert len(boards) == 218
    for rows in boards.values():
        assert len(rows) == 6 and {(r["market"], r["side"]) for r in rows} == expected
        assert len({(r["capture_utc"], r["response_sha256"], r["original_url"], r["book_event_id"]) for r in rows}) == 1
    return sorted(output, key=lambda r: (r["league_date"], r["game_id"], r["market"], r["side"]))


if __name__ == "__main__":
    rows = build(Path(sys.argv[1]))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
