"""Reconcile the earlier Bovada boards to original bytes and both NHL club schedules."""
import csv
import json
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from wayback_v4_verify_raw import verify

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def audit(cache):
    rows = read("wayback_pre2023_multisport_side_observations.csv")
    print("raw responses / gzip / sides", verify(cache, rows))
    games = defaultdict(list)
    for row in rows:
        games[row["game_id"]].append(row)
    scheduled = defaultdict(list)
    with zipfile.ZipFile(ROOT / "pre2023_official_club_schedules.zip") as archive:
        for filename in archive.namelist():
            for game in json.loads(archive.read(filename))["games"]:
                if str(game["id"]) in games:
                    scheduled[str(game["id"])].append((filename, game))
    keys = {(m,s) for m in ("Moneyline","Puck Line","Total") for s in ("OU" if m == "Total" else "AH")}
    leads = []
    for game_id, sides in games.items():
        assert Counter((r["market"],r["side"]) for r in sides) == Counter(keys)
        records = scheduled[game_id]
        assert len(records) == 2
        first = records[0][1]
        assert {filename for filename, _ in records} == {
            f"{first[side]['abbrev']}_{str(first['season'])[-4:]}.json" for side in ("awayTeam","homeTeam")}
        for _, game in records:
            assert (game["awayTeam"]["abbrev"], game["homeTeam"]["abbrev"], game["startTimeUTC"]) == (
                first["awayTeam"]["abbrev"], first["homeTeam"]["abbrev"], first["startTimeUTC"])
        for r in sides:
            capture = datetime.strptime(r["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            lead = (datetime.fromisoformat(first["startTimeUTC"]) - capture).total_seconds()
            assert lead == int(r["seconds_before_league_start"]) and lead > 0
            assert capture.timestamp()*1000 < int(r["book_start_ms"])
            leads.append(int(lead))
    gaps = {r["game_id"] for r in read("pre2023_official_result_audit.csv")}
    evidence = json.loads((ROOT / "pre2023_gap_observed_under_2021020191.json").read_bytes())
    assert games.keys() & gaps == {evidence["game_id"]}
    assert evidence["observed_under"] in games[evidence["game_id"]]
    assert evidence["original_under"] is None
    print("games / gap games / minimum and maximum lead seconds", len(games), len(games.keys() & gaps), min(leads), max(leads))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
