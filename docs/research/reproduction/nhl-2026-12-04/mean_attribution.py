"""Account for the score changes of two existing research versions. No fitting on targets."""
from collections import defaultdict
from math import log
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import mean_ratio as m
import tie_offset as t
from count_forward import HERE, holm, local, records, table
from november_linkage import write_once

PLAN = "964f6b3f79123075b6a5380add4b8a5c9498e7263b09317cb0befc2320e37d8c"
ROWS = "89d8a228105e0ff642c24fbd72b81da787551f724094074773366a993e98298d"
QUOTES = "e0309bd3235b8631bedc0f9dc70a444f9dfd9ac2c388a3228ae5dd253797c757"
TESTS = "88762e46d5efae8e5d2106c5c1839da4fb7cb513f3543115c3a3b56cff1c5703"
METRICS = ("mse","count","over65","fixed_log")


def reproduce(root):
    local(HERE/"../../decisions/2026-12-29-nhl-mean-ratio-protocol.md",m.PLAN)
    local(HERE/"../../decisions/2026-12-29-nhl-tie-offset-protocol.md",t.PROTOCOL)
    fits,rows,parent = t.project(root)
    assert table(rows).encode()==local(HERE/"tie_offset_forecasts.csv",m.shape.FORECAST)
    archive = t.market_rows(root,parent)
    assert table(archive).encode()==local(HERE/"tie_offset_quotes.csv",m.shape.QUOTE)
    _,games,projected = m.compute(fits,rows,parent)
    quotes,_,_,_ = m.market(archive,projected)
    assert table(games).encode()==local(HERE/"mean_ratio_forecasts.csv",ROWS)
    assert table(quotes).encode()==local(HERE/"mean_ratio_quotes.csv",QUOTES)
    return games,quotes


def binary(over,prob):
    if not 0<prob<1:
        raise ValueError("Need an interior probability")
    return -log(prob if over else 1-prob)


def contribution(g,q):
    y = g["final"]
    err = g["offset_mean"]-y
    shift = g["ratio_mean"]-g["offset_mean"]
    d = dict(game_id=g["game_id"],year=g["year"],date=g["date"],week=g["week"],phase=g["phase"],
             selected=int(q is not None),actual=y,error=err,shift=shift,cross=2*err*shift,penalty=shift**2,
             mse=(err+shift)**2-err**2,count=log(g["offset_actual_mass"]/g["ratio_actual_mass"]),
             over65=(g["ratio_over65"]-(y>=7))**2-(g["offset_over65"]-(y>=7))**2,
             fixed_log=binary(y>=7,g["ratio_over65"])-binary(y>=7,g["offset_over65"]),
             line=None,result=None,three=None,conditional=None,vs_market=None)
    assert abs(d["mse"]-d["cross"]-d["penalty"])<1e-12
    if q is not None:
        assert int(g["game_id"])==q["game_id"] and q["issuance"]=="UNVERIFIED"
        assert all(g[k]==q[k] for k in ("year","date","week"))
        line = q["line"]
        side = "push" if y==line else "over" if y>line else "under"
        d.update(line=line,result=side,three=log(q["offset_"+side]/q["ratio_"+side]))
        if side!="push":
            loss = binary(y>line,q["ratio"])
            d.update(conditional=loss-binary(y>line,q["offset"]),vs_market=loss-binary(y>line,q["market"]))
            if line==6.5:
                assert abs(d["fixed_log"]-d["conditional"])<1e-12
    return d


def avg(rows,k):
    values = [r[k] for r in rows if r[k] is not None]
    return float(np.mean(values)) if values else None


def groups(rows):
    yield "all",rows
    for field in ("year","phase"):
        for key in sorted({r[field] for r in rows}):
            yield str(key),[r for r in rows if r[field]==key]


