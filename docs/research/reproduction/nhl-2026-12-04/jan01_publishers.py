"""January 1 pregame publisher ML evidence only. No outcome access."""
import json
import re
from datetime import datetime as dt
from decimal import Decimal as D

from bs4 import BeautifulSoup

import momentum_editions as mo
import puckcast_editions as pc
from momentum_editions import checked, index, render
from november_linkage import write_once

DIR = "NHL_JAN01_PUBLISHERS_20270101T175533Z"
RECEIPTS = "f67381685d127e5eb96048453ef314f5a74f5361c66f346e817ce66d7f2ae072"
DAY = "2027-01-01"


def receipt_times(meta, cutoff):
    times = {}
    for name, rec in meta.items():
        t = dt.fromisoformat(rec["received"])
        if rec["status"] != 200 or not dt.fromisoformat(rec["requested"]) <= t < cutoff:
            raise ValueError("Missing or late response")
        times[name] = t
    return times


def replay(root):
    if not __debug__:
        raise RuntimeError("Requires assertions")
    d = root/DIR
    meta = json.loads(checked((d/"receipts.json").read_bytes(), RECEIPTS))
    p, m, s = "puckcast.html", "momentum.html", "score.json"
    assert set(meta) == {p, m, s}
    data = {k: checked((d/k).read_bytes(), r["sha256"]) for k, r in meta.items()}
    games = index(json.loads(data[s])["games"], lambda g: str(g["id"]))
    assert games.keys() == {str(n) for n in range(2026020650, 2026020655)}
    times = receipt_times(meta, min(dt.fromisoformat(g["startTimeUTC"]) for g in games.values()))
    html = data[p].decode().replace(chr(92)+chr(34), chr(34))
    items = index(pc.embedded(html, "todaysPredictions"), lambda r: r["id"])
    soup = {k: BeautifulSoup(data[k], "html.parser") for k in (p, m)}
    text = {k: " ".join(v.stripped_strings) for k, v in soup.items()}
    assert "Predictions Today (Jan 1)" in text[p] and "Preliminary" not in text[p]
    cards = index(re.findall(pc.CARD, text[p]), lambda c: (c[0], c[1]))
    forecasts = index(mo.predictions(soup[m]), lambda r: r["projection"]["game_id"])
    displays = index(re.findall(mo.CARD, text[m]), lambda c: (c[3], c[5]))
    assert items.keys() == forecasts.keys() == games.keys()
    assert len(cards) == len(displays) == 5
    info = dict(day=DAY, received=meta[p]["received"], league_received=meta[s]["received"])
    rows = []
    for key, g in sorted(games.items()):
        teams = (g["awayTeam"]["abbrev"], g["homeTeam"]["abbrev"])
        card = displays[teams]
        item = forecasts[key]
        projection = item["projection"]
        assert dt.fromisoformat(projection["as_of"]) <= times[m]
        row = dict(game_id=key, away=teams[0], home=teams[1], start_utc=g["startTimeUTC"],
                   p_away=D(card[4])/100, p_home=D(card[6])/100)
        mo.verify_pregame(g, item, row, card, [times[m], times[s]])
        puck = pc.forecast(items[key], g, row, info, cards[teams])
        rows.append(dict(game_id=key, away=teams[0], home=teams[1], start_utc=row["start_utc"],
                         momentum_away=row["p_away"], momentum_home=row["p_home"], momentum_version=projection["model_version"],
                         momentum_as_of=projection["as_of"], momentum_received=meta[m]["received"],
                         momentum_sha=meta[m]["sha256"], puckcast_away=puck["p_away"],
                         puckcast_home=puck["p_home"], puckcast_received=meta[p]["received"],
                         puckcast_sha=meta[p]["sha256"], nhl_received=meta[s]["received"],
                         nhl_sha=meta[s]["sha256"]))
    return rows


if __name__ == "__main__":
    import sys
    from pathlib import Path
    write_once("jan01_publishers", render(replay(Path(sys.argv[1]))))
