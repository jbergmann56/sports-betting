"""Historical NHL home margins inside and outside the fixed Bovada pair sample."""
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from zipfile import ZipFile
import sys

from kelly_contract_check import MASTER, MASTER_ZIP, outcome, pin
from kelly_margin import (CELLS, CONTRACTS, HERE, ROLES, local, matched, records,
                          summarize, table, vector, write_once)

PLAN = "1152c0090d49b1c648c5b5e733cbc3772d6eebb5095ce766be5750c2a1da19d5"
SEASON = "d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d"
SUMMARY = "33ffe591f11e9da66bff362ab70b1dfd0e98c896637e2cefeff576b91bfdbe2b"
WEEKS = "1e17913f72f8776933ddb04ec4bddddf5f0511737603f6b1887d3d27531dce01"
MODELS = ("anchor","prior","update")


def build(master, group, quotes):
    season = master["season_label"]
    assert master["validation_role"] == ROLES[season][0]
    gid, day = master["game_id"], master["date"]
    week = date.fromisoformat(day)
    monday = date.fromordinal(week.toordinal()-week.weekday()).isoformat()
    assert set(group) == {"ML","PL","OU"}
    scores = {}
    for market, row in group.items():
        assert (row["game_id"],row["date"],row["market"],row["week"]) == (gid,day,market,monday)
        assert int(row["year"]) == int(ROLES[season][1])+1
        scores[market] = outcome(market,int(master["home_goals"]),int(master["away_goals"]))
        assert scores[market] == int(row["observed"])
        if (gid,market) in quotes:
            q = quotes[gid,market]
            assert all(q[k] == row[k] for k in ("game_id","date","market","week","observed",*MODELS))
            assert (q["season"],q["role"],q["fit_through"]) == (season,*ROLES[season])
    paired = all((gid,k) in quotes for k in ("ML","PL"))
    return dict(game=gid,season=season,week=monday,cell=scores["ML"]+scores["PL"],paired=paired,
                **{k:vector(group["ML"].get(k),group["PL"].get(k)) for k in MODELS})


def sample(root):
    local(HERE/"../../decisions/2026-12-30-nhl-kelly-margin-results.md", PLAN)
    check = matched(root)
    archive = root/"NHL_RESEARCH_20261205_RECOVERED"/"NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    pin(archive.read_bytes(), MASTER_ZIP)
    with ZipFile(archive) as z:
        name, = [n for n in z.namelist() if n.endswith("NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv")]
        master = records(pin(z.read(name), MASTER))
    physical = {r["game_id"]:r for r in master if r["season_label"] in ROLES}
    groups = defaultdict(dict)
    for r in records(local(HERE/"anchor_season_games.csv", SEASON)):
        group = groups[r["game_id"]]
        assert r["market"] not in group
        group[r["market"]] = r
    quotes = {(r["game_id"],r["market"]):r for r in records(local(HERE/"anchor_market_pairs.csv",CONTRACTS))}
    assert len(quotes) == 326 and all(g in groups for g,k in quotes)
    assert physical.keys() == groups.keys() and len(groups) == 2798
    games = [build(physical[g], rows, quotes) for g,rows in groups.items()]
    assert Counter(g["season"] for g in games) == {"2023-24":1400,"2024-25":1398}
    paired = {g["game"]:g for g in games if g["paired"]}
    assert set(paired) == {g["game"] for g in check}
    assert all(paired[g["game"]][k] == g[k] for g in check for k in ("week","season","cell",*MODELS))
    return games


def compute(games):
    assert len(games) == len({r["game"] for r in games})
    assert all(g["season"] in ROLES and g["week"] and type(g["paired"]) is bool for g in games)
    summary, cuts = [], []
    for season in ROLES:
        full = [g for g in games if g["season"] == season]
        for label, flag in (("all",None),("paired",True),("remaining",False)):
            group = [g for g in full if flag is None or g["paired"] is flag]
            weeks = sorted({g["week"] for g in group})
            for model in MODELS:
                def stats(omit=""):
                    row = summarize(group,season,model,omit)
                    del row["impossible_independent"]
                    return dict(sample=label, **row)
                base = stats()
                omitted = [stats(w) for w in weeks]
                assert sum(base["games"]-r["games"] for r in omitted) == len(group)
                base["empty_cuts"] = sum(r["valid"] == 0 for r in omitted)
                for cell in CELLS:
                    field = cell+"_gap_pp"
                    values = [r[field] for r in omitted if r["valid"]]
                    base[field+"_min"] = min(values,default=None)
                    base[field+"_max"] = max(values,default=None)
                summary.append(base)
                cuts.extend(omitted)
    return summary, cuts


def parity(rows, reference):
    keys = ("season","source","omitted")
    index = {tuple(x[k] for k in keys):x for x in reference if x["source"] in MODELS}
    subset = [r for r in rows if r["sample"] == "paired"]
    assert len(index) == len(subset)
    for r in subset:
        ref = index.pop(tuple(r[k] for k in keys))
        assert all(str(v) == ref[k] for k,v in r.items() if k not in ("sample","empty_cuts"))
    assert not index


def reports(root):
    summary, cuts = compute(sample(root))
    parity(summary, records(local(HERE/"kelly_margin.csv", SUMMARY)))
    parity(cuts, records(local(HERE/"kelly_margin_weeks.csv", WEEKS)))
    return {"margin_coverage":table(summary),"margin_coverage_weeks":table(cuts)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--save")
    for name,body in reports(Path(sys.argv[1])).items():
        print(name,len(body.splitlines())-1)
        if len(sys.argv) == 3:
            write_once(name,body)
