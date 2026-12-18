"""Print verified 2022-23 NHL sides from locally preserved multi-sport coupons."""
import argparse
import base64
import csv
import gzip
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
FIELDS = ("game_id season seconds_before_league_start capture_utc original_url response_sha256 "
          "book_event_id matchup book_start_ms market market_id outcome_id price_id side handicap american").split()


def read_csv(name):
    with (DATA / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def game_rows(event, game, capture, metadata):
    start = datetime.fromisoformat(game["start_time_utc"])
    lead = int((start - capture).total_seconds())
    if event["live"] or capture.timestamp() * 1000 >= event["startTime"] or lead <= 0:
        print(f"Excluded by pregame cutoff: {game['game_id']}, lead {lead}s", file=sys.stderr)
        return []
    group, = [g for g in event["displayGroups"] if g["description"] == "Game Lines"]
    rows = []
    for name in ("Moneyline", "Puck Line", "Total"):
        market, = [m for m in group["markets"] if m["description"] == name and m["period"]["main"]
                   and not m["period"]["live"] and m["status"] == "O"]
        outcomes = market["outcomes"]
        expected = {"O", "U"} if name == "Total" else {"A", "H"}
        if (len(outcomes) != 2 or {o["type"] for o in outcomes} != expected or
                len({o["id"] for o in outcomes}) != 2 or len({o["price"]["id"] for o in outcomes}) != 2):
            raise ValueError(f"Incomplete pair on {market['id']}")
        if name != "Moneyline":
            lines = {float(o["price"]["handicap"]) for o in outcomes}
            if (name == "Puck Line" and lines != {-1.5, 1.5}) or (
                    name == "Total" and (len(lines) != 1 or min(lines) <= 0)):
                raise ValueError(f"Invalid lines on {market['id']}")
        for o in outcomes:
            p = o["price"]
            if name != "Total":
                selected = event["description"].split(" @ ")[0 if o["type"] == "A" else 1]
                if o["description"] != selected:
                    raise ValueError(f"Unexpected team on {o['id']}")
            if o["status"] != "O" or (p["american"] != "EVEN" and abs(int(p["american"])) < 100):
                raise ValueError(f"Invalid side {o['id']}")
            rows.append([game["game_id"], game["season_label"], lead, metadata["capture_utc"],
                         metadata["url"], metadata["sha256"], event["id"], event["description"],
                         event["startTime"], name, market["id"], o["id"], p["id"], o["type"],
                         p.get("handicap", ""), p["american"]])
    return rows


def recover(cache):
    schedule = {g["game_id"]: g for g in read_csv("historical_market_recovery_index.csv")}
    aliases = {"Arizona Coyotes": "ARI"}
    for row in read_csv("wayback_pregame_boards_v1.csv"):
        for name, side in zip(row["matchup"].split(" @ "), ("away_abbr", "home_abbr")):
            abbr = schedule[row["game_id"]][side]
            if aliases.setdefault(name, abbr) != abbr:
                raise ValueError(f"Inconsistent abbreviation for {name}")
    output = []
    for label in ("manifest", "retry"):
        file = DATA / f"wayback_2022_23_multisport_coupon_{label}.json"
        for r in json.loads(file.read_text()):
            if r["status"] != "digest_verified":
                continue
            ts, digest = r["capture_utc"], r["cdx_digest"]
            body = (cache / f"{ts}-{digest}.json").read_bytes()
            if (base64.b32encode(hashlib.sha1(body).digest()).decode() != digest or
                    hashlib.sha256(body).hexdigest() != r["sha256"] or
                    r["effective_url"] != f"https://web.archive.org/web/{ts}id_/{r['url']}"):
                raise ValueError(f"Archive provenance mismatch at {ts}")
            capture = datetime.strptime(ts, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            for group in json.loads(gzip.decompress(body) if body.startswith(b"\x1f\x8b") else body):
                if [p["description"] for p in group["path"]] != ["NHL", "Hockey"]:
                    continue
                for event in group["events"]:
                    away, home = [aliases[t] for t in event["description"].split(" @ ")]
                    game, = [g for g in schedule.values() if g["season_label"] == "2022-23"
                             and (g["away_abbr"], g["home_abbr"]) == (away, home)
                             and abs(datetime.fromisoformat(g["start_time_utc"]).timestamp()
                                     - event["startTime"] / 1000) <= 3600]
                    output.extend(game_rows(event, game, capture, r))
    return sorted(output, key=lambda r: (r[0], r[3], r[9], r[13]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(recover(parser.parse_args().cache))
