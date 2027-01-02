"""Historical moneylines on December 19-21 only. No native holdout results."""
import csv
import json
import subprocess
from collections import Counter
from datetime import datetime as dt
from math import fsum, log
from statistics import mean

import publisher_by_date as publishers
from momentum_editions import HERE, checked, index, render
from publisher_ranks import pinned

PLAN = "f0beb3e69c4e75e81bb9c2b3a86346074ca77d39d1760302c716b7f3431b24c7"
REFERENCE = "508a402de541d4bc57eef0a324b33e72d678583ab36b0a844970f149740be461"
DEC19 = "66d9f2d40e5091ab741f5073bf648354b32c074e"
DEC20 = "d559a59a12e55652b5cc4fc986d52f79aea3f170"
FINAL = "c29c2563b7f4b2cdb5a54b85a9230a69d5c7210fa18149e968d5f3728b04cc3b"
DAY, WEEK = "Day-0 Champion", "Week 8 Structural"
VERSIONS = {DAY: "NHL-ML-DAY0-V1-2026-10-25", WEEK: "Legacy SegmentChampion (research)"}
SCORES = {DAY: (.248454, .689289), WEEK: (.258662, .713030),
          "PuckCast": (.246131, .684670), "MomentumNHL": (.237680, .667550)}
KEYS = ("brier", "daily_mean_squared", "within")


def archived(ref, name, sha):
    path = ref+":docs/research/results/"+name+".json"
    return json.loads(checked(subprocess.check_output(["git", "show", path], cwd=HERE), sha))


def ledger(name, digest):
    return list(csv.DictReader(pinned(name+".csv", digest).decode().splitlines()))


def home_probability(vector):
    win, push, loss = vector
    if push != 0 or abs(win+loss-1) > 1e-12 or not 0 < loss < 1:
        raise ValueError("Invalid away-event binary forecast")
    return loss


def prepare(root):
    pinned("../../decisions/2027-01-01-nhl-publisher-ranks.md", PLAN)
    pinned("../../decisions/2026-12-26-nhl-three-date-external-ml.md", REFERENCE)
    publishers.reports(root)
    mom, puck = [ledger(n, publishers.PINS[n+".csv"]) for n in ("momentum_editions", "puckcast_edition_audit")]
    games = {}
    for g in publishers.match(mom, puck):
        if g["day"] in ("2026-12-19", "2026-12-20", "2026-12-21"):
            games[g["game_id"]] = dict(day=g["day"], game_id=g["game_id"])
    for r in puck:
        if r["game_id"] in games and r["edition"] == "GAME_DAY":
            games[r["game_id"]].update(away=r["away"], home=r["home"], start=r["start_utc"],
                                       MomentumNHL=float(r["momentum_home"]), PuckCast=float(r["p_home"]))
    assert len(games) == 23
    missing = games.pop("2026020577")
    assert (missing["away"], missing["home"]) == ("OTT", "CHI")
    start = archived(DEC19, "2026-12-19-nhl-plan-a-expansion-input",
                     "364e6f4af3cc93b5b4b0ad77307df0582df4308fa241f3c6820e02e10d06deb2")
    early = archived(DEC19, "2026-12-19-nhl-plan-a-expansion",
                     "0b52ebcd3cae73cf026cc5231f1a25fb072cba66fbd1205c6fd434418de97580")
    last = archived(DEC19, "2026-12-20-nhl-plan-a-80",
                    "ae2fc84ea2a33f1994ca043c80b8702de2b970e4bf92c92f5bbceaf728db4c8c")
    finals = ledger("dec19_final_publisher_scores", "ae5ba23091064c02d29a96b0a2369e1d1db9950e257f16a33c38f9deaa72bb71")
    board = index(start["slate"], lambda x: x["game"])
    assert len(board) == 9
    for f in finals:
        g = games[f["game_id"]]
        s = board[f["away"]+" @ "+f["home"]]
        assert str(s["id"]) == g["game_id"] and s["start_utc"] == g["start"]
        assert dt.fromisoformat(last["start"]) < dt.fromisoformat(g["start"])
        assert (g["away"], g["home"]) == (f["away"], f["home"])
        g["observed"] = int(int(f["home_goals"]) > int(f["away_goals"]))
        model = {"momentum": "MomentumNHL", "puckcast": "PuckCast"}[f["publisher"]]
        assert abs((g[model]-g["observed"])**2-float(f["brier"])) < 1e-8
    for r in early["added_observations"]:
        if r["market"] != "ML":
            continue
        s = board[r["game"]]
        g = games[str(s["id"])]
        assert s["goals"] == [r["away_goals"], r["home_goals"]] and r["date"] == g["day"]
        assert int(r["home_goals"] > r["away_goals"]) == g["observed"] and r["model"] not in g
        g[r["model"]] = home_probability((r["p_win"], r["p_push"], r["p_loss"]))
    g = games[str(board["SJS @ VAN"]["id"])]
    assert g["game_id"] == "2026020575" and g["observed"] == 0
    for model, release in VERSIONS.items():
        r = last["appended"]["ML "+model]
        assert model not in g and r["version"] == release and r["outcome"] == 0
        g[model] = home_probability(r["p"])

    native = archived(DEC20, "2026-12-21-nhl-plan-a-dec20",
                      "e1891bb191b0b98efd0f436d1c586a571e53d1bb4b86b7b4524eda7d34d170e9")
    finals = ledger("dec20_official_finals", "961d5f890d944c5d4a2c63fce221d9dcb5f69ebc780b6cdaf59035bf3687959c")
    by_id = index(finals, lambda r: r["game_id"])
    for r in native["rows"]:
        if r["market"] != "ML":
            continue
        key = "202602"+r["game_number"]
        g, f = games[key], by_id[key]
        assert r["game"] == g["away"]+" @ "+g["home"] == f["away"]+" @ "+f["home"]
        assert dt.fromisoformat(native["source"]["preserved_utc"]) < dt.fromisoformat(g["start"])
        assert f["start_utc"] == g["start"] and r["release"] == VERSIONS[r["model"]]
        assert (r["away_goals"], r["home_goals"]) == (int(f["away_goals"]), int(f["home_goals"]))
        g["observed"] = int(r["home_goals"] > r["away_goals"])
        assert r["model"] not in g
        g[r["model"]] = home_probability(r["probabilities_win_push_loss"])
        assert abs(2*(g[r["model"]]-g["observed"])**2-r["brier_3way"]) < 1e-12

    native = json.loads(pinned("../../results/2026-12-21-nhl-native-first-pairs.json",
                               "111b1042cb74951109b93f6b0607e4971dd5e28f230804c64cf48616b25b7733"))
    final = json.loads(checked((root/"NHL_FINAL_20261222T054241Z/score.json").read_bytes(), FINAL))
    assert native["cutoff_exclusive"] == "2026-12-21" and len(final["games"]) == 5
    for f in final["games"]:
        g = games[str(f["id"])]
        assert f["gameState"] in ("OFF", "FINAL") and g["start"] == f["startTimeUTC"]
        assert all(g[k] == f[k+"Team"]["abbrev"] for k in ("away", "home"))
        g["observed"] = int(f["homeTeam"]["score"] > f["awayTeam"]["score"])
    for r in native["rows"]:
        if r["market"] == "ML":
            g = games[r["id"]]
            assert r["model"] not in g and r["release"] == VERSIONS[r["model"]]
            assert r["selection"] == g["away"] and r["scheduled_utc"] == g["start"]
            assert dt.fromisoformat(native["source"]["timestamp"]) < dt.fromisoformat(g["start"])
            g[r["model"]] = home_probability(r["win_push_loss"])
    scored = ledger("../../results/2026-12-22-nhl-full-slate-paired-loss",
                    "b9374e7a91833910d809c33010d1cdf608ba2b97ee78d950577ae4be1dbe056e")
    for r in scored:
        if r["market"] == "ML":
            g = games[r["game_id"]]
            assert g["observed"] == 1-int(r["observed"])
            assert abs(g[r["forecast"]]+float(r["p_away_event"])-1) < 1e-12
    return [games[k] for k in sorted(games)]


