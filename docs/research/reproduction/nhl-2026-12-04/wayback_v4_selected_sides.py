"""Materialize the frozen v4 per-game selection with original side identifiers."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

from wayback_v4_slate_coverage import read

IDENTITY = ("game_id", "season", "capture_utc", "original_url", "book_event_id", "response_sha256")
EXPECTED = [(market, side) for market in ("Moneyline", "Puck Line", "Total")
            for side in ("OU" if market == "Total" else "AH")]


def materialize():
    schedule = {r["game_id"]: r for r in read("historical_market_recovery_index.csv")}
    selection = read("wayback_pregame_boards_v4_selection.csv")
    if len({r["game_id"] for r in selection}) != len(selection):
        raise ValueError("Repeated selected game")
    by_source = defaultdict(list)
    for board in selection:
        by_source[board["file"]].append(board)
    for filename, boards in sorted(by_source.items()):
        groups = defaultdict(list)
        for row in read(filename):
            groups[tuple(row[k] for k in IDENTITY)].append(row)
        for board in boards:
            game = schedule[board["game_id"]]
            rows = groups[tuple(board[k] for k in IDENTITY)]
            if Counter((r["market"], r["side"]) for r in rows) != Counter(EXPECTED):
                raise ValueError(f"Incomplete or duplicate sides for {board['game_id']}")
            captured = datetime.strptime(board["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            lead = (datetime.fromisoformat(game["start_time_utc"]) - captured).total_seconds()
            if lead <= 0 or game["season_label"] != board["season"]:
                raise ValueError("Invalid pregame timing or season")
            for row in sorted(rows, key=lambda r: EXPECTED.index((r["market"], r["side"]))):
                if not all(row[k] for k in ("market_id", "outcome_id", "price_id", "american")):
                    raise ValueError("Missing original quote evidence")
                if int(row["seconds_before_league_start"]) != lead:
                    raise ValueError("Source and schedule disagree on capture lead")
                yield dict(league_date=game["date"], league_start_utc=game["start_time_utc"],
                           away_abbr=game["away_abbr"], home_abbr=game["home_abbr"],
                           source_file=filename, **row)


if __name__ == "__main__":
    rows = sorted(materialize(), key=lambda r: (r["league_start_utc"], r["game_id"],
                                                EXPECTED.index((r["market"], r["side"]))))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
