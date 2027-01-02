"""Read-only audit of PuckCast editions. Ignore book prices and all outcomes."""
import csv
import io
import json
import re
from datetime import datetime as dt
from decimal import Decimal as D

from bs4 import BeautifulSoup
from momentum_editions import HERE, PUCK, benchmark, checked, index, render

CAPTURES = [
    ("19", "NHL_PUCKCAST_20261219_1455", "0cd742f0a3b516f34dfe1f8746e63fd3e4de406a6ed3970bccc67da20a5648d0"),
    ("20", "NHL_DEC20_GAMEDAY_0816", "3544d4a84d9bc34d8ed4a5216e8a48e36a6f7767f23c9f0dd317163038703af7"),
    ("21", "NHL_DEC21_GAMEDAY_1508", "f20464f2a814382919615bee438ca4a1ad83738939dc83abf9b03509cdd81219"),
    ("28", "NHL_WINDOW_CHECK_20261228T172344Z", "350f0c1652d0a32b2d8c524d23079e79c9f7a3d5c0c5d419e69976feece5a36d"),
    ("29", "NHL_WINDOW_CHECK_20261229T032350Z", "446b2a6dfdc76003d41c2f3c7d963d15d79e1bb69a5151b216d7d969308aca23"),
    ("29", "NHL_WINDOW_CHECK_20261229T082017Z", "61ae52b611bf1205ae7e08f8b9ed1575408b92c5503c9408d9a7139f80b640a7"),
]
METHOD = "NHL_PUCKCAST_METHOD_20261229T082133Z"
MOMENTUM = "dec4fb0730c526f3fd36e38a50aa5e89467316ff52e0f8cee13d5233aaefa618"
CARD = r"([A-Z]{3}) @ ([A-Z]{3}) [A-Z][-+]? ([A-Z]{3}) ([\d.]+)%"
SCORE = r"Proj\. score ([A-Z]{3}) ([\d.]+) . ([\d.]+) ([A-Z]{3})"


def embedded(html, key):
    token = '"'+key+'":'
    if html.count(token) != 1:
        raise ValueError("missing or ambiguous "+key)
    return json.JSONDecoder(parse_float=D).raw_decode(html.split(token)[1])[0]


def table(name, sha):
    text = checked((HERE/name).read_text(encoding="utf8").encode(), sha)
    return list(csv.DictReader(io.StringIO(text.decode())))


def method(root):
    folder = root/METHOD
    receipt = checked((folder/"receipt.json").read_bytes(),
                      "cc2d373d43c695d25677e4eb8e0ae1df7f89c6b0633b02c5dd6d3dc703b9885c")
    m = json.loads(receipt)
    assert m["url"] == "https://puckcast.ai/how-it-works" and m["status"] == 200
    body = checked((folder/"method.html").read_bytes(), m["sha256"])
    text = " ".join(BeautifulSoup(body, "html.parser").stripped_strings)
    assert all(key in text for key in ("v2.0 en95+trend", "C=0.02", "No betting lines", "market 70%"))


def load_page(root, day, directory, digest):
    folder = root/directory
    receipt = "receipts.json" if day == "29" else "captures.json"
    meta = json.loads(checked((folder/receipt).read_bytes(), digest))
    if isinstance(meta, list):
        pub, league, _ = meta
        filename = "puckcast.html"
    else:
        filename = "dated.html" if "dated.html" in meta else "puckcast.html"
        pub, league = meta[filename], meta["score.json"]
    date = "2026-12-"+day
    preliminary = filename == "dated.html"
    assert pub["url"] == "https://puckcast.ai/predictions"+("/"+date if preliminary else "")
    assert league["url"].split("?")[0] == "https://api-web.nhle.com/v1/score/"+date
    body = checked((folder/filename).read_bytes(), pub["sha256"])
    official = json.loads(checked((folder/"score.json").read_bytes(), league["sha256"]))
    html = body.decode().replace(chr(92)+chr(34), chr(34))
    text = " ".join(BeautifulSoup(body, "html.parser").stripped_strings)
    assert "v2.0.0" in text and ("Preliminary" in text) == preliminary
    assert ("Predictions Today, Dec "+day in text) != preliminary
    updated = re.findall(r"Updated (Dec \d+, \d+:\d+ [AP]M ET)", text)
    assert len(updated) == 1
    modified = set(re.findall(r'"dateModified":"([^"]+)"', html))
    assert len(modified) == (0 if preliminary else 1)
    stamp = pub.get("received", pub.get("retrieved_utc"))
    if modified:
        assert dt.fromisoformat(next(iter(modified))) <= dt.fromisoformat(stamp)
    info = dict(day=date, edition="PRELIMINARY" if preliminary else "GAME_DAY",
                directory=directory, url=pub["url"], page_sha=pub["sha256"], receipt_sha=digest,
                received=stamp, updated_et=updated[0], page_modified=next(iter(modified), ""),
                league_url=league["url"], league_sha=league["sha256"],
                league_received=league.get("received", league.get("retrieved_utc")))
    items = index(embedded(html, "todaysPredictions"), lambda r: r["id"])
    games = index(official["games"], lambda r: str(r["id"]))
    extras = embedded(html, "extras")
    cards = index(re.findall(CARD, text), lambda c: (c[0], c[1]))
    goals = re.findall(SCORE, text)
    scores = index(goals, lambda c: (c[0], c[-1])) if goals else {}
    assert len(goals) == text.count("Proj. score") and scores.keys() <= cards.keys()
    assert games.keys() == items.keys() == extras.keys()
    assert len(cards) == len(games)
    return info, items, games, extras, cards, scores


