"""Check archived Grand Salami pairs and official slate membership against saved response bytes."""
import argparse
import base64
import csv
import gzip
import hashlib
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def verify(cache):
    sides = rows("grand_salami_archived_market_sides.csv")
    boards = rows("grand_salami_archived_slate_scope.csv")
    for board in boards:
        capture = board["capture_utc"]
        sources = []
        for file in cache.glob(capture + "-*.json"):
            body = file.read_bytes()
            if hashlib.sha256(body).hexdigest() == board["response_sha256"]:
                digest = base64.b32encode(hashlib.sha1(body).digest()).decode()
                if file.name != f"{capture}-{digest}.json":
                    raise ValueError("Archive filename digest mismatch")
                sources.append(body)
        body, = sources
        groups = json.loads(gzip.decompress(body) if body.startswith(b"\x1f\x8b") else body)
        event, = [e for group in groups for e in group.get("events", [])
                  if str(e["id"]) == board["book_event_id"] and e["description"] == "Away Goals @ Home Goals"]
        if event["live"] or event["notes"] != board["printed_notes"]:
            raise ValueError("Aggregate eligibility or notes mismatch")
        for r in (r for r in sides if r["capture_utc"] == capture and r["book_event_id"] == board["book_event_id"]):
            market, = [m for g in event["displayGroups"] if g["description"] == "Game Lines" for m in g["markets"]
                       if str(m["id"]) == r["market_id"] and m["description"] == r["market"]
                       and m["period"]["main"] and not m["period"]["live"] and m["status"] == "O"]
            side, = [o for o in market["outcomes"] if str(o["id"]) == r["outcome_id"] and o["status"] == "O"]
            price = side["price"]
            observed = (side["type"], side["description"], str(price["id"]), str(price.get("handicap", "")), price["american"])
            if observed != tuple(r[f] for f in ("side", "description", "price_id", "handicap", "american")):
                raise ValueError(f"Aggregate side differs for {r['outcome_id']}")
    for record in json.loads((DATA / "grand_salami_official_slate_members.json").read_text()):
        day, digest = record["date"], record["response_sha256"]
        raw = (cache / f"schedule-{day}-{digest}.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Official schedule digest mismatch")
        entry, = [w for w in json.loads(raw)["gameWeek"] if w["date"] == day]
        games = {g["id"]: g for g in entry["games"] if g["gameType"] in (2, 3)}
        if set(games) != {g["game_id"] for g in record["games"]}:
            raise ValueError(f"Official slate membership differs on {day}")
        for g in record["games"]:
            original = games[g["game_id"]]
            if (original["startTimeUTC"], original["awayTeam"]["abbrev"], original["homeTeam"]["abbrev"]) != (
                    g["game_time"], g["away_team_abbr"], g["home_team_abbr"]):
                raise ValueError(f"Official game differs on {day}")
    print(f"Verified {len(boards)} Grand Salami boards and {len(sides)} side prices.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    verify(parser.parse_args().cache)
