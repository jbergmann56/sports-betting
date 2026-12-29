"""Synthetic provider-content checks only; other audit reports in integration are fictional."""
from copy import deepcopy
from datetime import datetime
import csv,hashlib,io,json
import nba_prospective_admission as a
import nba_audit_report_binding as binding
import nba_provider_contract_report as p
from test_nba_audit_report_binding import fixture as binding_fixture

def captures(rows,headers=p.HEADERS):
    stream=io.StringIO(newline="");writer=csv.DictWriter(stream,fieldnames=headers)
    writer.writeheader();writer.writerows(rows);return stream.getvalue().encode()

def pack(candidate,body,metadata,quotes,metadata_edit=None,projection_edit=None):
    c=deepcopy(candidate);meta=deepcopy(metadata);raw=a.canonical(body).encode()
    meta["body_sha256"]=hashlib.sha256(raw).hexdigest();meta["body_bytes"]=len(raw)
    if metadata_edit:metadata_edit(meta)
    blobs=dict(provider=raw,receipt_metadata=a.canonical(meta).encode(),capture_quotes=captures(quotes))
    for k,v in blobs.items():c["evidence"][k]=hashlib.sha256(v).hexdigest()
    projection=dict(snapshot_sha256=c["evidence"]["snapshot"],fields={k:meta[k] for k in p.RECEIPT_FIELDS})
    if projection_edit:projection_edit(projection)
    return c,blobs,projection

def fixture():
    c,old_reports,versions=binding_fixture()
    c["provider_attempt_id"]="synthetic-attempt";c["provider_run_id"]="synthetic-capture-run"
    name=c["away"]+" @ "+c["home"]
    event=dict(id=c["physical_id"],description=name,live=False,
        startTime=int(datetime.fromisoformat(c["tip"]).timestamp()*1000),displayGroups=[dict(markets=[])])
    quotes=[]
    for i,(market,sides) in enumerate((("Moneyline",("Away","Home")),("Spread",("Away","Home")),("Total",("Over","Under")))):
        mk=dict(id=f"market-{i}",status="O",period=dict(abbreviation="G"),outcomes=[])
        for j,side in enumerate(sides):
            line="" if market=="Moneyline" else ("-3.5" if j==0 else "3.5") if market=="Spread" else "205.5"
            even=(market=="Moneyline" and side=="Away")
            price=dict(id=f"price-{i}-{j}",american="EVEN" if even else "-110",decimal="2.0" if even else "1.909091")
            if line:price["handicap"]=line
            outcome=dict(id=f"outcome-{i}-{j}",status="O",type=p.TYPES[side],price=price)
            mk["outcomes"].append(outcome)
            row={k:"" for k in p.HEADERS};row.update(sport="NBA",event_id=c["physical_id"],description=name,start_utc=c["tip"],
                live="0",physical_game="1",market=market,side=side,line=line,
                odds_american="+100" if even else "-110",odds_decimal=price["decimal"],
                market_id=mk["id"],outcome_id=outcome["id"],price_id=price["id"],
                snapshot_as_of_utc=c["input_cutoff"],source_attempt_id=c["provider_attempt_id"],source_variant="SYNTHETIC")
            quotes.append(row)
        event["displayGroups"][0]["markets"].append(mk)
    body=[dict(events=[event])]
    metadata=dict(attempt_id=c["provider_attempt_id"],run_id=c["provider_run_id"],received_utc=c["received"],
        requested_utc=c["input_cutoff"],snapshot_as_of_utc=c["input_cutoff"],http_status=200,
        body_file="synthetic.body",url="https://www.bovada.lv/services/synthetic",body_sha256="",body_bytes=0)
    c,blobs,projection=pack(c,body,metadata,quotes)
    return c,blobs,projection,versions,old_reports

