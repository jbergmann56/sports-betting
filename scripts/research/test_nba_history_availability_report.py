"""Synthetic prior-score tests only. No target result queries, real history audit or SQLite writes."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import csv,hashlib,io,json
import nba_prospective_admission as a
import nba_audit_report_binding as b
import nba_source_seal_reports as s
import nba_history_availability_report as h
from test_nba_audit_report_binding import fixture as binding_fixture

class Cursor:
    def __init__(self,rows):self.rows=rows
    def fetchall(self):return self.rows
class Fake:
    def __init__(self,cat,mutate=None):self.cat=deepcopy(cat);self.calls=[];self.closed=False;self.mutate=mutate
    def execute(self,sql,args=()):
        self.calls.append((sql,args))
        if self.cat.get("fail_on")==sql:raise RuntimeError("simulated source read error")
        if self.mutate:self.mutate();self.mutate=None
        if sql=="pragma query_only=on":return Cursor([])
        if sql==s.RUN:return Cursor(self.cat["run"] if args==(self.cat["run_id"],) else [])
        if sql==s.INPUTS:
            assert args==(self.cat["run_id"],);return Cursor(self.cat["inputs"])
        if sql==h.META:return Cursor(self.cat["meta"].get(args[0],[]))
        if sql==h.BODY:return Cursor(self.cat["body"].get(args[0],[]))
        if sql==h.OBS:return Cursor(self.cat["obs"].get(args,[]))
        if sql==h.CONFLICT:return Cursor(self.cat["conflicts"].get(args[0],[]))
        raise AssertionError("non-whitelisted SQL")
    def close(self):self.closed=True

def encode(rows,headers=h.HEADERS):
    out=io.StringIO(newline="");w=csv.DictWriter(out,fieldnames=headers);w.writeheader();w.writerows(rows)
    return out.getvalue().encode()

def fixture(path,rows_edit=None,body_edit=None,meta_edit=None):
    c,reports,versions=binding_fixture()
    specs=[("2026-12-27","Old Away","Old Home","101"),("2026-12-28","Recent Away","Recent Home","102"),
           ("2026-12-28","Los Angeles Clippers","Other Home","103")]
    rows=[dict(game_key=day+"|"+away+"|"+home,date=day,season="2026/2027",away=away,home=home,
        away_score="100",home_score="105",source="",original_game_id="ESPN-"+gid,
        holdout_flag="False",market_model_eligible="False") for day,away,home,gid in specs]
    if rows_edit:rows_edit(rows)
    cat=dict(run_id=c["run_id"],run=[(c["input_cutoff"],c["inserted"])],inputs=[],meta={},body={},obs={},conflicts={})
    for day in sorted({row["date"] for row in rows}):
        chosen=[row for row in rows if row["date"]==day]
        events=[]
        for row in chosen:
            event=dict(id=row["original_game_id"][5:],date=day+"T23:00:00Z",
                status=dict(type=dict(completed=True,state="post")),
                competitions=[dict(competitors=[dict(homeAway=side,team=dict(displayName=row[side]),score=row[side+"_score"]) for side in ("away","home")])])
            events.append(event)
        body=dict(events=events)
        if body_edit:body_edit(body)
        blob=a.canonical(body).encode();retrieved="2026-12-29T09:00:00Z"
        meta=dict(url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates="+day.replace("-",""),
            requested=day,retrieved=retrieved)
        if meta_edit:meta_edit(meta)
        cid=hashlib.sha256(blob+meta["retrieved"].encode()).hexdigest();ref=cid[:16]
        cat["meta"][ref+"%"]=[(cid,meta["url"],meta["requested"],meta["retrieved"],hashlib.sha256(blob).hexdigest(),len(blob))]
        cat["body"][cid]=[(blob,)]
        for row in chosen:
            row["source"]="ESPN_SCOREBOARD:"+ref;gid=row["original_game_id"][5:]
            cat["obs"][(cid,gid)]=[(day+"T23:00:00Z",day,1,row["away"],row["home"],100,105)]
    raw=encode(rows);c["evidence"]["history"]=hashlib.sha256(raw).hexdigest()
    c["evidence"]["snapshot"]=hashlib.sha256(path.read_bytes()).hexdigest()
    cat["inputs"]=[("inputs/nba_history_through_"+c["history_last"]+".csv",c["evidence"]["history"])]
    return c,raw,cat,rows,reports,versions

def run_tests():
    passed=0
    with TemporaryDirectory(prefix="nba-history-availability-") as temp:
        path=Path(temp)/"opaque-snapshot.bin";path.write_bytes(b"synthetic history snapshot, not SQLite")
        c,raw,cat,rows,old_reports,versions=fixture(path);version=versions["history_availability"]
        def invoke(cc=c,blob=raw,dbcat=cat,vv=version,mutate=None):
            fake=Fake(dbcat,mutate)
            try:
                with patch.object(h.sqlite3,"connect",return_value=fake) as connect:
                    out=h.produce(cc,path,blob,vv)
                    assert connect.call_args.kwargs=={"uri":True}
                    assert connect.call_args.args[0].endswith("?mode=ro&immutable=1")
                assert fake.calls[0]==("pragma query_only=on",())
                return out,fake
            finally:
                if fake.calls:assert fake.closed
        def reject(**kw):
            try:invoke(**kw)
            except (ValueError,KeyError,TypeError,OverflowError):return True
            return False
        def altered_rows(edit):
            changed=deepcopy(rows);edit(changed);blob=encode(changed);cc=deepcopy(c)
            cc["evidence"]["history"]=hashlib.sha256(blob).hexdigest()
            return cc,blob
        out,fake=invoke()
        assert out["summary"]==dict(category="history_availability",history_rows=3,raw_source_captures=2,
            raw_and_parsed_matches=3,unsupported_rows=0,certified_untouched=0);passed+=1
        proof=json.loads(out["private_proof_bytes"]);report=json.loads(out["private_report_bytes"])
        assert report["verification_evidence_sha256"]==hashlib.sha256(out["private_proof_bytes"]).hexdigest()
        assert proof["independent_archival_and_clock_authenticity"]=="EXTERNAL_REQUIRED" and proof["availability_cutoff_basis"]=="RECORDED_SCORING_START";passed+=1
        original=deepcopy((c,raw,cat));invoke();assert (c,raw,cat)==original;passed+=1
        rev=deepcopy(rows);rev.reverse();cc=deepcopy(c);blob=encode(rev);cc["evidence"]["history"]=hashlib.sha256(blob).hexdigest()
        dc=deepcopy(cat);dc["inputs"][0]=(dc["inputs"][0][0],cc["evidence"]["history"])
        assert invoke(cc=cc,blob=blob,dbcat=dc)[0]["summary"]==out["summary"];passed+=1
        # Documented alias only: raw observations may use LA Clippers.
        ca,ba,da,_,_,_=fixture(path,body_edit=lambda body:[event["competitions"][0]["competitors"][0]["team"].update(displayName="LA Clippers") for event in body["events"] if event["id"]=="103"])
        assert invoke(cc=ca,blob=ba,dbcat=da)[0]["summary"]==out["summary"];passed+=1
        future=deepcopy(cat);future["conflicts"]["101"]=[("2026-12-30T10:00:00Z",)]
        assert invoke(dbcat=future)[0]==out;passed+=1
        ca,ba,da,_,_,_=fixture(path,meta_edit=lambda meta:meta.update(retrieved=c["started"]))
        assert invoke(cc=ca,blob=ba,dbcat=da)[0]["summary"]==out["summary"];passed+=1
        # Seven-day history boundary and stored TEXT bodies are supported without weakening chronology.
        def older(rr):
            for row in rr:
                row["date"]="2026-12-22" if row["date"]=="2026-12-28" else "2026-12-21"
                row["game_key"]=row["date"]+"|"+row["away"]+"|"+row["home"]
        ca,ba,da,_,_,_=fixture(path,rows_edit=older);ca["history_last"]="2026-12-22"
        da["inputs"]=[("inputs/nba_history_through_2026-12-22.csv",ca["evidence"]["history"])]
        assert invoke(cc=ca,blob=ba,dbcat=da)[0]["summary"]==out["summary"];passed+=1
        textdb=deepcopy(cat)
        for cid,values in textdb["body"].items():textdb["body"][cid]=[(values[0][0].decode(),)]
        assert invoke(dbcat=textdb)[0]==out;passed+=1
        ca,ba,da,_,_,_=fixture(path,meta_edit=lambda meta:meta.update(retrieved="2026-12-28T12:00:00Z"))
        assert reject(cc=ca,blob=ba,dbcat=da);passed+=1
        ca,ba,da,_,_,_=fixture(path,body_edit=lambda body:[event["competitions"][0]["competitors"][0].update(score={"value":"100"}) for event in body["events"]])
        assert invoke(cc=ca,blob=ba,dbcat=da)[0]["summary"]==out["summary"];passed+=1
        # Unsupported/mixed historical base never produces a full-history report or opens SQLite.
        for src in ("BASE:original","ESPN_SCOREBOARD:bad","ESPN_SCOREBOARD:"+"a"*15):
            cc,blob=altered_rows(lambda rr:rr[0].update(source=src))
            with patch.object(h.sqlite3,"connect") as connect:
                try:h.produce(cc,path,blob,version)
                except h.UnsupportedHistory:passed+=1
                else:raise AssertionError("unsupported source passed")
                connect.assert_not_called()
        for field,value in (("date","2026-12-29"),("date","2026-12-30"),("date","2026-12-28x"),("game_key","foreign"),("season","2025/2026"),("away","Old Home"),("away_score","nan"),("home_score","inf"),("away_score","-1"),("home_score","10.5"),("holdout_flag","True"),("market_model_eligible","True"),("original_game_id","ESPN-abc")):
            cc,blob=altered_rows(lambda rr:rr[0].update({field:value}))
            assert reject(cc=cc,blob=blob),(field,value);passed+=1
        for mode in ("empty","duplicate","duplicate_id","alias_duplicate"):
            def edit(rr):
                if mode=="empty":rr.clear()
                elif mode=="duplicate":rr.append(deepcopy(rr[0]))
                elif mode=="duplicate_id":rr[1]["original_game_id"]=rr[0]["original_game_id"]
                else:
                    twin=deepcopy(rr[2]);twin["away"]="LA Clippers";twin["game_key"]=twin["date"]+"|"+twin["away"]+"|"+twin["home"];twin["original_game_id"]="ESPN-104";rr.append(twin)
            cc,blob=altered_rows(edit);assert reject(cc=cc,blob=blob),mode;passed+=1
        cc=deepcopy(c);cc["history_last"]="2026-12-27";assert reject(cc=cc);passed+=1
        cc=deepcopy(c);cc["history_last"]="2026-12-20";assert reject(cc=cc);passed+=1
        for mode in ("header","width","raw_pin"):
            if mode=="header":blob=raw.replace(b"game_key,",b"wrong_key,",1);cc=deepcopy(c);cc["evidence"]["history"]=hashlib.sha256(blob).hexdigest()
            elif mode=="width":blob=raw+b"extra,row\n";cc=deepcopy(c);cc["evidence"]["history"]=hashlib.sha256(blob).hexdigest()
            else:blob=raw+b" ";cc=c
            assert reject(cc=cc,blob=blob),mode;passed+=1
        for mode in ("run_missing","run_duplicate","input_missing","input_duplicate","input_hash","input_path","clock"):
            db=deepcopy(cat)
            if mode=="run_missing":db["run"]=[]
            elif mode=="run_duplicate":db["run"]*=2
            elif mode=="input_missing":db["inputs"]=[]
            elif mode=="input_duplicate":db["inputs"]*=2
            elif mode=="input_hash":db["inputs"][0]=(db["inputs"][0][0],"d"*64)
            elif mode=="input_path":db["inputs"][0]=("inputs/nba_history_through_wrong.csv",db["inputs"][0][1])
            else:db["run"]=[("2026-12-29T08:00:00Z",c["inserted"])]
            assert reject(dbcat=db),mode;passed+=1
        first=next(iter(cat["meta"]));cid=cat["meta"][first][0][0]
        for mode in ("missing","ambiguous","body_hash","body_length","body_missing","body_changed","capture_id","naive_clock","late_clock","requested_target","url","known_conflict"):
            db=deepcopy(cat);meta=list(db["meta"][first][0])
            if mode=="missing":db["meta"][first]=[]
            elif mode=="ambiguous":db["meta"][first]*=2
            elif mode=="body_hash":meta[4]="d"*64
            elif mode=="body_length":meta[5]+=1
            elif mode=="body_missing":db["body"][cid]=[]
            elif mode=="body_changed":db["body"][cid]=[(b"changed",)]
            elif mode=="capture_id":meta[0]="e"*64
            elif mode=="naive_clock":meta[3]="2026-12-29T09:00:00"
            elif mode=="late_clock":meta[3]="2026-12-29T12:00:01Z"
            elif mode=="requested_target":meta[2]="2026-12-29"
            elif mode=="url":meta[1]=meta[1].replace("nba","nhl")
            else:db["conflicts"]["101"]=[(c["started"],)]
            if mode not in ("missing","ambiguous"):db["meta"][first]=[tuple(meta)]
            assert reject(dbcat=db),mode;passed+=1
        # Late metadata must fail before a raw body query.
        db=deepcopy(cat);meta=list(db["meta"][first][0]);meta[3]="2026-12-29T13:00:00Z";db["meta"][first]=[tuple(meta)];f=Fake(db)
        with patch.object(h.sqlite3,"connect",return_value=f):
            try:h.produce(c,path,raw,version)
            except ValueError:pass
            else:raise AssertionError("late capture accepted")
        assert not any(sql==h.BODY for sql,args in f.calls) and f.closed;passed+=1
        mutations=[
            lambda body:body["events"][0].update(id="999"),
            lambda body:body["events"].append(deepcopy(body["events"][0])),
            lambda body:body["events"][0].update(date="2026-12-29T23:00:00Z"),
            lambda body:body["events"][0]["status"]["type"].update(completed=False),
            lambda body:body["events"][0]["status"]["type"].update(state="in"),
            lambda body:body["events"][0]["competitions"].append(deepcopy(body["events"][0]["competitions"][0])),
            lambda body:body["events"][0]["competitions"][0]["competitors"][0].update(homeAway="home"),
            lambda body:body["events"][0]["competitions"][0]["competitors"][0]["team"].update(displayName="Foreign"),
            lambda body:body["events"][0]["competitions"][0]["competitors"][0].update(score="101")]
        for edit in mutations:
            ca,ba,da,_,_,_=fixture(path,body_edit=edit)
            assert reject(cc=ca,blob=ba,dbcat=da);passed+=1
        for mode in ("missing","duplicate","date","complete","team","score","start"):
            db=deepcopy(cat);key=next(iter(db["obs"]));ob=list(db["obs"][key][0])
            if mode=="missing":db["obs"][key]=[]
            elif mode=="duplicate":db["obs"][key]*=2
            else:
                idx,value={"date":(1,"2026-12-29"),"complete":(2,0),"team":(3,"Foreign"),"score":(5,99),"start":(0,"2026-12-27T22:00:00Z")}[mode];ob[idx]=value;db["obs"][key]=[tuple(ob)]
            assert reject(dbcat=db),mode;passed+=1
        for sql in (s.RUN,h.META,h.BODY,h.OBS,h.CONFLICT):
            db=deepcopy(cat);db["fail_on"]=sql
            try:invoke(dbcat=db)
            except RuntimeError:passed+=1
            else:raise AssertionError("read failure hidden")
        try:invoke(mutate=lambda:path.write_bytes(b"changed snapshot"))
        except ValueError:passed+=1
        else:raise AssertionError("snapshot mutation accepted")
        path.write_bytes(b"synthetic history snapshot, not SQLite")
        changed=deepcopy(c);changed["outcome"]="WIN";assert reject(cc=changed);passed+=1
        assert reject(vv="invalid");passed+=1
        # Generated history body binds with five fictional other categories.
        reports={};ctx=b.digest(b.context(c))
        for kind,data in old_reports.items():
            item=json.loads(data);item["context_sha256"]=ctx;item["artifacts"]={k:c["evidence"][k] for k in b.EVIDENCE}
            item["witnesses"]={f:dict(value=c[f],artifact_sha256=c["evidence"][artifact],basis=basis) for f,(artifact,basis) in b.WITNESSES[kind].items()}
            reports[kind]=a.canonical(item).encode()
        reports["history_availability"]=out["private_report_bytes"];cc=deepcopy(c)
        for kind,data in reports.items():cc["audits"][kind]["report_sha256"]=hashlib.sha256(data).hexdigest()
        assert b.bind(cc,reports,versions)["summary"]["reports_bound"]==6;passed+=1
    return dict(check_groups_passed=passed,fictional_target_games=1,synthetic_prior_history_rows=3,
        synthetic_original_captures=2,raw_and_observation_matches=3,
        source_adapter="ESPN_SCOREBOARD_ONLY",unsupported_base_sources="FAIL_CLOSED",
        other_integration_reports="FIVE_FICTIONAL",sqlite_fixtures_created=0,
        real_reports=0,real_admissions=0,target_game_results_read=0,certified_untouched_pairs=0)
