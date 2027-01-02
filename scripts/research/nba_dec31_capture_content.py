"""Dec31 original provider/quote content comparison; no candidate admission or outcome evaluation."""
import csv,io,json,hashlib
from datetime import datetime,timezone
from decimal import Decimal
from urllib.parse import urlparse
CONTRACTS={("Moneyline","Away"),("Moneyline","Home"),("Spread","Away"),("Spread","Home"),("Total","Over"),("Total","Under")}
TYPES={"Home":"H","Away":"A","Over":"O","Under":"U"}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def am(v):return Decimal(100) if str(v).upper()=="EVEN" else Decimal(str(v))
def compare(quotes,body,metadata,started):
    require(hashlib.sha256(quotes).hexdigest()=="734adfddde08ba390965b0e216762cea0d1a92cec200b71fc0a33e4b17019cbf","quote pin")
    m=json.loads(metadata);h=hashlib.sha256(body).hexdigest()
    require(m["body_sha256"]==h and m["body_bytes"]==len(body),"body pin")
    require(m["http_status"]==200 and m["attempt_id"]=="20261231T130424Z_647b19:0003" and m["run_id"]=="20261231T130424Z_647b19","attempt origin")
    host=urlparse(m["url"]).hostname
    require(urlparse(m["url"]).scheme=="https" and (host=="bovada.lv" or host.endswith(".bovada.lv")),"provider origin")
    dt=lambda x:datetime.fromisoformat(x.replace("Z","+00:00"))
    require(dt(m["snapshot_as_of_utc"])<=dt(m["received_utc"])<=dt(started) and dt(m["requested_utc"])<=dt(m["received_utc"]),"receipt clock")
    rows=list(csv.DictReader(io.StringIO(quotes.decode("utf-8-sig"))))
    blocks=json.loads(body,parse_float=Decimal);events=[e for b in blocks for e in b["events"]];groups={}
    for q in rows:groups.setdefault(q["event_id"],[]).append(q)
    for eid,qs in groups.items():
        ev=[e for e in events if str(e["id"])==eid];require(len(ev)==1,"event identity");ev=ev[0]
        require(len(qs)==6 and {(q["market"],q["side"]) for q in qs}==CONTRACTS,"six contracts")
        tip=datetime.fromtimestamp(float(Decimal(str(ev["startTime"]))/1000),timezone.utc)
        require(ev["live"] is False and tip>dt(started),"nonlive/future start")
        for q in qs:
            require(q["sport"]=="NBA" and q["description"]==ev["description"] and q["physical_game"]=="1" and q["live"]=="0" and q["quote_status"]=="OFFERED_PREGAME","physical identity")
            require(q["source_attempt_id"]==m["attempt_id"] and dt(q["snapshot_as_of_utc"])==dt(m["snapshot_as_of_utc"]) and dt(q["start_utc"])==tip,"quote clocks/origin")
            markets=[x for g in ev["displayGroups"] for x in g["markets"] if str(x["id"])==q["market_id"]]
            require(len(markets)==1,"market identity");market=markets[0]
            outcomes=[x for x in market["outcomes"] if str(x["id"])==q["outcome_id"]]
            require(len(outcomes)==1,"outcome identity");o=outcomes[0];p=o["price"]
            require(market["status"]==o["status"]=="O" and market["period"]["abbreviation"]=="G","open full game")
            require(o["type"]==TYPES[q["side"]] and str(p["id"])==q["price_id"],"side price")
            require(am(p["american"])==am(q["odds_american"]) and Decimal(str(p["decimal"]))==Decimal(q["odds_decimal"]) and Decimal(q["odds_decimal"])>1,"price equality")
            require((q["line"]=="" and "handicap" not in p) if q["market"]=="Moneyline" else Decimal(q["line"])==Decimal(str(p["handicap"])),"line equality")
    return dict(events=len(groups),contracts=len(rows),quote_bytes=len(quotes),provider_bytes=len(body),provider_sha256=h,metadata_sha256=hashlib.sha256(metadata).hexdigest(),
        attempt_id=m["attempt_id"],requested_utc=m["requested_utc"],received_utc=m["received_utc"],snapshot_as_of_utc=m["snapshot_as_of_utc"],model_started_utc=started,
        min_tip=min(q["start_utc"] for q in rows),max_tip=max(q["start_utc"] for q in rows),
        pinned_snapshot_receipt_projection_compared=False,admissions=0,graded_games=0,certified_untouched=0,
        limitation="Content equality and recorded attempt clocks only; no DB receipt projection, full audit binding, training exclusion, independent clock proof or admission.")

if __name__=="__main__":
    import argparse
    from pathlib import Path
    ap=argparse.ArgumentParser()
    ap.add_argument("--private-dir",required=True)
    args=ap.parse_args();root=Path(args.private_dir)
    q=(root/"quotes.csv").read_bytes();b=(root/"provider.body").read_bytes();m=(root/"meta.json").read_bytes()
    started="2026-12-31T13:04:27.863233+00:00"
    result=compare(q,b,m,started)
    def rejects(q2,b2,m2):
        try:compare(q2,b2,m2,started)
        except (ValueError,KeyError,TypeError):return True
        return False
    changed=json.loads(m);changed["attempt_id"]="wrong-attempt"
    clock=json.loads(m);clock["received_utc"]="2026-12-31T13:05:27+00:00"
    checks={
        "changed_quote_bytes":rejects(q+b" ",b,m),
        "changed_provider_bytes":rejects(q,b+b" ",m),
        "wrong_attempt":rejects(q,b,json.dumps(changed).encode()),
        "receipt_after_model_start":rejects(q,b,json.dumps(clock).encode())}
    require(all(checks.values()),"negative control accepted")
    result["negative_controls"]=checks
    result["quote_sha256"]=hashlib.sha256(q).hexdigest()
    result["script_sha256"]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    print(json.dumps(result,sort_keys=True,indent=2))
