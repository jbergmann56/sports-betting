"""Exact original Dec15 paper-side/quote/clock link audit; no returns."""
import csv,hashlib,json,math,sys
from collections import defaultdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def utc(s):
    x=datetime.fromisoformat(s.replace("Z","+00:00"))
    if x.utcoffset() is None:raise ValueError("missing timezone")
    return x.astimezone(timezone.utc)
def same(a,b):
    if a=="" or b=="":return a==b
    x,y=float(a),float(b)
    return math.isfinite(x) and math.isfinite(y) and abs(x-y)<=1e-10
def validate_pair(rows):
    if len(rows)!=2 or {r["side"] for r in rows}!={"Away","Home"}:raise ValueError("side coverage")
    a=next(r for r in rows if r["side"]=="Away");h=next(r for r in rows if r["side"]=="Home")
    if float(a["line"])!=-float(h["line"]):raise ValueError("opposite lines")
    pa,ph,pu,puh=map(float,(a["p_win"],h["p_win"],a["p_push"],h["p_push"]))
    if not all(math.isfinite(p) and 0<=p<=1 for p in (pa,ph,pu,puh)) or abs(pu-puh)>1e-10 or abs(pa+ph+pu-1)>1e-10:raise ValueError("probability pair")
def audit(origin,capture,current):
    receipt=json.loads((origin/"run_receipt.json").read_bytes())
    checked={}
    for name in ("all_model_rows.csv","features.csv","model_compatibility_schedule.csv"):
        b=(origin/name).read_bytes()
        if sha(b)!=receipt["files"][name]:raise ValueError("changed "+name)
        checked[name]=sha(b)
    latest=json.loads((current/"run_receipt.json").read_bytes())
    pbytes=(current/"paper_settlements.csv").read_bytes()
    if sha(pbytes)!=latest["files"]["paper_settlements.csv"]:raise ValueError("changed paper links")
    original=list(csv.DictReader((origin/"all_model_rows.csv").read_text(encoding="utf-8-sig").splitlines()))
    paper=list(csv.DictReader(pbytes.decode("utf-8-sig").splitlines()))
    if len(original)!=480 or len(paper)!=6:raise ValueError("cohort")
    lookup={}
    for r in original:
        key=(r["event_id"],r["model_version"],r["market"],r["side"])
        if key in lookup:raise ValueError("duplicate model-side")
        lookup[key]=r
    meta=json.loads((capture/"0001_NCAAFB_coupon_prematch.meta.json").read_bytes())
    body=(capture/meta["body_file"]).read_bytes()
    if sha(body)!=meta["body_sha256"]:raise ValueError("changed body")
    if receipt["quote_capture"]!=meta["run_id"]:raise ValueError("source run")
    if utc(meta["server_date_utc"])-timedelta(seconds=meta["cdn_age_seconds"])!=utc(meta["snapshot_as_of_utc"]):raise ValueError("cache clock")
    native={}
    for group in json.loads(body):
        for e in group["events"]:
            for dg in e["displayGroups"]:
                for m in dg["markets"]:
                    for o in m["outcomes"]:
                        if "price" in o:native[(str(e["id"]),str(m["id"]),str(o["id"]),str(o["price"]["id"]))]=(e,m,o)
    grouped=defaultdict(list);evidence=[]
    fields=("line","odds","p_win","p_push","ev","full_kelly","adjusted_kelly")
    for r in paper:
        if r["run"]!="postseason_research_20261215_v4":raise ValueError("origin identity")
        key=tuple(r[k] for k in ("event_id","model_version","market","side"));o=lookup[key]
        if r["quote_id"]!=o["price_id"] or r["quote_as_of_utc"]!=o["quote_as_of_utc"]:raise ValueError("quote mismatch")
        if any(not same(r[k],o[k]) for k in fields):raise ValueError("changed forecast values")
        if utc(r["score_utc"])!=utc(receipt["generated_utc"]):raise ValueError("forecast time")
        e,m,out=native[(o["event_id"],o["market_id"],o["outcome_id"],o["price_id"])]
        if m["key"]!="2W-HCAP" or m["period"]["description"]!="Game" or out["type"]!={"Away":"A","Home":"H"}[r["side"]]:raise ValueError("contract")
        if float(out["price"]["american"])!=float(r["odds"]) or float(out["price"]["handicap"])!=float(r["line"]):raise ValueError("native price")
        if e["live"]:raise ValueError("live")
        q,received,score,start=map(utc,(r["quote_as_of_utc"],meta["received_utc"],r["score_utc"],o["tip"]))
        if q!=utc(meta["snapshot_as_of_utc"]) or not q<=received<=score<start:raise ValueError("chronology")
        grouped[r["event_id"]].append(r)
        evidence.append(dict(event_id=r["event_id"],model=r["model_version"],side=r["side"],quote_id=r["quote_id"],line=r["line"],odds=r["odds"],quote_as_of=r["quote_as_of_utc"],forecast_generated=r["score_utc"],start_utc=o["tip"],matchup=o["matchup"]))
    if len(grouped)!=3:raise ValueError("physical coverage")
    for r in grouped.values():validate_pair(r)
    return dict(origin_receipt_sha256=sha((origin/"run_receipt.json").read_bytes()),verified_origin_files=checked,
                paper_sha256=sha(pbytes),body_sha256=sha(body),paper_rows=len(paper),physical_games=len(grouped),
                exact_forecast_value_matches=len(paper)*len(fields),evidence=evidence,
                feature_receipt=receipt["feature_receipt"],model_archive=receipt["model_archive_sha256"],
                new_performance_games=0,prospective_admissions=0,
                limitation="Original native clocks and linked forecasts reconcile. Feature receipt is retrospective; independent historical training availability remains unresolved. No paper returns or cash metrics evaluated.")
if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3])),indent=2,allow_nan=False))
