"""Historical common-clock comparison. No issuance, betting or promotion claims."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from hashlib import sha256
from statistics import mean
import math
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import count_recency_market as old
from count_forward import HERE, clustered, holm, local, records, table
from slate_receipt import utc

PINS = {
    "../../decisions/2026-12-29-nhl-complete-clock-totals-protocol.md":
    "0e4d9c9f70f963adaf52f104ef583b94095d357aa42f1359e2196f4ef773bfa5",
    "count_recency_market.py":"55a94a40bd558a62a947c67213e99e9aca84db5cf5c7a3f980e7bfaac33476cf",
    "slate_receipt_latest_sides.csv":"6361294f30be84509bcff0468980d8e3a3eb0aee65f264bb6844332e2919d087",
    "slate_receipt_clocks.csv":"fc78e64a85b8cca367d688bbf186a65153be74fe6877e90fd6735f88d23483be",
    "early_quotes_leads.csv":"9c03d6d7873326c341e3443497cdf3035fb0b2b3915f580ca49bf468668c220f",
    "slate_receipt_dates.csv":"11dcb09e19ba7fc2c0a68964a345bcbff1a7a6963ac7db3e03a8248b5ef049ff",
    "count_recency_clock.csv":old.CLOCK,
    "selected_market_provenance.csv":old.MARKETS,
}
PRIOR = {
    "predictions":"afc3baf44463d1278f387b71d2d4c9e805dff297dae571695fbb89c6a6fbffd9",
    "metrics":"dcdc0c35359bfb1c0744633fb059d07a58d9c7441afafc111caf6964844c8415",
    "bins":"2f82502e0b4748072ce8ff6d6caab1decdf2a45ad360e059b46e842baeebfd30",
    "pushes":"4dec1a03994918b15a9fd445be41e1d18ec3d04e4411bbb17bcaf6e9d53e20d2",
    "tests":"0c3aa98b4b8acdc91b91a16a45415f864716e109bf708138d1272704e244ea54",
}
MODELS = ("market",*old.MODELS)
SETS = ("scheduled24","reported24","unlimited")


def indexed(rows,*fields):
    result = {}
    for row in rows:
        k = tuple(row[f] for f in fields)
        if k in result:
            raise ValueError("Duplicate key")
        result[k] = row
    return result


def fair(a,b):
    def implied(s):
        x = 100 if s=="EVEN" else int(s)
        assert abs(x)>=100
        return 100/(100+x) if x>0 else -x/(100-x)
    left,right = implied(a),implied(b)
    return left/(left+right)


def verify_pair(reference,pair,clock):
    over,under = pair
    assert clock["capture_utc"]==over["capture_utc"] and clock["response_sha256"]==over["response_sha256"]
    assert clock["event_id"]==reference["event_id"] and clock["market_id"]==reference["market_id"]
    assert clock["game_id"]==reference["game_id"] and clock["date"]==reference["date"]
    assert clock["issuance"]=="UNVERIFIED" and clock["replay"]=="BLOCKED"
    for x,side,prefix in ((over,"O",""),(under,"U","other_")):
        assert x["market"]=="OU" and x["side"]==side
        for k in ("date","game_id","market_id"):
            assert x[k]==reference[k]
        for k in ("original_url","capture_utc","response_sha256","request_utc","retrieved_utc","first_start"):
            assert x[k]==over[k]
        assert x["book_event_id"]==reference["event_id"]
        assert x["prior_sha256"]==reference["response_sha256"] and x["prior_capture"]==reference["capture_utc"]
        assert float(x["line"])==float(reference["line"])
        for k in ("outcome_id","price_id","american"):
            assert x[k]==reference[prefix+k]
    assert over["price_id"]!=under["price_id"] and over["outcome_id"]!=under["outcome_id"]
    assert abs(fair(over["american"],under["american"])-reference["market"])<1e-12


def qualifies(lead,ready,rule):
    if rule not in SETS:
        raise ValueError("Unknown cutoff")
    return ready and min(lead)>0 and (rule=="unlimited" or lead[1 if rule=="reported24" else 0]<=86400)


def restore(root):
    data = {k:local(HERE/k,pin) for k,pin in PINS.items()}
    with threadpool_limits(limits=1):
        rows,totals = old.project(root)
        audit = dict(predictions=rows,**old.evaluate(rows,totals))
    for k,v in audit.items():
        assert table(v).encode()==local(HERE/("count_recency_market_"+k+".csv"),PRIOR[k])
    forecasts = indexed(rows,"game_id")
    assert len(forecasts)==163
    read = lambda k: records(data[k+".csv"])
    daily = indexed(read("slate_receipt_dates"),"date")
    ids = ("game_id","capture_utc","response_sha256")
    leads = indexed(read("early_quotes_leads"),*ids)
    clocks = indexed(read("count_recency_clock"),*ids)
    by_date = indexed(read("slate_receipt_clocks"),"date","capture_utc","response_sha256")
    pairs = indexed([r for r in read("slate_receipt_latest_sides") if r["market"]=="OU"],"game_id","side")
    original = [r for r in read("selected_market_provenance") if r["market"]=="OU"]
    assert len(original)==len(indexed(original,"game_id"))==218
    assert len(pairs)==336
    grouped = defaultdict(list)
    ledger,cohort = [],[]
    for b in original:
        gid,day = b["game_id"],b["date"]
        study = (gid,) in forecasts
        complete = b["population"]=="complete_date"
        assert complete==((gid,"O") in pairs)
        reason = "history_only" if gid.startswith("2022") else "failed_individual_clock" if not study else (
            "partial_date" if not complete else "pending")
        row = dict(game_id=gid,date=day,original_capture=b["capture_utc"],original_sha256=b["response_sha256"],
                   baseline=int(study),complete=int(complete),receipt="",receipt_sha256="",input_pass="",
                   last_scheduled="",last_reported="",**{name:reason for name in SETS})
        ledger.append(row)
        if not complete or reason=="history_only":
            continue
        over,under = pairs[gid,"O"],pairs[gid,"U"]
        cap,digest = over["capture_utc"],over["response_sha256"]
        assert daily[day,]["last_complete"]==cap and utc(cap)<datetime.fromisoformat(over["first_start"])
        clock = clocks[gid,cap,digest]
        timing = leads[gid,cap,digest]
        assert timing["date"]==day and min(int(timing[k]) for k in ("reported","scheduled","book","first_reported"))>0
        ready = all(clock[f]=="1" for f in ("parent_pass","prior_pass","pool_decay_pass"))
        assert ready==study and ready==(timing["common_clock"]=="1")
        row.update(receipt=cap,receipt_sha256=digest,input_pass=int(ready))
        if study:
            verify_pair(forecasts[gid,],(over,under),clock)
        grouped[day].append((row,timing))
    for day,members in sorted(grouped.items()):
        assert len(members)==int(daily[day,]["scheduled"])
        (stamp,h), = {(r["receipt"],r["receipt_sha256"]) for r,t in members}
        rec = by_date[day,stamp,h]
        ready = all(r["input_pass"] for r,t in members)
        lead = tuple(max(int(t[k]) for r,t in members) for k in ("scheduled","reported"))
        assert lead==(int(rec["last_scheduled"]),int(rec["last_reported"])) and ready==bool(int(rec["all_inputs"]))
        for r,t in members:
            r.update(last_scheduled=lead[0],last_reported=lead[1])
            for rule in SETS:
                if r[rule]=="pending":
                    r[rule] = "included" if qualifies(lead,ready,rule) else "age" if ready else "incomplete_inputs"
            if not ready:
                continue
            gid = r["game_id"]
            q = forecasts[gid,]
            assert q["year"] in (2024,2025) and q["role"]==("development" if q["year"]==2024 else "holdout_2025")
            dt = date.fromisoformat(day)
            assert q["week"]==str(dt-timedelta(days=dt.weekday()))
            outcome = int(totals[int(gid)])
            assert outcome==totals[int(gid)]
            cohort.append(dict(q,original_capture=q["capture_utc"],original_sha256=q["response_sha256"],
                capture_utc=stamp,response_sha256=h,goals=outcome,actual="P" if outcome==q["line"] else
                "O" if outcome>q["line"] else "U",scheduled_seconds=int(t["scheduled"]),
                reported_seconds=int(t["reported"]),issuance="UNVERIFIED",
                **{rule:int(r[rule]=="included") for rule in SETS}))
    assert all(r[k]!="pending" for r in ledger for k in SETS)
    return ledger,cohort

def groups(rows):
    # Collapse weeks connected by a shared archive response, including transitive links.
    active = {r["week"]:r["week"] for r in rows}
    by_source = defaultdict(set)
    for r in rows:
        if not r["response_sha256"]:
            raise ValueError("Missing source")
        by_source[r["response_sha256"]].add(r["week"])
    for weeks in by_source.values():
        labels = {active[w] for w in weeks}
        for w in active:
            if active[w] in labels:
                active[w] = min(labels)
    return active


def loss(row,model):
    if row["actual"]=="P":
        return None
    p = row[model]
    assert 0<p<1
    return -math.log(p) if row["actual"]=="O" else -math.log1p(-p)


def summary(rows,model):
    decided = [r for r in rows if r["actual"]!="P"]
    observed = sum(r["actual"]=="O" for r in decided)
    n = len(decided)
    assert n>0
    push = three = full = None
    if model!="market":
        push = sum(r[model+"_push"] for r in rows)
        three,full = [],[]
        for r in rows:
            p = [r[model+"_"+k] for k in ("over","under","push")]
            assert all(0<=x<=1 for x in p) and abs(sum(p)-1)<1e-12
            assert abs(p[0]/(p[0]+p[1])-r[model])<1e-12
            assert r["line"].is_integer() or p[2]==0
            i = "OUP".index(r["actual"])
            three.append(-math.log(p[i]) if p[i] else math.inf)
            full.append(sum((v-(i==k))**2 for k,v in enumerate(p)))
        three,full = mean(three),mean(full)
    forecast = mean(r[model] for r in decided)
    return dict(model=model,games=len(rows),dates=len({r["date"] for r in rows}),decisions=n,
                overs=observed,actual=observed/n,forecast=forecast,bias=forecast-observed/n,
                brier=mean((r[model]-(r["actual"]=="O"))**2 for r in decided),
                log_loss=mean(loss(r,model) for r in decided),pushes=len(rows)-n,
                predicted_pushes=push,three_loss=three,full_brier=full)


def evaluate(rows):
    totals,tests,blocks = [],[],[]
    for rule in SETS:
        part = [r for r in rows if r[rule]]
        labels = groups(part)
        for season in ("all",2024,2025):
            sub = [r for r in part if season=="all" or r["year"]==season]
            for model in MODELS:
                totals.append(dict(rule=rule,season=season,**summary(sub,model)))
        decided = [r for r in part if r["actual"]!="P"]
        units = [labels[r["week"]] for r in decided]
        assert len(decided)==len({r["game_id"] for r in decided})
        for model in old.MODELS:
            delta = np.array([loss(r,model)-loss(r,"market") for r in decided])
            stats = clustered(delta,units)
            cnt = len(set(units))
            tests.append(dict(rule=rule,model=model,decisions=len(decided),weeks=len({r["week"] for r in decided}),
                              groups=cnt,fragile=int(cnt<12),delta=delta.mean(),
                              low=stats.get("low"),high=stats.get("high"),omit_low=stats.get("omit_min"),
                              omit_high=stats.get("omit_max"),p_raw=stats.get("p_raw") if rule==SETS[0] else None,
                              holm=None))
            for unit in sorted(set(units)):
                mask = np.array(units)==unit
                blocks.append(dict(rule=rule,model=model,group=unit,
                                   weeks=" ".join(sorted(k for k,v in labels.items() if v==unit)),
                                   n=int(mask.sum()),delta=delta[mask].mean(),
                                   omitted=delta[~mask].mean() if cnt>1 else None))
    family = [r for r in tests if r["rule"]==SETS[0]]
    assert len(family)==4
    adj = holm({r["model"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in family})
    for r in family:
        if r["p_raw"] is not None:
            r["holm"] = adj[r["model"]]
    return dict(summary=totals,contrasts=tests,blocks=blocks)


def run(home):
    ledger,rows = restore(home/"Documents/ChatGPT/Gambling/outputs")
    assert len(rows)==126 and sum(r["scheduled24"] for r in rows)==117 and sum(r["reported24"] for r in rows)==116
    return dict(eligibility=ledger,games=rows,**evaluate(rows))


def emit(output):
    for label,rows in output.items():
        content = table(rows)
        p = HERE/("complete_clock_totals_"+label+".csv")
        if p.exists():
            assert p.read_text(encoding="utf8")==content
        else:
            with p.open("x",encoding="utf8",newline="") as stream:
                stream.write(content)
        print(p.name,sha256(content.encode()).hexdigest())


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    output = run(Path.home())
    for r in output["contrasts"]:
        print(*[round(v,7) if isinstance(v,float) else v for v in r.values()])
    if "--save" in sys.argv:
        emit(output)
