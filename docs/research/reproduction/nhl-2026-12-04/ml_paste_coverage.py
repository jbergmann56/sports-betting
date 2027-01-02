"""Identify historical chat-only price pairs. No inferred book or capture time."""
import csv
from datetime import datetime as dt, timezone
from hashlib import sha256
import json
from november_linkage import pin
import re

from ml_disjoint import PANEL, sa

MESSAGES = "7972ec3ffa882950228de71e43c2e1be535320925d990e877427c0011c7db8a9"
TARGETS = "b37abfd4c090ce5f40cd2ee5fe58d10f74c58d9773b8e6f52ff444669377606a"
NAMES = dict(PHI="Philadelphia Flyers", BOS="Boston Bruins", DAL="Dallas Stars",
             WPG="Winnipeg Jets", TBL="Tampa Bay Lightning", DET="Detroit Red Wings",
             LAK="Los Angeles Kings", BUF="Buffalo Sabres", ANA="Anaheim Ducks",
             EDM="Edmonton Oilers", NSH="Nashville Predators", NJD="New Jersey Devils",
             NYR="New York Rangers", NYI="New York Islanders", SEA="Seattle Kraken",
             COL="Colorado Avalanche", WSH="Washington Capitals", TOR="Toronto Maple Leafs",
             CBJ="Columbus Blue Jackets", STL="St. Louis Blues", FLA="Florida Panthers",
             UTA="Utah Mammoth", VAN="Vancouver Canucks", CAR="Carolina Hurricanes",
             VGK="Vegas Golden Knights")


def prices(text, away, home):
    lines = [x.strip() for x in text.splitlines() if x.strip() not in ("Win", "Total", "")]
    i, = [j for j in range(len(lines)-1) if lines[j:j+2] == [NAMES[away], NAMES[home]]]
    if i < 6 or not lines[i-4].startswith("o ") or not lines[i-2].startswith("u "):
        raise ValueError("Ambiguous market")
    pair = lines[i-6:i-4]
    if any(not re.fullmatch(r"[+-][1-9]\d{2,}", x) for x in pair):
        raise ValueError("Invalid price pair")
    return tuple(pair)


def audit(folder):
    if not __debug__:
        raise RuntimeError("Assertions required")
    messages = json.loads(pin((folder/"market_messages.json").read_bytes(), MESSAGES))
    by_day = {dt.fromtimestamp(m["started"], timezone.utc).date().isoformat(): m for m in messages}
    targets = csv.DictReader(sa.pinned("ml_timing_weights.csv", TARGETS).decode().splitlines())
    panel = list(csv.DictReader(sa.pinned("side_audit.csv", PANEL).decode().splitlines()))
    out = []
    for t in targets:
        m = by_day[t["day"]]
        stamp = dt.fromtimestamp(m["started"], timezone.utc)
        a, h = prices(m["body"], t["away"], t["home"])
        forecasts = [r for r in panel if r["game_id"] == t["game_id"]]
        assert len(forecasts) == 4
        assert all((f["day"], f["away"], f["home"]) == (t["day"], t["away"], t["home"])
                   for f in forecasts)
        times = {r["model"]: dt.fromisoformat(r["timestamp"]) for r in forecasts}
        start, = {dt.fromisoformat(r["start"]) for r in forecasts}
        assert max(times["PuckCast"], times["MomentumNHL"]) < stamp
        assert stamp < times["Day-0 Champion"] == times["Week 8 Structural"] < start
        out.append(dict(game_id=t["game_id"], day=t["day"], away=t["away"], home=t["home"],
                        away_paste=a, home_paste=h, message=m["id"], chat_utc=stamp.isoformat(),
                        text_sha256=sha256(m["body"].encode()).hexdigest(),
                        publisher_latest=max(times["PuckCast"], times["MomentumNHL"]).isoformat(),
                        native_preserved=times["Day-0 Champion"].isoformat(), start=start.isoformat(),
                        bookmaker="", quote_received_utc="", event_id="", price_ids="",
                        status="BLOCKED_CHAT_ONLY"))
    assert len(out) == len({r["game_id"] for r in out}) == 13
    return out


def reproduce(root):
    folder = root/"NHL_WINDOW_CHECK_20270102T155837Z"
    sa.write_once("ml_paste_coverage", sa.render(audit(folder)))
