"""Audit published forecasts only. No score, native holdout or sportsbook inputs."""
import csv
import hashlib
import io
import json
import re
from datetime import datetime as dt
from decimal import Decimal as D
from pathlib import Path

from momentum_dec29 import BeautifulSoup, CARD, predictions

HERE = Path(__file__).resolve().parent
LATE = "../../results/2026-12-22-nhl-momentum-final-page-edition.json"
SOURCES = [
    ("NHL_MOMENTUM_20261219_1552", "momentum_dec19_pregame_ml.csv",
     "63b7261cb9c3d5471cff381c53835279eb092bf1c2640dbff1e1fc0f636c0549",
     "967a13e65d76f146ba1dec79ae3ae4786ea36615129afde09357279faf7177b2"),
    ("NHL_DEC20_GAMEDAY_0816", "momentum_dec20_gameday_ml.csv",
     "3544d4a84d9bc34d8ed4a5216e8a48e36a6f7767f23c9f0dd317163038703af7",
     "90acb2f4c15a2d0369e889994cbfb11173cb546749326bf8f27212146dd7af19"),
    ("NHL_DEC21_CHECK_0800", "momentum_dec21_pregame.csv",
     "cae988c1d666832986772036e8a53a7d7235fd64658a4dd2882c7b990127b4c0",
     "577f63cd060af6d6a9c26ffca6179a096cd0a2343c9f2ed08c4d44f4231982be"),
    ("NHL_WINDOW_CHECK_20261228T175337Z", "momentum_dec28_pregame_ml.csv",
     "3f7443257a8c8ee9c93fe40a6bbef2f0a1f9e5e8f0124a10bf61acd8a04e3cc9",
     "7d27ec975981f4e5040c9bef26b3e82c6a9a3a7c68c970893f27c10341d536e8"),
    ("NHL_WINDOW_CHECK_20261229T080107Z", "momentum_dec29_pregame.csv",
     "1e3a557bcff5224e5b718ac77c3b43d14857ef02872dd0d1a9abdc51724f1b28",
     "c48f71725e9ab27d431f25853f08c0f9d0d9a8e6d14dabffb7bb93d1e992452b"),
    ("NHL_DEC22_EXTERNAL_20261222T060948Z", LATE,
     "5a27f60904bf6d4d8603a320a6801fbb8cfcd34e3c78fb4246d9e062b0a2ba14",
     "65d3b7f22d5d71fc208b152dbd6340a32adb7d34bf58ab0052314ce6f2afe266"),
]
TOL = D("1e-12")


def checked(body, expected):
    if hashlib.sha256(body).hexdigest() != expected:
        raise ValueError("changed input")
    return body


def index(rows, key):
    by_id = {key(r): r for r in rows}
    if not by_id or len(by_id) != len(rows):
        raise ValueError("missing or duplicated games")
    return by_id


def benchmark(home, away):
    """Independent Poisson home win, with a half win for equal scores."""
    def masses(rate):
        if not 0 < rate < 10:
            raise ValueError("outside numerical range")
        terms = [(-rate).exp()]
        for i in range(1, 81):
            terms.append(terms[-1]*rate/i)
        assert abs(1-sum(terms)) < D("1e-23")
        return terms

    below = win = D(0)
    for h, a in zip(masses(home), masses(away)):
        win += h*(below+a/2)
        below += a
    return win


def classify(p):
    x, y = p["market_home_prob"], p["market_total"]
    home, total = p["home_win_prob"], p["model_total"]
    pure, base = p["pure_home_win_prob"], p["pure_model_total"]
    if not (0 < home < 1 and 0 < pure < 1 and total > 0 and base > 0):
        raise ValueError("invalid projection")
    if x is None and y is None:
        if (home, total) != (pure, base):
            raise ValueError("unexplained change")
        return "NO_FIELDS"
    if x is None or y is None or not (0 < x < 1 and y > 0):
        raise ValueError("incomplete publisher fields")
    return "MATCH" if abs(x-home) <= TOL else "DIFFERENT"