def decomposition(rows):
    summaries,bridge,prices = [],[],[]
    for group,all_games in groups(rows):
        selected = [r for r in all_games if r["selected"]]
        rest = [r for r in all_games if not r["selected"]]
        decisions = [r for r in selected if r["result"]!="push"]
        for label,sample in (("schedule",all_games),("selected",selected),("remaining",rest)):
            summaries.append(dict(group=group,population=label,n=len(sample),
                **{k:avg(sample,k) for k in ("actual","error","shift","cross","penalty")+METRICS}))
        if not decisions:
            continue
        a,b,c = [avg(v,"fixed_log") for v in (all_games,selected,decisions)]
        d = avg(decisions,"conditional")
        assert abs(a+(b-a)+(c-b)+(d-c)-d)<1e-14
        bridge.append(dict(group=group,n=len(all_games),selected=len(selected),decisive=len(decisions),
                           schedule_fixed=a,selection=b-a,selected_fixed=b,push_exclusion=c-b,
                           decisive_fixed=c,line_effect=d-c,posted=d,posted_vs_market=avg(decisions,"vs_market")))
        subsets = [("all",selected)]
        for k in ("result","line"):
            for val in sorted({r[k] for r in selected}):
                subsets.append((str(val),[r for r in selected if r[k]==val]))
        for label,subset in subsets:
            prices.append(dict(group=group,subset=label,n=len(subset),push=sum(r["result"]=="push" for r in subset),
                mean_three=avg(subset,"three"),contribution=sum(r["three"] for r in subset)/len(selected),
                fixed_log=avg(subset,"fixed_log"),conditional=avg(subset,"conditional"),
                vs_market=avg(subset,"vs_market")))
    return summaries,bridge,prices


def matching(rows,quotes):
    block = {}
    for q,b in zip(quotes,t.blocks(quotes),strict=True):
        assert block.setdefault(q["week"],b)==b
    weeks = defaultdict(list)
    for r in rows:
        weeks[r["week"]].append(r)
    out = []
    for week in sorted(block):
        group = weeks[week]
        sample = [r for r in group if r["selected"]]
        control = [r for r in group if not r["selected"]]
        assert sample
        item = dict(week=week,block=block[week],selected=len(sample),other=len(control))
        for k in METRICS:
            item[k+"_selected"] = avg(sample,k)
            item[k+"_other"] = avg(control,k)
            item[k] = item[k+"_selected"]-item[k+"_other"] if control else None
        out.append(item)
    return out


def contrasts(weeks):
    # Each group contributes its contrast weighted by its number of selected games.
    # Repetition here implements weights. Inference is only over linked calendar blocks.
    matched = [r for r in weeks if r["other"]]
    weights = [r["selected"] for r in matched]
    blocks = np.repeat([r["block"] for r in matched],weights)
    tests = []
    for k in METRICS:
        delta = np.repeat([r[k] for r in matched],weights)
        stats = t.test_pair(k,delta,blocks)
        stats.update(weeks=len(matched),other=sum(r["other"] for r in matched),
                     selected_delta=np.average([r[k+"_selected"] for r in matched],weights=weights),
                     other_delta=np.average([r[k+"_other"] for r in matched],weights=weights))
        assert abs(stats["mean"]-(stats["selected_delta"]-stats["other_delta"]))<1e-12
        tests.append(stats)
    adj = holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adj[r["pair"]] if r["p_raw"] is not None else None
    return tests


