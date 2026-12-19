"""Read-only provenance/coverage audit of the recovered 2026 research snapshot."""
import csv,hashlib,json,math,sys
from collections import Counter
from datetime import datetime,timedelta,timezone
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def utc(s):return datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(timezone.utc)
def american(s):
    value=100.0 if str(s).upper()=="EVEN" else float(s)
    if not math.isfinite(value) or abs(value)<100:raise ValueError("price")
    return value
def vector(r):
    p=[float(r[k]) for k in ("p_win","p_push","p_loss")]
    if not all(math.isfinite(x) and 0<=x<=1 for x in p) or abs(sum(p)-1)>1e-9:raise ValueError("vector")
    return p
def audit(root,capture):
    receipt=json.loads((root/"run_receipt.json").read_bytes())
    verified={}
    for p in sorted(root.iterdir()):
        if p.name in receipt["files"]:
            digest=sha(p.read_bytes())
            if digest!=receipt["files"][p.name]:raise ValueError("changed "+p.name)
            verified[p.name]=digest
    rows=list(csv.DictReader((root/"all.csv").read_text(encoding="utf-8-sig").splitlines()))
    meta=json.loads((capture/"0001_NCAAFB_coupon_prematch.meta.json").read_bytes())
    body=(capture/meta["body_file"]).read_bytes()
    if sha(body)!=meta["body_sha256"] or len(body)!=meta["body_bytes"]:raise ValueError("raw response")
    if sha((capture/"quotes.csv").read_bytes())!=receipt["quotes_sha256"]:raise ValueError("quotes")
    if receipt["capture"]!=meta["run_id"]:raise ValueError("capture identity")
    if utc(meta["server_date_utc"])-timedelta(seconds=meta["cdn_age_seconds"])!=utc(meta["snapshot_as_of_utc"]):
        raise ValueError("cache clock")
    native={}
    for group in json.loads(body):
        for e in group["events"]:
            for dg in e["displayGroups"]:
                for m in dg["markets"]:
                    for out in m["outcomes"]:
                        price=out.get("price")
                        if price:
                            key=(str(e["id"]),str(m["id"]),str(out["id"]),str(price["id"]))
                            if key in native:raise ValueError("duplicate native quote")
                            native[key]=(e,m,out,price)
    supported=[];offered=0;unavailable=0
    def same_number(a,b):return (a=="" and b in ("",None)) or (a!="" and b not in ("",None) and abs(float(a)-float(b))<1e-10)
    for r in rows:
        if r["production"]!="NO":raise ValueError("production boundary")
        if r["quote_status"]=="OFFERED_PREGAME":
            key=tuple(r[k] for k in ("event_id","market_id","outcome_id","quote_id"))
            e,m,o,p=native[key];offered+=1
            if american(r["odds"])!=american(p["american"]) or not same_number(r["line"],p.get("handicap")):
                raise ValueError("price/line conflict")
            if e["live"] or r["source_attempt_id"]!=meta["attempt_id"]:raise ValueError("source")
            expected_market={"2W-HCAP":"Spread","2W-12":"Moneyline","2W-OU":"Total"}.get(m["key"])
            expected_side={"A":"Away","H":"Home","O":"Over","U":"Under"}.get(o["type"])
            if r["market"]!=expected_market or r["side"]!=expected_side or m["period"]["description"]!="Game":raise ValueError("market/side")
            if utc(r["quote_as_of_utc"])!=utc(meta["snapshot_as_of_utc"]) or utc(r["received_utc"])!=utc(meta["received_utc"]):raise ValueError("observation clock")
        else:unavailable+=1
        if not r["p_win"]:continue
        v=vector(r)
        if r["numeric_score_status"]!="SCORED_EV" or r["matchup_status"]!="CONFIRMED":raise ValueError("unsupported estimate")
        q,received,score,start=map(utc,(r["quote_as_of_utc"],r["received_utc"],r["score_utc"],r["start_utc"]))
        if not q<=received<=score<start:raise ValueError("not pregame by recorded clocks")
        if start!=utc(r["espn_start"]):raise ValueError("event start conflict")
        supported.append(dict(event_id=r["event_id"],espn_id=r["espn_id"],model=r["model_version"],
                              market=r["market"],side=r["side"],line=r["line"],p_win=v[0],p_push=v[1],p_loss=v[2],
                              quote_id=r["quote_id"],score_utc=r["score_utc"],start_utc=r["start_utc"]))
    if len(rows)!=receipt["model_rows"] or len(supported)!=receipt["SCORED_EV"]:raise ValueError("coverage")
    frozen=json.loads((root/"frozen_output.json").read_bytes())
    paper=list(csv.DictReader((root/"paper_settlements.csv").read_text(encoding="utf-8-sig").splitlines()))
    paper_by_game={}
    for r in paper:paper_by_game.setdefault(r["event_id"],[]).append(r)
    paper_summary={k:dict(rows=len(v),sides=sorted(r["side"] for r in v),origin_runs=sorted({r["run"] for r in v})) for k,v in paper_by_game.items()}
    return dict(run="20261218T200049Z_e77ffa13",receipt_sha256=sha((root/"run_receipt.json").read_bytes()),
                verified_files=verified,raw_quote_body_sha256=sha(body),rows=len(rows),
                status_counts=dict(Counter(r["numeric_score_status"] for r in rows)),
                matchup_counts=dict(Counter(r["matchup_status"] for r in rows)),
                offered_rows=offered,not_offered_rows=unavailable,
                unique_offered_quotes=len({r["quote_id"] for r in rows if r["quote_status"]=="OFFERED_PREGAME"}),
                supported_rows=supported,supported_games=len({r["event_id"] for r in supported}),
                supported_by_model=dict(Counter(r["model"] for r in supported)),
                source_snapshot=meta["snapshot_as_of_utc"],received=meta["received_utc"],scored=receipt["score_utc"],
                capture_skew_seconds=(utc(meta["server_date_utc"])-utc(meta["received_utc"])).total_seconds(),
                feature_receipt={k:frozen["receipt"][k] for k in ("cutoff","source_observed","retrospective","scope","source_sha256")},
                paper_rows=len(paper),paper_games=len(paper_by_game),paper_origins=paper_summary,
                prospective_admissions=0,new_performance_games=0,
                limitation="Native capture lineage reproduced. Feature receipt remains retrospective; historical training chronology and original paper origin receipts not authenticated. No cash metrics evaluated or exported.")
if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2])),indent=2,allow_nan=False))
