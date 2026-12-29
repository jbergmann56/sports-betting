"""Freeze the first observed December 29 MomentumNHL edition against both dated ledgers."""
import csv
import hashlib
import io
import json
import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
PINS = {"receipts.json": "1e3a557bcff5224e5b718ac77c3b43d14857ef02872dd0d1a9abdc51724f1b28",
        "score.json": "6916370cd5c13b8a9acdf97be4fbc5a0853c5e336104cc78c0d7796a6d26368c",
        "momentum.html": "a0642042ed216f2c7931934a38e7ec4c4598f0631d10ffcde8d192c810024691"}
PUCK = "ba85aabb9246210764ef5865cc26c9329ac184e3a29d045d6adc05ae7cbdb2f8"
DAY = "2026-12-29"
CARD = (r"(\d+:\d+ [AP]M) PT [^%]+? Expected goals ([\d.]+) \S+ ([\d.]+) "
        r"Pregame win probability ([A-Z]{3}) ([\d.]+)% ([A-Z]{3}) ([\d.]+)%")


def predictions(soup):
    # Read the serialized public card data as JSON. Never evaluate the surrounding script.
    prefix = "self.__next_f.push("
    found = []
    for script in soup.find_all("script"):
        s = script.text
        if not s.startswith(prefix+"[1,") or not s.endswith(")"):
            continue
        payload = json.loads(s[len(prefix):-1])[1]
        if '"initial":[{"projection":' in payload:
            found.append(json.JSONDecoder(parse_float=Decimal).raw_decode(payload.split('"initial":', 1)[1])[0])
    if len(found) != 1:
        raise ValueError("expected one prediction array")
    return found[0]


def verify_game(g, item, card, puck, stamp):
    p = item["projection"]
    clock, x, y, a, pa, h, ph = card
    start = datetime.fromisoformat(g["startTimeUTC"])
    assert g["gameState"] == "FUT" and g["gameScheduleState"] == "OK" and item["live"]["state"] == "pre"
    assert g["gameDate"] == p["game_date"] == DAY
    assert str(g["id"]) == puck["game_id"] == p["game_id"]
    assert datetime.fromisoformat(p["as_of"]) <= stamp < start
    assert start == datetime.fromisoformat(p["start_date"]) == datetime.fromisoformat(puck["start_utc"])
    assert clock == start.astimezone(timezone(timedelta(hours=-8))).strftime("%I:%M %p").lstrip("0")
    assert p["model_version"] == "nhl-poisson-v2.2" and p["missing_input_count"] == 0
    assert p["market_home_prob"] is None and p["market_total"] is None
    assert p["pure_home_win_prob"] == p["home_win_prob"] and p["pure_model_total"] == p["model_total"]
    for side, team, stated, goals in (("away", a, pa, x), ("home", h, ph, y)):
        assert g[side+"Team"]["abbrev"] == p[side+"_team_abbr"] == team == puck[side]
        val, rate = p[side+"_win_prob"], p[side+"_lambda"]
        assert 0 < val < 1 and 0 < Decimal(puck["p_"+side]) < 1 and rate > 0
        assert round(100*val, 1) == Decimal(stated) and round(rate, 2) == Decimal(goals)
    assert abs(p["away_win_prob"]+p["home_win_prob"]-1) < Decimal("1e-12")
    assert abs(p["model_total"]-p["away_lambda"]-p["home_lambda"]) < Decimal("1e-12")
    assert Decimal(pa)+Decimal(ph) == 100
    assert abs(Decimal(puck["p_away"])+Decimal(puck["p_home"])-1) < Decimal("1e-7")
    return dict(game_id=p["game_id"], away=a, home=h, start_utc=g["startTimeUTC"],
                momentum_p_away=Decimal(pa)/100, momentum_p_home=Decimal(ph)/100,
                puckcast_p_home=puck["p_home"], away_expected_goals=x, home_expected_goals=y,
                version=p["model_version"], publisher_as_of=p["as_of"], received_utc=stamp.isoformat(),
                raw_p_away=p["away_win_prob"], raw_p_home=p["home_win_prob"],
                raw_away_goals=p["away_lambda"], raw_home_goals=p["home_lambda"], raw_total=p["model_total"])


def freeze(folder):
    if not __debug__:
        raise RuntimeError("assertions required")
    bodies = {k: (folder/k).read_bytes() for k in PINS}
    assert all(hashlib.sha256(bodies[k]).hexdigest() == sha for k, sha in PINS.items())
    league, pub = json.loads(bodies["receipts.json"])
    assert league["status"] == pub["status"] == 200
    assert league["sha256"] == PINS["score.json"] and pub["sha256"] == PINS["momentum.html"]
    stamp = datetime.fromisoformat(pub["received"])
    assert datetime.fromisoformat(league["received"]) < stamp
    soup = BeautifulSoup(bodies["momentum.html"], "html.parser")
    text = " ".join(soup.stripped_strings)
    assert "Today's NHL Predictions Dec 29, 2026" in text and text.count("Prediction Pending") == 11
    cards = re.findall(CARD, text)
    display = {(c[3], c[5]): c for c in cards}
    raw = predictions(soup)
    by_id = {i["projection"]["game_id"]: i for i in raw}
    table = (HERE/"puckcast_dec29_pregame_ml.csv").read_text(encoding="utf8")
    assert hashlib.sha256(table.encode()).hexdigest() == PUCK
    pc = list(csv.DictReader(io.StringIO(table)))
    games = json.loads(bodies["score.json"])["games"]
    official = {str(g["id"]): g for g in games}
    assert len(official) == len(games) == len(pc) == len(cards) == len(display) == len(raw) == len(by_id) == 11
    assert set(official) == set(by_id) == {p["game_id"] for p in pc}
    rows = [verify_game(official[p["game_id"]], by_id[p["game_id"]], display[p["away"], p["home"]], p, stamp)
            for p in pc]
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()
