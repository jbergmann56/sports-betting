"""Synthetic mixed-history source/report checks; policy patching exists only in this test harness."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import csv,hashlib,io,json,zipfile
import nba_mixed_history_availability as m
import nba_extension_receipt_content as x
import nba_extension_identity_lineage as identity
import nba_history_source_partition as p
import nba_history_availability_report as h
import nba_audit_report_binding as b
import nba_prospective_admission as a
from test_nba_history_availability_report import fixture as original_fixture,encode,Fake

def fixture(directory):
    path=Path(directory)/"opaque.bin";path.write_bytes(b"synthetic mixed snapshot, not SQLite")
    candidate,_,catalog,rows,reports,versions=original_fixture(path)
    rows[0].update(source="FROZEN_V27_MASTER",original_game_id="BASE-1",holdout_flag="True",market_model_eligible="True")
    rows[1].update(source="FROZEN_NOV11_SCRIPT_MANUAL_FINALS",original_game_id="EXTENSION-1")
    raw=encode(rows);base=encode([rows[0]]);selection=raw
    candidate["evidence"]["history"]=hashlib.sha256(raw).hexdigest()
    catalog["inputs"]=[("inputs/nba_history_through_"+candidate["history_last"]+".csv",candidate["evidence"]["history"])]
    ext=rows[1];start=ext["date"]+"T23:00:00Z";event_id="102"
    body=dict(events=[dict(id=event_id,date=start,season=dict(year=2027),seasonType=dict(type=2),
        competitions=[dict(id=event_id,date=start,status=dict(type=dict(id="3",name="STATUS_FINAL",state="post",completed=True,detail="Final")),
            competitors=[dict(homeAway=side,team=dict(id="1" if side=="home" else "2",displayName=ext[side]),
                score=dict(value=int(ext[side+"_score"]),displayValue=ext[side+"_score"])) for side in ("away","home")])])],
        team=dict(id="1"),requestedSeason=2027,season={},status={},timestamp="recorded")
    blob=a.canonical(body).encode();digest=hashlib.sha256(blob).hexdigest()
    name="ESPN_TEAM_2027_1_2_2026-12-29T090000000000+0000_"+digest[:10]+".json"
    url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/1/schedule?season=2027&seasontype=2"
    meta=dict(url=url,request_utc="2026-12-29T08:59:00Z",received_utc="2026-12-29T09:00:00Z",
              status=200,sha256=digest,http_date=None,provider_quote_creation_time=None,raw_file=name)
    original={key:"" for key in identity.ARCHIVE_HEADERS}
    original.update(game_key=ext["game_key"],physical_game_id="synthetic-ext",date=ext["date"],season=ext["season"],
        home=ext["home"],away=ext["away"],home_score=ext["home_score"],away_score=ext["away_score"],
        observed_utc=meta["received_utc"],provenance="ESPN_COMPLETED_API",provider_event_id=event_id,
        source_url=url,receipt_sha256=digest,start_utc=start)
    stream=io.StringIO();writer=csv.DictWriter(stream,fieldnames=identity.ARCHIVE_HEADERS);writer.writeheader();writer.writerow(original)
    member="platform/live_platform/runs/synthetic/HISTORY_ASOF.csv";history=stream.getvalue().encode()
    archive=Path(directory)/"original.zip"
    with zipfile.ZipFile(archive,"w") as output:
        output.writestr(member,history);output.writestr(x.PREFIX+name,blob)
        output.writestr(x.PREFIX+name.replace(".json",".metadata.json"),a.canonical(meta).encode())
    policy=dict(base=dict(repository="jbergmann56/sports-betting",path="synthetic/base.csv",commit="a"*40,
        recorded_commit_utc="2026-12-29T08:00:00Z",
        blob_sha=hashlib.sha1(b"blob "+str(len(base)).encode()+b"\0"+base).hexdigest(),bytes=len(base),sha256=hashlib.sha256(base).hexdigest()),
        selection=dict(sha256=hashlib.sha256(selection).hexdigest(),recorded_available_at="2026-12-29T08:00:00Z",
                       recorded_basis="SYNTHETIC_SOURCE_RECORD",recorded_source_run="synthetic"),
        archive=dict(sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),member=member,member_sha256=hashlib.sha256(history).hexdigest(),
            recorded_pin_at="2026-12-29T10:00:00Z",recorded_pin_commit="b"*40,associated_run_at="2026-12-29T10:00:00Z"))
    return dict(candidate=candidate,snapshot=path,history=raw,rows=rows,catalog=catalog,
        sources=dict(base_bytes=base,extension_selection_bytes=selection,archive_path=archive),
        policy=policy,reports=reports,versions=versions)

def invoke(f):
    db=Fake(f["catalog"])
    with patch.object(m,"APPROVED_POLICY",deepcopy(f["policy"])),patch.object(h.sqlite3,"connect",return_value=db):
        candidate=m.attach_context(f["candidate"])
        try:out=m.produce(candidate,f["snapshot"],f["history"],f["sources"],f["versions"]["history_availability"])
        finally:
            if db.calls:assert db.closed
    return out,candidate,db

def run_tests():
    count=0;cases=set()
    with TemporaryDirectory() as directory:
        f=fixture(directory);out,candidate,db=invoke(f)
        assert out["summary"]==dict(category="history_availability",history_rows=3,checked_rows=3,
            frozen_reference_matches=1,extension_provider_matches=1,scoreboard_raw_and_parsed_matches=1,
            original_extension_receipts=1,original_scoreboard_captures=1,certified_untouched=0)
        proof=json.loads(out["private_proof_bytes"]);report=json.loads(out["private_report_bytes"])
        assert len({row["game_key"] for row in proof["checked_rows"]})==3
        assert report["verification_evidence_sha256"]==hashlib.sha256(out["private_proof_bytes"]).hexdigest()
        assert proof["original_fit_or_selection_verified"] is False and proof["certified_untouched"]==0
        assert proof["independent_archival_and_clock_authenticity"]=="EXTERNAL_REQUIRED"
        count+=1;cases.update(["MC-02","MC-07","MC-21"])
        assert any("NOT_PROVIDER_OR_FIT" in row["evidence_class"] for row in proof["checked_rows"])
        assert f["rows"][0]["holdout_flag"]=="True";count+=1;cases.add("MC-03")
        before=deepcopy((f["candidate"],f["history"],f["catalog"],f["policy"]))
        assert invoke(f)[0]==out and (f["candidate"],f["history"],f["catalog"],f["policy"])==before
        count+=1
        # Five other reports here are explicitly fictional; this is binder compatibility only.
        others={}
        for kind,raw in f["reports"].items():
            body=json.loads(raw);body["context_sha256"]=b.digest(b.context(candidate))
            body["artifacts"]={key:candidate["evidence"][key] for key in b.EVIDENCE}
            body["witnesses"]={field:dict(value=candidate[field],artifact_sha256=candidate["evidence"][artifact],basis=basis)
                for field,(artifact,basis) in b.WITNESSES[kind].items()}
            others[kind]=a.canonical(body).encode()
        others["history_availability"]=out["private_report_bytes"];bound=deepcopy(candidate)
        for kind,raw in others.items():bound["audits"][kind]["report_sha256"]=hashlib.sha256(raw).hexdigest()
        assert b.bind(bound,others,f["versions"])["summary"]["reports_bound"]==6
        count+=1;cases.add("MC-20")
        def reject(edit,message,exception=ValueError):
            changed=deepcopy(f);edit(changed)
            try:invoke(changed)
            except exception as error:assert message in str(error),(message,str(error))
            else:raise AssertionError("accepted "+message)
        for key in ("base_bytes","extension_selection_bytes"):
            reject(lambda z,key=key:z["sources"].update({key:z["sources"][key]+b" "}),"byte")
            count+=1;cases.add("MC-10" if key=="base_bytes" else "MC-11")
        reject(lambda z:z["sources"].update(status="PASS"),"payload",h.UnsupportedHistory);count+=1;cases.add("MC-22")
        reject(lambda z:z["sources"].pop("base_bytes"),"payload",h.UnsupportedHistory);count+=1;cases.add("MC-23")
        for kind in ("base","selection"):
            field="recorded_commit_utc" if kind=="base" else "recorded_available_at"
            reject(lambda z,kind=kind,field=field:z["policy"][kind].update({field:"2026-12-30T08:00:00Z"}),"after scoring")
            count+=1;cases.add("MC-13")
            reject(lambda z,kind=kind,field=field:z["policy"][kind].update({field:"2026-12-01T08:00:00Z"}),"predates its score dates")
            count+=1;cases.add("MC-14")
        reject(lambda z:z["policy"]["archive"].update(recorded_pin_at="2026-12-30T10:00:00Z"),"after scoring")
        count+=1
        reject(lambda z:z["policy"]["base"].update(blob_sha="d"*40),"byte identity");count+=1
        reject(lambda z:z["policy"]["archive"].update(sha256="d"*64),"archive byte pin");count+=1;cases.add("MC-16")
        reject(lambda z:z["policy"]["archive"].update(member_sha256="d"*64),"source byte pin");count+=1
        reject(lambda z:z["catalog"].update(inputs=[]),"unique history input");count+=1;cases.add("MC-09")
        reject(lambda z:z["catalog"].update(inputs=[("inputs/nba_history_through_wrong.csv",z["candidate"]["evidence"]["history"])]),"source pin")
        count+=1;cases.add("MC-08")
        # Modified source rows with a new whole input hash still need the original stored input pin.
        def foreign(z):
            rows=deepcopy(z["rows"]);rows[2]["home_score"]="999"
            z["history"]=encode(rows);z["candidate"]["evidence"]["history"]=hashlib.sha256(z["history"]).hexdigest()
        reject(foreign,"selected history source pin");count+=1
        def base_change(z):
            rows=deepcopy(z["rows"]);rows[0]["home_score"]="999";z["history"]=encode(rows)
            z["candidate"]["evidence"]["history"]=hashlib.sha256(z["history"]).hexdigest()
        reject(base_change,"content/claim mismatch");count+=1;cases.add("MC-04")
        def unknown(z):
            rows=deepcopy(z["rows"]);rows.append(dict(rows[0],game_key="2026-12-27|Foreign|Home",away="Foreign",home="Home"))
            z["history"]=encode(rows);z["candidate"]["evidence"]["history"]=hashlib.sha256(z["history"]).hexdigest()
        reject(unknown,"unmapped",h.UnsupportedHistory);count+=1;cases.add("MC-06")
        reject(lambda z:z["candidate"].update(history_last="2026-12-27"),"history recency");count+=1;cases.add("MC-15")
        gid=f["rows"][2]["original_game_id"][5:]
        reject(lambda z:z["catalog"]["conflicts"].update({gid:[(z["candidate"]["started"],)]}),"conflict known")
        count+=1;cases.add("MC-19")
        changed=deepcopy(f);changed["catalog"]["conflicts"][gid]=[("2026-12-30T20:00:00Z",)]
        assert invoke(changed)[0]==out;count+=1
        reject(lambda z:z["catalog"].update(fail_on=h.BODY),"simulated",RuntimeError);count+=1;cases.add("MC-24")
        selected_ref=f["rows"][2]["source"].split(":",1)[1]+"%"
        selected_capture=f["catalog"]["meta"][selected_ref][0][0]
        reject(lambda z:z["catalog"]["body"].update({selected_capture:[(b"changed",)]}),"hash/length/identity")
        count+=1;cases.add("MC-18")
        reject(lambda z:z["candidate"].update(outcome="WIN"),"contamination");count+=1;cases.add("MC-26")
        with patch.object(m,"APPROVED_POLICY",f["policy"]):
            marked=m.attach_context(f["candidate"])
            try:m.attach_context(marked)
            except ValueError:count+=1
            else:raise AssertionError("caller context accepted")
            marked[m.CONTEXT_FIELD]="e"*64
            try:m.produce(marked,f["snapshot"],f["history"],f["sources"],f["versions"]["history_availability"])
            except ValueError:count+=1
            else:raise AssertionError("foreign policy context accepted")
        # Policy changes bind into context; they cannot borrow the old report.
        changed=deepcopy(f);changed["policy"]["selection"]["recorded_basis"]="CHANGED_RECORD_BASIS"
        altered,altered_candidate,_=invoke(changed)
        assert b.digest(b.context(candidate))!=b.digest(b.context(altered_candidate))
        assert out["private_report_bytes"]!=altered["private_report_bytes"]
        count+=1;cases.add("MC-11")
        copied=deepcopy(altered_candidate)
        for kind,raw_report in others.items():copied["audits"][kind]["report_sha256"]=hashlib.sha256(raw_report).hexdigest()
        try:b.bind(copied,others,f["versions"])
        except ValueError as error:assert "context mismatch" in str(error)
        else:raise AssertionError("foreign-policy context borrowed old reports")
        count+=1
        def unseen_extension(z):
            rows=deepcopy(z["rows"])
            rows.append(dict(rows[1],game_key="2026-12-28|Unseen|Home",away="Unseen",home="Home",original_game_id="UNSEEN"))
            z["history"]=encode(rows);z["candidate"]["evidence"]["history"]=hashlib.sha256(z["history"]).hexdigest()
        reject(unseen_extension,"unmapped",h.UnsupportedHistory);count+=1;cases.add("MC-17")
        # Execute provider checks with a newly byte-bound but numerically wrong synthetic body.
        from test_nba_mixed_reference_fixture import references as make_references
        with TemporaryDirectory(dir=directory) as subdir:
            alias=fixture(subdir);rows=deepcopy(alias["rows"])
            rows[1].update(away="LA Clippers",game_key=rows[1]["date"]+"|LA Clippers|"+rows[1]["home"])
            alias["history"]=encode(rows);alias["candidate"]["evidence"]["history"]=hashlib.sha256(alias["history"]).hexdigest()
            alias["catalog"]["inputs"]=[("inputs/nba_history_through_"+alias["candidate"]["history_last"]+".csv",alias["candidate"]["evidence"]["history"])]
            alias["sources"],alias["policy"]=make_references(subdir,rows,{rows[0]["game_key"]},{rows[1]["game_key"]},alias=True)
            alias_out,_,_=invoke(alias)
            assert json.loads(alias_out["private_proof_bytes"])["extension_result"]["documented_aliases"]==1
            count+=1;cases.add("MC-05")
            def wrong(body):
                score=body["events"][0]["competitions"][0]["competitors"][1]["score"]
                score.update(value=score["value"]+1,displayValue=str(int(score["displayValue"])+1))
            alias["sources"],alias["policy"]=make_references(subdir,rows,{rows[0]["game_key"]},{rows[1]["game_key"]},alias=True,body_edit=wrong)
            try:invoke(alias)
            except ValueError as error:assert "original score parity" in str(error)
            else:raise AssertionError("byte-bound wrong provider score accepted")
            count+=1;cases.add("MC-16")
    return dict(status="PASS",new_control_groups=count,matrix_cases_with_unit_evidence=sorted(cases),
                fictional_history_rows=3,source_routes_checked=3,real_history_reports=0,real_admissions=0,
                target_finals_read=0,certified_untouched=0,other_binder_reports="FIVE_FICTIONAL")

if __name__=="__main__":print(json.dumps(run_tests(),sort_keys=True))

