"""PL V1 matched sample decomposition. Historical checks only. No new forecast or selection rule."""
from collections import Counter, defaultdict
from datetime import datetime
from math import fsum, isclose
from pathlib import Path
import sys

import pl_v1_validation as pv
from slate_composition import HERE, local, records, csv_report, write_once

PLAN = "90070cf5df8b8f0c729efc0294c20b23ac87dfdb606b9d7631079096ecc93271"
PINS = {
    "metrics":"cfc5f3057904798a0d2b79a3d90533eab0ec6aedfa1c3541d8d2dee49b270371",
    "tests":"2f39a545375312d7e170107e9d3ad8c09f859a5f377d0a99c77ae1ab9b53e8dc",
    "weeks":"a8fc968adaf9cdb739e93dbf7a391eed06e8c51466921ef2f7ddc71b7f76c5cf",
    "responses":"890eb33b4967b8ceb39a54e78a3fcfd5c60dc5236fbbe000bce425790535b6ad",
}
MODELS = pv.MODELS + ("market",)


def prior(home):
    local(HERE/"../../decisions/2026-12-29-nhl-pl-v1-timing-protocol.md",PLAN)
    rows = pv.prepare(home)
    results = pv.evaluate(rows)
    for k,pin in PINS.items():
        assert csv_report(results[k]).encode()==local(HERE/("pl_v1_validation_"+k+".csv"),pin)
    return [r for r in rows if r["response"]], results


def recent(seconds):
    assert int(seconds)>0
    return int(seconds)<=86400


def qualify(c,s):
    assert s["edition"]=="selected" and c["game_id"]==s["game_id"]
    if c["capture"]>=s["capture"]:
        return "NOT_EARLIER"
    if c["event"]!=s["event"]:
        return "EVENT_CHANGED"
    if c["home_handicap"]!="-1.5":
        return "LINE_CHANGED"
    if c["input_screen"]!="1":
        return "INPUT_CLOCK"
    return "ELIGIBLE"


def choose(candidates,s):
    reasons = [qualify(c,s) for c in candidates]
    eligible = [(c["capture"],i) for i,c in enumerate(candidates) if reasons[i]=="ELIGIBLE"]
    if not eligible:
        return reasons,None
    first,index = min(eligible)
    tied = sum(t==first for t,i in eligible)>1
    for t,i in eligible:
        reasons[i] = "LATER_ELIGIBLE" if t!=first else ("AMBIGUOUS" if tied else "EARLIEST")
    return reasons, None if tied else index


def receipt(c,board,p,source):
    assert (c["game_id"],c["capture"],c["event"],c["response_sha256"])==(
        board["game_id"],board["capture_utc"],board["event_id"],board["response_sha256"])
    assert (source["capture_utc"],source["response_sha256"])==(c["capture"],c["response_sha256"])
    assert source["original_url"].startswith("https://www.bovada.lv/") and source["archive_url"]
    t = pv.v.pb.ar.summer.alt.utc(c["capture"])
    assert t<datetime.fromisoformat(source["request_utc"])<=datetime.fromisoformat(source["retrieved_utc"])
    assert t.timestamp()*1000<int(c["book_start_ms"])
    assert t<datetime.fromisoformat(board["cutoff_utc"])<=datetime.fromisoformat(board["scheduled_utc"])
    assert int(c["lead_seconds"])==int((datetime.fromisoformat(board["scheduled_utc"])-t).total_seconds())>0
    assert c["input_screen"]==board["common_clock"] and board["edition"]==c["edition"]
    assert c["verified_issuance"]=="0" and c["replay"]=="BLOCKED"
    assert p["market"]=="PL" and p["market_id"]==c["market"] and p["market_id"]
    assert (p["side"],p["other"])==("H","A")
    assert p["handicap"]==c["home_handicap"] and float(p["other_handicap"])==-float(c["home_handicap"])
    for k,suffix in (("price_id","price_id"),("outcome_id","outcome")):
        assert p[k] and p["other_"+k] and p[k]!=p["other_"+k]
        assert (p[k],p["other_"+k])==(c["home_"+suffix],c["away_"+suffix])
    a,b = [pv.sc.implied(p[k]) for k in ("american","other_american")]
    return pv.probability(a/(a+b))


def link(rows,root):
    # The source verifier reopens response bytes and checks both prices and teams.
    boards = pv.v.pb.original_pairs(root)
    sources = {(s["capture_utc"],s["response_sha256"]):s for s in pv.v.pb.ar.pinned("summer_coupons_sources")}
    caps = defaultdict(list)
    for c in records(local(HERE/"pl_v1_captures.csv",pv.CAPTURES)):
        caps[c["game_id"]].append(c)
    ledger,matched = [],[]
    for r in rows:
        gid = r["game_id"]
        part = caps[gid]
        inputs = boards[gid,"PL"]
        refs = {(b["capture_utc"],b["response_sha256"],b["event_id"]):(b,p) for b,p in inputs}
        assert len(part)==len(refs)==len(inputs)
        selected, = [c for c in part if c["edition"]=="selected"]
        assert selected["home_handicap"]=="-1.5" and selected["input_screen"]=="1"
        assert (selected["capture"],selected["response_sha256"],int(selected["lead_seconds"]))==(
            r["capture"],r["response"],r["lead_seconds"])
        alt = [c for c in part if c!=selected]
        reasons,idx = choose(alt,selected)
        for c,state in zip([selected]+alt,["SELECTED"]+reasons,strict=True):
            key = c["capture"],c["response_sha256"]
            b,p = refs.pop((*key,c["event"]))
            assert b["date"]==r["date"] and c["week"]==r["week"]
            prob = receipt(c,b,p,sources[key])
            ledger.append(dict(**c,comparison=state,home_price=p["american"],away_price=p["other_american"],
                               within_24h=int(recent(c["lead_seconds"])),home_no_vig=prob))
            if state=="SELECTED":
                assert prob==r["market"]
            if state=="EARLIEST":
                assert int(c["lead_seconds"])>r["lead_seconds"]
                matched.append(dict(r,early_market=prob,early_response=c["response_sha256"],
                                    early_capture=c["capture"],early_lead=int(c["lead_seconds"])))
        assert not refs and (idx is None)==("EARLIEST" not in reasons)
    assert len({r["game_id"] for r in matched})==len(matched)
    return ledger,matched