def bounds(raw, display):
    # Worst absolute score change over the two possible binary outcomes.
    brier = max(abs((raw-y)**2-(display-y)**2) for y in (0, 1))
    log = max(abs((raw/display).ln()), abs(((1-raw)/(1-display)).ln()))
    return brier, log


def verify_pregame(g, item, row, card, times):
    p = item["projection"]
    start = dt.fromisoformat(row["start_utc"])
    assert min(times) <= max(times) < start
    assert start == dt.fromisoformat(g["startTimeUTC"]) == dt.fromisoformat(p["start_date"])
    assert g["gameDate"] == p["game_date"] and str(g["id"]) == p["game_id"] == row["game_id"]
    assert g["gameState"] == "FUT" and g["gameScheduleState"] == "OK" and item["live"]["state"] == "pre"
    for side, i, j in (("away", 3, 1), ("home", 5, 2)):
        assert g[side+"Team"]["abbrev"] == card[i] == row[side] == p[side+"_team_abbr"]
        shown = D(row.get("momentum_p_"+side, row.get("p_"+side)))
        assert round(100*p[side+"_win_prob"], 1) == D(card[i+1]) == shown*100
        assert round(p[side+"_lambda"], 2) == D(card[j])
        if side+"_expected_goals" in row:
            assert D(row[side+"_expected_goals"]) == D(card[j])
    assert D(card[4])+D(card[6]) == 100
    return D(card[6])/100


def compare(p, display, stamp, role):
    assert dt.fromisoformat(p["as_of"]) <= dt.fromisoformat(stamp)
    assert p["missing_input_count"] == 0 and p["model_version"] == "nhl-poisson-v2.2"
    h, a = p["home_lambda"], p["away_lambda"]
    raw, pure = p["home_win_prob"], p["pure_home_win_prob"]
    assert abs(raw+p["away_win_prob"]-1) <= TOL and abs(p["model_total"]-h-a) <= TOL
    assert round(raw*100, 1) == display*100
    b, l = bounds(raw, display)
    mid = p["market_total"]
    return dict(role=role, day=p["game_date"], game_id=p["game_id"],
                away=p["away_team_abbr"], home=p["home_team_abbr"], version=p["model_version"],
                as_of=p["as_of"], received=stamp, market_home_status=classify(p),
                display_home=display, raw_home=raw, pure_home=pure,
                home_shift_pp=(raw-pure)*100, total_shift=p["model_total"]-p["pure_model_total"],
                total_midpoint_match="" if mid is None else int(
                    abs(p["model_total"]-(mid+p["pure_model_total"])/2) <= TOL),
                poisson_gap=f"{abs(benchmark(h,a)-raw):.4E}",
                rounding_pp=abs(display-raw)*100, max_brier_change=b, max_log_change=f"{l:.12f}")

def late_display(card, recorded):
    value = D(card[3])/100
    assert D(card[1])+D(card[3]) == 100 and abs(value-recorded) <= D("1e-16")
    return value


PUCK = [
    ("19_pregame", "21f00f8054a1652b4c5d10f2abf20cefd04986dd1ee6e5613eb33cdb5f31576b"),
    ("20_gameday", "7e9ac4de545ecee78227dc02be84d6d6af827189e7e7667072c1acdd8df224bc"),
    ("21_gameday", "a5c303a2f9f59d6401dc2279528ecbee6cda27517e1d4871c9f5ebd50fbd4509"),
    ("28_pregame", "ad146cf60726ca78779a0582c2f763d649c07a7786ab84013bf0fa2cbd8ac1e8"),
    ("29_pregame", "ba85aabb9246210764ef5865cc26c9329ac184e3a29d045d6adc05ae7cbdb2f8"),
]


