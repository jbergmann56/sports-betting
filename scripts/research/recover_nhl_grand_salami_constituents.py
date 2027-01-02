"""Print same-response constituent total pairs for the ten historical Grand Salami boards."""
import argparse
import csv
import gzip
import hashlib
import json
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
FIELDS = ("slate_date capture_utc response_sha256 aggregate_event_id game_id season_phase "
          "game_event_id matchup book_start_ms league_start_utc total_market_id total_line "
          "over_outcome_id over_price_id over_american under_outcome_id under_price_id under_american").split()


def read_rows(filename):
    with (DATA / filename).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def verified_groups(cache, board):
    for file in cache.glob(board["capture_utc"] + "-*.json"):
        body = file.read_bytes()
        if hashlib.sha256(body).hexdigest() == board["response_sha256"]:
            return json.loads(gzip.decompress(body) if body.startswith(b"\x1f\x8b") else body)
    raise ValueError(f"Missing verified response for {board['slate_date']}")


def constituent_rows(cache):
    schedule = {r["game_id"]: r for r in read_rows("historical_market_recovery_index.csv")}
    aliases = {"Arizona Coyotes": "ARI"}
    for row in read_rows("wayback_pregame_boards_v1.csv"):
        for team, key in zip(row["matchup"].split(" @ "), ("away_abbr", "home_abbr")):
            abbr = schedule[row["game_id"]][key]
            if aliases.setdefault(team, abbr) != abbr:
                raise ValueError(f"Ambiguous alias for {team}")
    slates = {s["date"]: s["games"] for s in json.loads((DATA / "grand_salami_official_slate_members.json").read_text())}
    for board in read_rows("grand_salami_archived_slate_scope.csv"):
        ts = board["capture_utc"]
        cap = datetime.strptime(ts, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc).timestamp()
        events = [e for g in verified_groups(cache, board) if [p["description"] for p in g["path"]] == ["NHL", "Hockey"]
                  for e in g["events"] if e["description"] != "Away Goals @ Home Goals" and " @ " in e["description"]]
        for game in slates[board["slate_date"]]:
            start = datetime.fromisoformat(game["game_time"]).timestamp()
            event, = [e for e in events if [aliases.get(t) for t in e["description"].split(" @ ")] ==
                      [game["away_team_abbr"], game["home_team_abbr"]] and abs(e["startTime"] / 1000 - start) <= 3600]
            if event["live"] or cap >= min(start, event["startTime"] / 1000):
                raise ValueError(f"Member was already live or past scheduled start at {ts}")
            market, = [m for group in event["displayGroups"] if group["description"] == "Game Lines"
                       for m in group["markets"] if m["description"] == "Total" and m["period"]["main"]
                       and m["period"]["description"] in ("Game", "Match") and not m["period"]["live"] and m["status"] == "O"]
            outcomes = {o["type"]: o for o in market["outcomes"] if o["status"] == "O"}
            if set(outcomes) != {"O", "U"} or len(market["outcomes"]) != 2:
                raise ValueError(f"Incomplete total market {market['id']}")
            over, under = outcomes["O"], outcomes["U"]
            line = Decimal(over["price"]["handicap"])
            if line != Decimal(under["price"]["handicap"]) or line <= 0:
                raise ValueError(f"Unequal or invalid total lines for {game['game_id']}")
            sides = [v for o in (over, under) for v in (o["id"], o["price"]["id"], o["price"]["american"])]
            yield [board["slate_date"], ts, board["response_sha256"], board["book_event_id"], game["game_id"],
                   game["game_type"], event["id"], event["description"], event["startTime"], game["game_time"],
                   market["id"], line, *sides]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(constituent_rows(parser.parse_args().cache))