def components(errors):
    if not errors:
        raise ValueError("Empty group")
    mu = mean(errors)
    return dict(brier=mean(e*e for e in errors), daily_mean_squared=mu*mu,
                within=mean((e-mu)**2 for e in errors))


def compare(rows):
    base = rows[0]
    assert base["model"] == DAY
    for r in rows:
        for k in KEYS:
            r[k+"_vs_day0"] = r[k]-base[k]
        assert abs(r["brier"]-r["daily_mean_squared"]-r["within"]) < 1e-12
    return rows


def pool(daily, weight, omit=""):
    if weight not in ("game", "date") or (omit and not any(r["day"] == omit for r in daily)):
        raise ValueError("Invalid group")
    out = []
    for model in SCORES:
        keep = [r for r in daily if r["model"] == model and r["day"] != omit]
        weights = [d["games"] if weight == "game" else 1 for d in keep]
        row = dict(weight=weight, omitted=omit, model=model, games=sum(d["games"] for d in keep), dates=len(keep))
        for k in KEYS:
            row[k] = fsum(w*d[k] for d, w in zip(keep, weights))/sum(weights)
        out.append(row)
    return compare(out)


def reports(root):
    games = prepare(root)
    dates = sorted({g["day"] for g in games})
    assert Counter(g["day"] for g in games) == {"2026-12-19": 9, "2026-12-20": 8, "2026-12-21": 5}
    for model, target in SCORES.items():
        brier = mean((g[model]-g["observed"])**2 for g in games)
        loss = mean(-log(g[model] if g["observed"] else 1-g[model]) for g in games)
        assert (round(brier, 6), round(loss, 6)) == target
    daily, total, cuts = [], [], []
    for day in dates:
        group = [g for g in games if g["day"] == day]
        daily.extend(compare([dict(day=day, model=m, games=len(group),
                                   home_rate=mean(g["observed"] for g in group),
                                   mean_probability=mean(g[m] for g in group),
                                   **components([g[m]-g["observed"] for g in group])) for m in SCORES]))
    for weight in ("game", "date"):
        total.extend(pool(daily, weight))
        for day in dates:
            cuts.extend(pool(daily, weight, day))
    return {"historical_brier": render(total), "historical_brier_days": render(daily),
            "historical_brier_cuts": render(cuts)}