def blocks(rows,paired=False):
    weeks = Counter(r["week"] for r in rows)
    receipts = defaultdict(list)
    for r in rows:
        for prefix in (("","early_") if paired else ("",)):
            receipts[r[prefix+"capture"],r[prefix+"response"]].append(r["week"])
    components = {w:{w} for w in weeks}
    for group in receipts.values():
        linked = set().union(*(components[w] for w in group))
        for w in linked:
            components[w] = linked
    return dict(weeks=len(weeks),largest_week=max(weeks.values()),responses=len(receipts),
                shared=sum(len(g)>1 for g in receipts.values()),largest_response=max(map(len,receipts.values())),
                linked_responses=sum(len(set(g))>1 for g in receipts.values()),
                week_blocks=len({frozenset(c) for c in components.values()}))


def summary(part,label,total,paired=False):
    assert part and len(part)==len({r["game_id"] for r in part})<=total
    assert len({r["year"] for r in part})==1 and all(r["phase"] in ("R","P") for r in part)
    head = dict(year=part[0]["year"],sample=label,games=len(part),regular=sum(r["phase"]=="R" for r in part),
                playoff=sum(r["phase"]=="P" for r in part),covers=sum(r["observed"] for r in part),
                **blocks(part,paired))
    metrics = {m:pv.scores(part,m)[0] for m in MODELS}
    result = []
    for model,x in metrics.items():
        gap = x["log_loss"]-metrics["market"]["log_loss"]
        result.append(dict(**head,**x,vs_market=gap,weight=len(part)/total,contribution=gap*len(part)/total))
    return result


def split(rows):
    assert rows and len(rows)==len({r["game_id"] for r in rows})
    result = []
    for label,flag in (("within_24h",True),("over_24h",False)):
        part = [r for r in rows if recent(r["lead_seconds"])==flag]
        if part:
            result.extend(summary(part,label,len(rows)))
    for x in summary(rows,"all",len(rows)):
        parts = [z for z in result if z["model"]==x["model"]]
        assert isclose(fsum(z["contribution"] for z in parts),x["vs_market"],abs_tol=1e-14)
    return result


def repeated(part):
    if not part:
        return []
    assert all(0<r["lead_seconds"]<r["early_lead"] for r in part)
    early = [dict(r,market=r["early_market"]) for r in part]
    both = sum(recent(r["early_lead"]) and recent(r["lead_seconds"]) for r in part)
    change = [r["market"]-r["early_market"] for r in part]
    meta = dict(both_24h=both,only_selected_24h=sum(recent(r["lead_seconds"]) for r in part)-both,
                unchanged=sum(d==0 for d in change),higher=sum(d>0 for d in change),
                lower=sum(d<0 for d in change),mean_abs_move=pv.mean(list(map(abs,change))))
    result = []
    for label,rows in (("earliest",early),("selected",part)):
        result.extend(dict(**x,**meta) for x in summary(rows,label,len(rows),True))
    return result


def run(home):
    if not __debug__:
        raise RuntimeError("Require assertions")
    rows,original = prior(home)
    ledger,paired = link(rows,home/"Documents/ChatGPT/Gambling/outputs")
    composition,comparisons,counts = [],[],[]
    for year,n,k in ((2024,41,40),(2025,54,46)):
        part = [r for r in rows if r["year"]==year]
        assert len(part)==n and sum(recent(r["lead_seconds"]) for r in part)==k
        pieces = split(part)
        composition.extend(pieces)
        scores = {x["model"]:x for x in original["metrics"] if x["year"]==year and x["cohort"]=="matched"}
        for model in pv.MODELS:
            delta = fsum(z["contribution"] for z in pieces if z["model"]==model)
            assert isclose(delta,scores[model]["log_loss"]-scores["market"]["log_loss"],abs_tol=1e-14)
            if year==2025 and model!="Anchor":
                test, = [x for x in original["tests"] if x["model"]==model and x["cohort"]=="matched"]
                assert isclose(delta,test["delta"],abs_tol=1e-14)
        multi = [r for r in paired if r["year"]==year]
        comparisons.extend(repeated(multi))
        other = [c for c in ledger if c["season"]==str(year-1)+"-"+str(year)[-2:] and c["comparison"]!="SELECTED"]
        freq = Counter(c["comparison"] for c in other)
        assert freq["EARLIEST"]==len(multi)
        counts.append(dict(year=year,games=n,no_other=n-len({c["game_id"] for c in other}),other_receipts=len(other),
                           paired=len(multi),status="DESCRIPTIVE" if multi else "NO_ELIGIBLE_PAIR",
                           **{k:freq[k] for k in ("NOT_EARLIER","EVENT_CHANGED","LINE_CHANGED","INPUT_CLOCK",
                                                  "LATER_ELIGIBLE","AMBIGUOUS","EARLIEST")}))
    return dict(composition=composition,counts=counts,ledger=ledger,paired=comparisons)


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        if not rows:
            print(name,"NO_ELIGIBLE_PAIR")
            continue
        body = csv_report(rows)
        print(name,len(rows),pv.v.sha(body.encode()))
        if "--save" in sys.argv:
            write_once("pl_v1_timing_"+name,body)
