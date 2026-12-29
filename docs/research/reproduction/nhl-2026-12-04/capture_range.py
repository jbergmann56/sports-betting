"""Finite sensitivity set at complete historical totals. Research only."""
from collections import defaultdict
from datetime import datetime
from itertools import product
from pathlib import Path
from statistics import mean

from threadpoolctl import threadpool_limits

import whole_board as w
from whole_board import c, s, HERE, local, table, write_once

PLAN = "0d0ed19eb151fd06e0791d4e0afedefb96ec64aa3f3912d850d75259d0aca3f3"
COMPARE = "812a0c9707977cefaed2097423f9b86e38538f34540fb3d14845e22c216b6b49"
PRIMARY = "5fc9f6423d79683fe1200e9e7f0aa90bb6019af8ccdeed6a977ade8ec1acc2dd"


def reprice(q,prior,projected):
    cutoff,offset,ratio,y,_ = projected
    assert int(q["game_id"])==prior["game_id"] and q["date"]==prior["date"]
    assert q["role"]==prior["role"]=="holdout_2025"
    cap = s.utc(q["capture_utc"])
    assert cutoff.isoformat()==prior["cutoff"]
    assert cutoff<cap<s.utc(prior["capture"]) and cap<datetime.fromisoformat(q["cutoff_utc"])
    assert q["forecast_issuance"]==prior["issuance"]=="UNVERIFIED" and q["replay"]=="BLOCKED"
    assert q["market"]=="OU" and y==prior["total"]
    line = float(w.terms(q)[0])
    lead = int((s.utc(prior["capture"])-cap).total_seconds())+prior["seconds"]
    row = dict(prior,capture=q["capture_utc"],response=q["response_sha256"],seconds=lead,
               event=q["event_id"],market_id=q["market_id"],over_id=q["price_id"],under_id=q["other_price_id"],
               line=line,market=float(w.fair(q)),outcome="over" if y>line else "push" if y==line else "under")
    for k,dist in (("offset",offset),("ratio",ratio)):
        for suffix,value in zip(("_over","_under","_push",""),c.t.market.sides(dist,line),strict=True):
            row[k+suffix] = value
            if line==prior["line"]:
                assert abs(value-prior[k+suffix])<1e-12
    return row


def choices(rows):
    groups = defaultdict(lambda:defaultdict(dict))
    for r in rows:
        games = groups[r["date"]][r["capture"],r["response"]]
        if r["game_id"] in games:
            raise ValueError("Duplicate physical game")
        games[r["game_id"]] = r
    dates = sorted(groups)
    menus = []
    for d in dates:
        menu = sorted(groups[d])
        if len({k[0] for k in menu})!=len(menu):
            raise ValueError("Ambiguous response")
        keys = [games.keys() for games in groups[d].values()]
        if any(group!=keys[0] for group in keys):
            raise ValueError("Incomplete date")
        menus.append(menu)
    for combination in product(*menus):
        stamps = [k[0] for k in combination]
        config = dict(earliest=int(all(a==b[0] for a,b in zip(combination,menus,strict=True))),
                      latest=int(all(a==b[-1] for a,b in zip(combination,menus,strict=True))),
                      ordered=int(stamps==sorted(stamps)))
        sample = []
        for d,k in zip(dates,combination,strict=True):
            if len(groups[d])>1:
                config["capture_"+d] = k[0]
            sample.extend(groups[d][k].values())
        if len({r["game_id"] for r in sample})!=len(sample):
            raise ValueError("Duplicate across dates")
        yield config,sample


def score(rows):
    decisive = [r for r in rows if r["outcome"]!="push"]
    out = dict(games=len(rows),decisions=len(decisive),pushes=len(rows)-len(decisive),
               dates=len({r["date"] for r in rows}),blocks=len(set(c.t.blocks(rows))))
    for k in ("market","offset","ratio"):
        daily = defaultdict(list)
        for r in decisive:
            daily[r["date"]].append(c.loss(r,k))
        out[k] = mean(x for group in daily.values() for x in group)
        out["daily_"+k] = mean(mean(v) for v in daily.values())
        if k!="market":
            out["three_"+k] = mean(c.loss(r,k,True) for r in rows)
            out[k+"_vs_market"] = out[k]-out["market"]
            out["daily_"+k+"_vs_market"] = out["daily_"+k]-out["daily_market"]
    out["three_ratio_vs_offset"] = out["three_ratio"]-out["three_offset"]
    return out


def fixed_lines(sample,prior):
    return [r if r["line"]==prior[r["game_id"]]["line"] else prior[r["game_id"]] for r in sample]


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-capture-range-protocol.md",PLAN)
    comparisons,_,_ = w.reports(root)
    assert table(comparisons).encode()==local(HERE/"whole_board_comparisons.csv",COMPARE)
    pairs = c.records(local(HERE/"complete_lines_pairs.csv",w.PAIRS))
    for p in pairs:
        p["seconds_to_first"] = int(p["seconds_to_first"])
    with threadpool_limits(limits=1):
        projected,quotes = c.models(root)
        primary = c.connect(pairs,projected,quotes)
    assert table(primary).encode()==local(HERE/"complete_lines_forecasts.csv",PRIMARY)
    prior = {r["game_id"]:r for r in primary}
    raw = {s.key(q):q for q in s.ed.read("edition_market_pairs") if q["market"]=="OU"}
    alternatives = []
    for r in comparisons:
        if not r["eligible"] or r["market"]!="OU":
            continue
        i = int(r["game_id"])
        q = raw[r["game_id"],r["early_capture_utc"],r["early_response_sha256"]]
        assert r["last_response_sha256"]==prior[i]["response"] and r["last_capture_utc"]==prior[i]["capture"]
        alternatives.append(reprice(q,prior[i],projected[i]))
    affected = {q["game_id"] for q in alternatives}
    assert len(alternatives)==21 and len(affected)==9
    baseline = score(primary)
    results = []
    for config,sample in choices(primary+alternatives):
        assert {q["game_id"] for q in sample}==prior.keys()
        rec = score(sample)
        if config["latest"]:
            assert rec==baseline
        hybrid = fixed_lines(sample,prior)
        check = score(hybrid)
        assert check["offset"]==baseline["offset"] and check["ratio"]==baseline["ratio"]
        results.append(dict(**config,**rec,changed_line=sum(a is not b for a,b in zip(hybrid,sample,strict=True)),
            price_only_market=check["market"],price_only_offset_vs_market=check["offset_vs_market"],
            price_only_ratio_vs_market=check["ratio_vs_market"]))
    assert len(results)==36 and sum(r["latest"] for r in results)==sum(r["earliest"] for r in results)==1
    keep = [r for r in primary if r["game_id"] not in affected]
    assert len(keep)==117
    return alternatives,results,[score(keep)]


if __name__=="__main__":
    for k,data in zip(("alternatives","scenarios","fixed"),reports(Path.home()/"Documents/ChatGPT/Gambling/outputs"),strict=True):
        write_once("capture_range_"+k,table(data))