def forecast(r, g, m, info, card):
    key = r["id"]
    assert key == str(g["id"]) == m["game_id"] and g["gameDate"] == info["day"] == r["gameDate"]
    assert g["gameState"] in ("FUT", "PRE") and g["gameScheduleState"] == "OK"
    assert r["coldStart"] is False
    start = dt.fromisoformat(g["startTimeUTC"])
    assert start == dt.fromisoformat(r["startTimeUtc"]) == dt.fromisoformat(m["start_utc"])
    assert max(dt.fromisoformat(info[k]) for k in ("received", "league_received")) < start
    for i, side in enumerate(("away", "home")):
        assert card[i] == m[side] == g[side+"Team"]["abbrev"] == r[side+"Team"]["abbrev"]
    a, h = r["awayWinProb"], r["homeWinProb"]
    lens = r["lens_prob_home"]
    assert 0 < a < 1 and 0 < h < 1 and abs(a+h-1) < D("1e-7") and 0 < lens < 1
    favorite = "home" if h > a else "away"
    assert h != a and r["modelFavorite"] == favorite and card[2] == m[favorite]
    assert abs(D(card[3])-max(h, a)*100) <= D(".05")
    assert r["lens_favorite"] == ("home" if lens > D(".5") else "away")
    return dict(game_id=key, away=m["away"], home=m["home"], start_utc=g["startTimeUTC"], p_away=a, p_home=h)


def projections(extra, visible, home):
    flags = {k+"_present": int(v not in (None, "$undefined")) for k, v in extra.items()
             if k in ("rest", "goalies", "market")}
    t = extra["totals"]
    if not t:
        assert visible is None
        return dict(**flags, goals_visible=0, away_goals="", home_goals="", total="",
                    display_away="", display_home="", direction_conflict="", poisson_gap_pp="",
                    compatible_rounding="")
    x, y = t["expectedAwayGoals"], t["expectedHomeGoals"]
    assert x > 0 and y > 0 and abs(x+y-t["expectedTotal"]) <= D(".01")
    if visible:
        assert abs(D(visible[1])-x) <= D(".05") and abs(D(visible[2])-y) <= D(".05")
    low, mid, high = [benchmark(y+t, x-t) for t in (D("-.005"), D(0), D(".005"))]
    eps = D(".00005")
    return dict(**flags, goals_visible=int(bool(visible)), away_goals=x, home_goals=y,
                total=t["expectedTotal"], display_away=visible[1] if visible else "",
                display_home=visible[2] if visible else "",
                direction_conflict=int((y-x)*(home-D(".5")) < 0),
                poisson_gap_pp=f"{100*abs(mid-home):.9f}",
                compatible_rounding=int(low-eps <= home <= high+eps))

def audit(root):
    if not __debug__:
        raise RuntimeError("assertions required")
    method(root)
    paired = index([r for r in table("momentum_editions.csv", MOMENTUM)
                    if r["role"] == "PREGAME"], lambda r: r["game_id"])
    first = index([row for tag, sha in PUCK for row in table(f"puckcast_dec{tag}_ml.csv", sha)],
                  lambda r: r["game_id"])
    assert paired.keys() == first.keys()
    sources, rows, second, used = [], [], [], set()
    for day, directory, digest in CAPTURES:
        info, items, games, extras, cards, scores = load_page(root, day, directory, digest)
        sources.append(info)
        for key in sorted(items):
            r, m = items[key], paired[key]
            names = m["away"], m["home"]
            f = forecast(r, games[key], m, info, cards[names])
            h = f["p_home"]
            if day == "29" and info["edition"] == "GAME_DAY":
                assert key in used
                second.append(f)
            else:
                assert key not in used
                assert h == D(m["puckcast_home"]) == D(first[key]["p_home"])
                assert f["p_away"] == D(first[key]["p_away"])
                used.add(key)
            features = projections(extras[key], scores.get(names), h)
            rows.append(dict(day=info["day"], edition=info["edition"], **f, received=info["received"],
                             lens_home=r["lens_prob_home"], favorite_diff=int(r["lens_favorite"] != r["modelFavorite"]),
                             shift_pp=(h-D(first[key]["p_home"]))*100, momentum_home=m["display_home"],
                             **features))
    assert used == paired.keys() and len(used) == 41
    assert len(second) == 11 and len(rows) == 52
    return {"puckcast_dec29_gameday_ml.csv": render(second), "puckcast_edition_audit.csv": render(rows),
            "puckcast_edition_sources.csv": render(sources)}
