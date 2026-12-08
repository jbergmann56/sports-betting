import csv
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from subprocess import check_output

root = Path(__file__).resolve().parent
raw = root / "nhl_schedule_raw"
windows = [
    (20202021, "2021-01-13", "2021-07-11", 868),
    (20212022, "2021-10-12", "2022-06-30", 1312),
    (20222023, "2022-10-07", "2023-06-30", 1312),
    (20232024, "2023-10-10", "2024-06-30", 1312),
    (20242025, "2024-10-04", "2025-06-30", 1312),
]
requests = {}
for season, first, last, expected in windows:
    day = date.fromisoformat(first)
    while day <= date.fromisoformat(last):
        requests[str(day)] = season
        day += timedelta(days=7)


def capture(day):
    path = raw / f"{day}.json"
    meta = raw / f"{day}.meta.json"
    url = f"https://api-web.nhle.com/v1/schedule/{day}"
    body = check_output(["curl.exe", "-fsS", "--retry", "2", "--max-time", "25", url])

    retrieved = datetime.now(timezone.utc).isoformat()
    json.loads(body)
    path.write_bytes(body)
    meta.write_text(json.dumps(dict(url=url, retrieved_utc=retrieved,
                                    sha256=hashlib.sha256(body).hexdigest())) + "\n")


def compile_ledger():
    games = {}
    for day, season in requests.items():
        body = (raw / f"{day}.json").read_bytes()
        meta = json.loads((raw / f"{day}.meta.json").read_bytes())
        assert hashlib.sha256(body).hexdigest() == meta["sha256"]
        week = json.loads(body)
        assert [d["date"] for d in week["gameWeek"]] == [
            str(date.fromisoformat(day) + timedelta(days=i)) for i in range(7)
        ]
        for daily in week["gameWeek"]:
            for game in daily["games"]:
                if game["season"] != season or game["gameType"] not in (2, 3):
                    continue
                if game["gameState"] not in ("OFF", "FINAL"):
                    raise ValueError(f"Nonfinal game: {game['id']}")
                away, home = game["awayTeam"], game["homeTeam"]
                outcome = game["gameOutcome"]["lastPeriodType"]
                assert outcome in ("REG", "OT", "SO") and away["score"] != home["score"]
                row = dict(season=season, nhl_game_id=game["id"], game_type=game["gameType"],
                           date=game["gameDate"] if "gameDate" in game else daily["date"],
                           start_utc=game["startTimeUTC"], neutral_site=game["neutralSite"],
                           away_id=away["id"], home_id=home["id"], away=away["abbrev"],
                           home=home["abbrev"], away_goals=away["score"], home_goals=home["score"],
                           outcome=outcome, source_file=f"nhl_schedule_raw/{day}.json", **meta)
                assert row["nhl_game_id"] not in games
                games[row["nhl_game_id"]] = row
    rows = sorted(games.values(), key=lambda row: (row["start_utc"], row["nhl_game_id"]))
    for season, _, _, expected in windows:
        regular = sum(r["season"] == season and r["game_type"] == 2 for r in rows)
        playoffs = sum(r["season"] == season and r["game_type"] == 3 for r in rows)
        assert regular == expected, (season, regular, expected)
        print(season, regular, playoffs)
    with (root / "official_results.csv").open("x", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        raw.mkdir(exist_ok=True)
        pending = [day for day in requests if not (raw / f"{day}.meta.json").exists()]
        with ThreadPoolExecutor(max_workers=6) as executor:
            list(executor.map(capture, pending))
    compile_ledger()