def pair(primary):
    seen = set()
    for tag, sha in PUCK:
        path = HERE/f"puckcast_dec{tag}_ml.csv"
        data = checked(path.read_text(encoding="utf8").encode(), sha).decode()
        for row in csv.DictReader(io.StringIO(data)):
            key = row["game_id"]
            m = primary[key]
            assert key not in seen and m["role"] == "PREGAME" and m["day"].endswith(tag[:2])
            assert (row["away"], row["home"]) == (m["away"], m["home"])
            assert dt.fromisoformat(row["start_utc"]) == dt.fromisoformat(m["start_utc"])
            p = D(row["p_home"])
            assert 0 < p < 1 and abs(p+D(row["p_away"])-1) < D("1e-7")
            m["puckcast_home"] = p
            seen.add(key)
    assert seen == primary.keys()


def audit(root):
    if not __debug__:
        raise RuntimeError("requires assertions")
    output, sources, primary = [], [], {}
    for directory, name, receipt_sha, ledger_sha in SOURCES:
        folder = root/directory
        ledger = checked((HERE/name).read_text(encoding="utf8").encode(), ledger_sha).decode()
        receipt = folder/("receipts.json" if (folder/"receipts.json").exists() else "captures.json")
        meta = json.loads(checked(receipt.read_bytes(), receipt_sha).decode("utf-8-sig"))
        late = name == LATE
        if late:
            report = json.loads(ledger, parse_float=D)
            rows = report["rows"]
            for r, c in zip(meta, report["captures"], strict=True):
                assert r["received"] == c["received"] and r["file"] == c["file"]
            pub = next(c for c in report["captures"] if c["file"] == "momentum.html")
        else:
            rows = list(csv.DictReader(io.StringIO(ledger)))
            if isinstance(meta, list):
                nhl, pub = meta
            else:
                nhl, pub = meta["score.json"], meta["momentum.html"]
            official = json.loads(checked((folder/"score.json").read_bytes(), nhl["sha256"]))
            games = index(official["games"], lambda g: str(g["id"]))
            league_stamp = nhl.get("received", nhl.get("retrieved_utc"))
        stamp = pub.get("received", pub.get("retrieved_utc"))
        assert pub["url"] == "https://www.renenunez.dev/nhl/games"
        body = checked((folder/"momentum.html").read_bytes(), pub["sha256"])
        soup = BeautifulSoup(body, "html.parser")
        projections = index(predictions(soup), lambda i: i["projection"]["game_id"])
        assert projections.keys() == index(rows, lambda r: r["game_id"]).keys()
        if late:
            pattern = r"Pregame win probability ([A-Z]{3}) ([\d.]+)% ([A-Z]{3}) ([\d.]+)%"
            cards = index(re.findall(pattern, " ".join(soup.stripped_strings)), lambda c: (c[0], c[2]))
            assert len(cards) == len(rows)
        else:
            cards = index(re.findall(CARD, " ".join(soup.stripped_strings)), lambda c: (c[3], c[5]))
            assert projections.keys() == games.keys() and len(cards) == len(rows)
        sources.append(dict(directory=directory, ledger=Path(name).name, ledger_sha=ledger_sha,
                            receipt_sha=receipt_sha, received=stamp, page_sha=pub["sha256"],
                            schedule_received="" if late else league_stamp,
                            schedule_sha="" if late else nhl["sha256"]))
        for row in rows:
            key = row["game_id"]
            item = projections[key]
            p = item["projection"]
            if late:
                first = primary[key]
                assert first["day"] == p["game_date"] == "2026-12-21"
                assert first["display_home"] == row["early_home"]
                assert dt.fromisoformat(stamp) > dt.fromisoformat(p["start_date"])
                for side in ("away", "home"):
                    assert row[side] == p[side+"_team_abbr"] == first[side]
                display = late_display(cards[row["away"], row["home"]], row["final_page_home"])
            else:
                assert key not in primary
                display = verify_pregame(games[key], item, row, cards[row["away"], row["home"]],
                                         (dt.fromisoformat(stamp), dt.fromisoformat(league_stamp)))
            result = compare(p, display, stamp, "REVISION_ONLY" if late else "PREGAME")
            if not late:
                result["start_utc"] = row["start_utc"]
                primary[key] = result
            output.append(result)
    assert len(primary) == 41 and len(output) == 46
    pair(primary)
    return {"momentum_editions.csv": render(output), "momentum_sources.csv": render(sources)}


def render(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()
