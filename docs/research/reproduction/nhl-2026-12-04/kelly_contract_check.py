"""Rebuild matched historical contracts and validate the fixed same-game sample."""
from collections import Counter, defaultdict
from datetime import datetime as dt, timezone
from pathlib import Path
import sys
from zipfile import ZipFile

from count_forward import HERE, local, records, table
from november_linkage import pin, write_once

PLAN = "2d1a0c06d7f21fcd616ef57e0a98982178104304ee31bdcacdf68d62884f8d1b"
PACKAGE = "cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96"
MASTER_ZIP = "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
MASTER = "17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8"
CONTRACTS = "79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419"
INVENTORY = "5c93149e0f114fc4b822c272d867273b00e0131530e47a53c02baa865f14b1eb"
KEYS = ("game_id","date","week","season","role","fit_through","away","home","start_utc",
        "capture_utc","response_sha256","event_id")
TERMS = {"ML": ("H","A","",""), "PL": ("H","A","-1.5","1.5"), "OU": ("O","U","6.5","6.5")}
ROLES = {"2023-24": ("development","2023"), "2024-25": ("holdout_2025","2024")}


def outcome(market, home, away):
    assert min(home, away) >= 0 and home != away
    return int({"ML": home > away, "PL": home-away >= 2, "OU": home+away >= 7}[market])


def check_game(group, master):
    row = group[0]
    assert all(row[k] for k in KEYS)
    assert all(x[k] == row[k] for x in group for k in KEYS)
    for left, right in (("game_id","game_id"),("date","date"),("start_utc","start_time_utc"),
                        ("season","season_label"),("away","away_abbr"),("home","home_abbr"),
                        ("role","validation_role")):
        assert row[left] == master[right]
    assert (row["role"],row["fit_through"]) == ROLES[row["season"]]
    stamp = dt.strptime(row["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    ids, scores = {}, {}
    for x in group:
        market = x["market"]
        assert market in TERMS and market not in ids
        assert tuple(x[k] for k in ("side","other","handicap","other_handicap")) == TERMS[market]
        assert stamp < dt.fromisoformat(x["cutoff_utc"]) <= dt.fromisoformat(x["start_utc"])
        assert stamp.timestamp()*1000 < int(x["book_start_ms"])
        assert x["forecast_issuance"] == "UNVERIFIED" and x["replay"] == "BLOCKED"
        assert x["market_id"] and x["market_id"] not in ids.values()
        for key in ("price_id","outcome_id"):
            assert x[key] and x["other_"+key] and x[key] != x["other_"+key]
        ids[market] = x["market_id"]
        scores[market] = outcome(market, int(master["home_goals"]), int(master["away_goals"]))
        assert scores[market] == int(x["observed"])
    if "ML" in scores and "PL" in scores:
        assert scores["PL"] <= scores["ML"]
    entry = {k:row[k] for k in KEYS}
    entry.update(market_count=len(group), **{k:ids.get(k,"") for k in TERMS},
                 status="MULTI_MARKET" if len(group)>1 else "SINGLE_MARKET")
    return entry, scores


def verified(root, package=None):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-30-nhl-kelly-dependence-protocol.md", PLAN)
    saved = local(HERE/"anchor_market_pairs.csv", CONTRACTS)
    if package is not None:
        import anchor_market
        pin(package.read_bytes(), PACKAGE)
        with anchor_market.threadpool_limits(limits=1):
            rebuilt = anchor_market.join(*anchor_market.evidence(package, root))
        assert table(rebuilt).encode() == saved
    archive = root/"NHL_RESEARCH_20261205_RECOVERED"/"NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    pin(archive.read_bytes(), MASTER_ZIP)
    with ZipFile(archive) as z:
        name, = [n for n in z.namelist() if n.endswith("NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv")]
        master = records(pin(z.read(name), MASTER))
    index = {r["game_id"]:r for r in master}
    assert len(master) == len(index) == 6551
    groups = defaultdict(list)
    for x in records(saved):
        groups[x["game_id"]].append(x)
    games = [check_game(group, index[gid]) for gid, group in
             sorted(groups.items(), key=lambda item:(item[1][0]["date"], item[0]))]
    assert table([r for r,_ in games]).encode() == local(HERE/"kelly_dependence_inventory.csv", INVENTORY)
    assert len(games) == 174 and sum(len(scores) for _,scores in games) == 326
    return games


def coverage(games):
    result = []
    for season in ROLES:
        for market in TERMS:
            sample = [(r,s) for r,s in games if r["season"] == season and market in s]
            sizes = Counter(len(s) for _,s in sample)
            result.append(dict(season=season,role=ROLES[season][0],market=market,
                               side=TERMS[market][0],handicap=TERMS[market][2],
                               verified=len(sample),single=sizes[1],two=sizes[2],three=sizes[3],
                               multi_market_weeks=len({r["week"] for r,s in sample if len(s)>1}),
                               responses=len({r["response_sha256"] for r,s in sample}),
                               market_ids=len({r[market] for r,s in sample})))
    return result


if __name__ == "__main__":
    output = table(coverage(verified(Path(sys.argv[1]),Path(sys.argv[2]))))
    print(output)
    if "--save" in sys.argv:
        write_once("kelly_contract_coverage",output)