def run_tests():
    count=0;c,blobs,projection,versions,old_reports=fixture();version=versions["provider_contracts"]
    def reject(cc=c,bb=blobs,pp=projection,vv=version):
        try:p.produce(cc,bb,pp,vv)
        except (ValueError,KeyError,TypeError):return True
        return False
    def mutate(body_edit=None,quote_edit=None,meta_edit=None,projection_edit=None):
        body=json.loads(blobs["provider"]);meta=json.loads(blobs["receipt_metadata"])
        quotes=list(csv.DictReader(io.StringIO(blobs["capture_quotes"].decode())))
        if body_edit:body_edit(body)
        if quote_edit:quote_edit(quotes)
        return pack(c,body,meta,quotes,meta_edit,projection_edit)
    out=p.produce(c,blobs,projection,version);report=json.loads(out["private_report_bytes"]);proof=json.loads(out["private_proof_bytes"])
    assert out["summary"]==dict(category="provider_contracts",contracts_verified=6,receipt_fields_compared=10,byte_sources_verified=3,other_audit_reports_produced=0,certified_untouched=0)
    assert all(report["checks"].values()) and hashlib.sha256(out["private_proof_bytes"]).hexdigest()==report["verification_evidence_sha256"];count+=1
    assert proof["provider_run_id"]!=proof["model_run_id"] and proof["original_snapshot_origin_and_clock_authenticity"]=="EXTERNAL_REQUIRED";count+=1
    saved=deepcopy((c,blobs,projection));p.produce(c,blobs,projection,version)
    assert (c,blobs,projection)==saved;count+=1
    assert p.produce(c,dict(reversed(list(blobs.items()))),projection,version)==out;count+=1
    cc,bb,pp=mutate(quote_edit=lambda q:q.reverse())
    assert p.produce(cc,bb,pp,version)["summary"]==out["summary"];count+=1
    # Generated provider report integrates; the other five reports stay explicitly fictional.
    context_sha=binding.digest(binding.context(c));reports={}
    for kind,raw in old_reports.items():
        r=json.loads(raw);r["context_sha256"]=context_sha
        r["artifacts"]={k:c["evidence"][k] for k in binding.EVIDENCE}
        r["witnesses"]={field:dict(value=c[field],artifact_sha256=c["evidence"][artifact],basis=basis)
            for field,(artifact,basis) in binding.WITNESSES[kind].items()}
        reports[kind]=a.canonical(r).encode()
    reports["provider_contracts"]=out["private_report_bytes"];cc=deepcopy(c)
    for kind,raw in reports.items():cc["audits"][kind]["report_sha256"]=hashlib.sha256(raw).hexdigest()
    assert binding.bind(cc,reports,versions)["summary"]["reports_bound"]==6;count+=1
    for key in blobs:
        broken=deepcopy(blobs);broken[key]+=b" "
        assert reject(bb=broken);count+=1
    pp=deepcopy(projection);pp["snapshot_sha256"]="d"*64
    assert reject(pp=pp);count+=1
    pp=deepcopy(projection);del pp["fields"]["url"]
    assert reject(pp=pp);count+=1
    for field in p.RECEIPT_FIELDS:
        pp=deepcopy(projection);pp["fields"][field]="WRONG"
        assert reject(pp=pp),field;count+=1
    for field,value in (("http_status",500),("http_status","200"),("body_bytes",1),("body_sha256","d"*64),
        ("url","http://www.bovada.lv/x"),("url","https://www.bovada.lv.evil.invalid/x"),
        ("url","https://api.the-odds-api.com/x"),("attempt_id","wrong-attempt"),("run_id","wrong-provider-run"),
        ("received_utc","2026-12-29T13:00:00Z"),("received_utc","2026-12-29T11:00:00"),
        ("requested_utc","2026-12-29T12:00:00Z"),("snapshot_as_of_utc","2026-12-29T12:00:00Z"),
        ("accounts",{})):
        cc,bb,pp=mutate(meta_edit=lambda m,k=field,v=value:m.__setitem__(k,v))
        assert reject(cc,bb,pp),(field,value);count+=1
    event=lambda body:body[0]["events"][0]
    for field,value in (("id","foreign-event"),("description","Other matchup"),("live",True),("startTime",1)):
        cc,bb,pp=mutate(body_edit=lambda b,k=field,v=value:event(b).__setitem__(k,v))
        assert reject(cc,bb,pp),(field,value);count+=1
    cases=[
      lambda b:b[0].__setitem__("events",[]),
      lambda b:b[0]["events"].append(deepcopy(event(b))),
      lambda b:event(b)["displayGroups"][0]["markets"].pop(),
      lambda b:event(b)["displayGroups"][0]["markets"].append(deepcopy(event(b)["displayGroups"][0]["markets"][0])),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["outcomes"].pop(),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["outcomes"].append(deepcopy(event(b)["displayGroups"][0]["markets"][0]["outcomes"][0])),
      lambda b:event(b)["displayGroups"][0]["markets"][0].__setitem__("status","C"),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["period"].__setitem__("abbreviation","H"),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["outcomes"][0].__setitem__("status","C"),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["outcomes"][0].__setitem__("type","H"),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["outcomes"][0]["price"].__setitem__("id","wrong-price"),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["outcomes"][0]["price"].__setitem__("american","+101"),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["outcomes"][0]["price"].__setitem__("decimal","2.1"),
      lambda b:event(b)["displayGroups"][0]["markets"][0]["outcomes"][0]["price"].__setitem__("handicap","0"),
      lambda b:event(b)["displayGroups"][0]["markets"][1]["outcomes"][0]["price"].__setitem__("handicap","-4"),
    ]
    for edit in cases:
        cc,bb,pp=mutate(body_edit=edit);assert reject(cc,bb,pp);count+=1
    for field,value in (("sport","NFL"),("description","Other"),("physical_game","0"),("live","1"),
        ("market","Alternative"),("side","Home"),("event_id","foreign"),("market_id","wrong"),
        ("outcome_id","wrong"),("price_id","wrong"),("odds_american","EVENS"),("odds_american","-100"),
        ("odds_decimal","NaN"),("line","1"),
        ("snapshot_as_of_utc","2026-12-29T09:00:00Z"),("start_utc","2026-12-30T03:00:00Z")):
        cc,bb,pp=mutate(quote_edit=lambda q,k=field,v=value:q[0].__setitem__(k,v))
        assert reject(cc,bb,pp),(field,value);count+=1
    for edit in (lambda q:q.pop(),lambda q:q.append(deepcopy(q[0]))):
        cc,bb,pp=mutate(quote_edit=edit);assert reject(cc,bb,pp);count+=1
    cc,bb,pp=mutate(quote_edit=lambda q:[row.__setitem__("source_attempt_id","wrong-single-attempt") for row in q])
    assert reject(cc,bb,pp);count+=1
    # Multi-attempt input is deferred, never assigned one synthetic shared clock.
    cc,bb,pp=mutate(quote_edit=lambda q:q[0].__setitem__("source_attempt_id","other-attempt"))
    try:p.produce(cc,bb,pp,version)
    except p.UnsupportedEvidence:count+=1
    else:raise AssertionError("multiple attempts merged")
    for mode in ("duplicate_header","missing_header","row_width"):
        bb=deepcopy(blobs);rows=list(csv.reader(io.StringIO(bb["capture_quotes"].decode())))
        if mode=="duplicate_header":rows[0][0]=rows[0][1]
        elif mode=="missing_header":
            for row in rows:row.pop()
        else:rows[1].pop()
        stream=io.StringIO();csv.writer(stream).writerows(rows);bb["capture_quotes"]=stream.getvalue().encode()
        cc=deepcopy(c);cc["evidence"]["capture_quotes"]=hashlib.sha256(bb["capture_quotes"]).hexdigest()
        assert reject(cc,bb,projection);count+=1
    assert reject(vv="MISSING");count+=1
    cc=deepcopy(c);cc["outcome"]="WIN"
    assert reject(cc=cc);count+=1
    cc=deepcopy(c);cc["provider_run_id"]="wrong-run"
    assert reject(cc=cc);count+=1
    # EVEN source normalization accepts+100, without changing source prices.
    assert p.american("EVEN")==p.american("+100") and p.american("EVEN")!=p.american("-100");count+=1
    return dict(check_groups_passed=count,synthetic_games=1,contracts_verified=6,receipt_fields_compared=10,
        pinned_byte_sources=3,reports_generated=1,other_reports_in_integration="FIVE_FICTIONAL_FIXTURES",
        multi_attempt_case="DEFERRED_UNSUPPORTED",real_games=0,target_outcomes_read=0,certified_untouched_pairs=0)