def sensitivity(rows,quotes):
    """Exploratory diagnostics after viewing the primary contrasts. No further tests."""
    clubs = {r["game_id"]:r for r in records(local(HERE/"historical_market_recovery_index.csv",t.SCHEDULE))}
    screen = {r["game_id"]:r for r in records(local(HERE/"count_forward_screen.csv",t.market.SCREEN))
              if r["year"] in ("2024","2025")}
    assert len(screen)==197
    teams = {}
    for r in rows:
        i = r["game_id"]
        g = clubs[i]
        assert g["date"]==r["date"] and r["selected"]==int(screen.get(i,{}).get("status")=="ELIGIBLE")
        teams[i] = {"UTA" if g[k]=="ARI" else g[k] for k in ("away_abbr","home_abbr")}
    archives = [r for r in rows if r["game_id"] in screen]
    selected = [r for r in rows if r["selected"]]
    days = {r["date"] for r in selected}
    summary = []
    for label,group in groups(rows):
        for name,subset in (("archived",[r for r in group if r["game_id"] in screen]),
                            ("timing_excluded",[r for r in group if not r["selected"] and r["game_id"] in screen]),
                            ("unarchived",[r for r in group if r["game_id"] not in screen])):
            summary.append(dict(group=label,population=name,n=len(subset),
                           **{k:avg(subset,k) for k in ("actual","error","shift")+METRICS}))
    assert len(archives)==197 and len(selected)==163
    def analyze(label,eligible,calendar):
        bucket = defaultdict(list)
        for r in eligible:
            bucket[r[calendar]].append(r)
        contrasts,weights,others = [],[],0
        for block in bucket.values():
            sample = [r for r in block if r["selected"]]
            control = [r for r in block if not r["selected"]]
            if not sample or not control:
                continue
            weights.append(len(sample))
            others += len(control)
            contrasts.append([avg(sample,k)-avg(control,k) for k in METRICS])
        assert weights
        return dict(check=label,unit=calendar,matched=len(weights),selected=sum(weights),other=others,
                    **dict(zip(METRICS,np.average(contrasts,axis=0,weights=weights),strict=True)))
    checks = [analyze("all",rows,"week"),analyze("same_day",rows,"date"),
              analyze("omit_timing_exclusions",[r for r in rows if r["selected"] or r["game_id"] not in screen],"week")]
    for year in (2024,2025):
        checks.append(analyze(str(year),[r for r in rows if r["year"]==year],"week"))
    for team in sorted(set.union(*teams.values())):
        checks.append(analyze("omit_"+team,[r for r in rows if team not in teams[r["game_id"]]],"week"))
    assert len({r["date"] for r in quotes})==len(days)
    return summary,checks


def date_breakdown(rows,weeks):
    """Descriptive identity. The whole-day reference includes the selected games."""
    day = defaultdict(list)
    controls = {r["week"]:r for r in weeks if r["other"]}
    for r in rows:
        if r["week"] in controls:
            day[r["date"]].append(r)
    out = []
    for date,population in sorted(day.items()):
        selected = [r for r in population if r["selected"]]
        if not selected:
            continue
        w, = {r["week"] for r in population}
        item = dict(date=date,week=w,selected=len(selected),schedule=len(population))
        for k in METRICS:
            ref = avg(population,k)
            item[k+"_within"] = avg(selected,k)-ref
            item[k+"_date"] = ref-controls[w][k+"_other"]
        out.append(item)
    return out


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-mean-attribution-protocol.md",PLAN)
    with threadpool_limits(limits=1):
        games,quotes = reproduce(root)
        by = {r["game_id"]:r for r in quotes}
        rows = [contribution(g,by.get(int(g["game_id"]))) for g in games]
        assert len(by)==sum(r["selected"] for r in rows)==163
        assert len(rows)==len({r["game_id"] for r in rows})==2798
        prior = records(local(HERE/"mean_ratio_tests.csv",TESTS))
        for p in prior:
            k = {"conditional_vs_offset":"conditional","conditional_vs_market":"vs_market"}.get(p["pair"],p["pair"])
            if k!="tie":
                assert abs(avg(rows,k)-float(p["mean"]))<1e-12
        schedule,bridge,prices = decomposition(rows)
        weeks = matching(rows,quotes)
        tests = contrasts(weeks)
        detail,checks = sensitivity(rows,quotes)
        dates = date_breakdown(rows,weeks)
        for r in tests:
            k = r["pair"]
            assert abs(np.average([d[k+"_within"]+d[k+"_date"] for d in dates],
                                  weights=[d["selected"] for d in dates])-r["mean"])<1e-12
        assert all(abs(checks[0][r["pair"]]-r["mean"])<1e-12 for r in tests)
    write_once("mean_attribution_dates",table(dates))
    write_once("mean_attribution_coverage",table(detail))
    write_once("mean_attribution_sensitivity",table(checks))
    for k,data in (("games",rows),("schedule",schedule),("bridge",bridge),("prices",prices),
                   ("weeks",weeks),("tests",tests)):
        write_once("mean_attribution_"+k,table(data))


if __name__=="__main__":
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs")
