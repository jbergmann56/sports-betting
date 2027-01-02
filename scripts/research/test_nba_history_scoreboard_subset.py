"""New full-history/subset-boundary controls. Fictional prior sources only."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib,json
import nba_history_availability_report as h
import nba_source_seal_reports as s
from test_nba_history_availability_report import fixture,encode,Fake

def run_tests():
    passed=0
    with TemporaryDirectory() as directory:
        path=Path(directory)/"opaque.bin";path.write_bytes(b"synthetic subset snapshot, not SQLite")
        c,raw,cat,rows,_,versions=fixture(path)
        rows[0].update(source="FROZEN_REFERENCE_ONLY",original_game_id="BASE-1",holdout_flag="True",market_model_eligible="True")
        raw=encode(rows);c["evidence"]["history"]=hashlib.sha256(raw).hexdigest()
        cat["inputs"]=[("inputs/nba_history_through_"+c["history_last"]+".csv",c["evidence"]["history"])]
        selected=deepcopy(rows[1:])
        def invoke(cc=c,blob=raw,records=selected,dbcat=cat):
            fake=Fake(dbcat)
            with patch.object(h.sqlite3,"connect",return_value=fake) as connect:
                try:
                    out=h.verify_scoreboard_subset(cc,path,blob,records)
                except Exception:
                    if fake.calls:assert fake.closed
                    raise
            assert fake.closed and connect.call_args.kwargs=={"uri":True}
            assert connect.call_args.args[0].endswith("?mode=ro&immutable=1")
            return out,fake
        def reject(message,**kwargs):
            try:invoke(**kwargs)
            except (ValueError,KeyError,TypeError) as error:
                assert message in str(error),(message,str(error))
            else:raise AssertionError("accepted "+message)
        out,fake=invoke()
        assert out["full_history_sha256"]==c["evidence"]["history"] and out["full_history_rows"]==3
        assert out["selected_scoreboard_rows"]==len(out["matched"])==2 and len(out["captures"])==1
        assert out["scope"]=="SELECTED_ESPN_SOURCE_CHECKS" and out["produces_history_report"] is False
        assert not any("report_bytes" in key for key in out)
        passed+=1
        assert len([1 for sql,args in fake.calls if sql==h.BODY])==1
        assert len([1 for sql,args in fake.calls if sql==h.OBS])==2
        assert len([1 for sql,args in fake.calls if sql==s.RUN])==1
        assert len([1 for sql,args in fake.calls if sql==s.INPUTS])==1
        passed+=1
        original=deepcopy((c,raw,cat,selected));assert invoke()[0]==out and (c,raw,cat,selected)==original;passed+=1
        reverse=list(reversed(selected));assert invoke(records=reverse)[0]==out;passed+=1
        with patch.object(h.sqlite3,"connect") as connect:
            try:h.produce(c,path,raw,versions["history_availability"])
            except h.UnsupportedHistory:pass
            else:raise AssertionError("mixed-history public report produced")
            connect.assert_not_called();passed+=1
        for field,value in [("home_score","999"),("away_score","100.0"),("source","ESPN_SCOREBOARD:"+"d"*16),("original_game_id","ESPN-999"),("holdout_flag","True")]:
            changed=deepcopy(selected);changed[0][field]=value
            with patch.object(h.sqlite3,"connect") as connect:
                try:h.verify_scoreboard_subset(c,path,raw,changed)
                except ValueError as error:assert "not in original full history" in str(error)
                else:raise AssertionError("foreign row accepted")
                connect.assert_not_called()
            passed+=1
        for records,message in [(selected+[deepcopy(selected[0])],"duplicate selected"),([{"game_key":"foreign"}],"row schema")]:
            reject(message,records=records);passed+=1
        with patch.object(h.sqlite3,"connect") as connect:
            try:h.verify_scoreboard_subset(c,path,raw,[rows[0]])
            except h.UnsupportedHistory:pass
            else:raise AssertionError("base row treated as scoreboard")
            connect.assert_not_called();passed+=1
        subset=encode(selected)
        reject("history byte pin",blob=subset);passed+=1
        forged=deepcopy(c);forged["evidence"]["history"]=hashlib.sha256(subset).hexdigest()
        db=Fake(cat)
        with patch.object(h.sqlite3,"connect",return_value=db):
            try:h.verify_scoreboard_subset(forged,path,subset,selected)
            except ValueError as error:assert "selected history source pin" in str(error)
            else:raise AssertionError("subset replaced full original artifact")
        assert db.closed and not any(sql==h.BODY for sql,args in db.calls);passed+=1
        empty,db=invoke(records=[])
        assert empty["selected_scoreboard_rows"]==0 and empty["matched"]==[] and empty["captures"]==[]
        assert empty["produces_history_report"] is False and not any(sql==h.BODY for sql,args in db.calls);passed+=1
        for mode in ("missing","wrong_path","wrong_hash"):
            dbcat=deepcopy(cat)
            if mode=="missing":dbcat["inputs"]=[]
            elif mode=="wrong_path":dbcat["inputs"][0]=("inputs/nba_history_through_2026-12-27.csv",c["evidence"]["history"])
            else:dbcat["inputs"][0]=(dbcat["inputs"][0][0],"e"*64)
            db=Fake(dbcat)
            with patch.object(h.sqlite3,"connect",return_value=db):
                try:h.verify_scoreboard_subset(c,path,raw,selected)
                except ValueError:pass
                else:raise AssertionError("unbound full input accepted")
            assert db.closed and not any(sql==h.BODY for sql,args in db.calls);passed+=1
        gid=selected[0]["original_game_id"][5:]
        dbcat=deepcopy(cat);dbcat["conflicts"][gid]=[(c["started"],)]
        reject("conflict known",dbcat=dbcat);passed+=1
        dbcat=deepcopy(cat);dbcat["conflicts"][gid]=[("2026-12-30T00:00:00Z",)]
        assert invoke(dbcat=dbcat)[0]==out;passed+=1
        key=selected[0]["source"].split(":",1)[1]+"%"
        dbcat=deepcopy(cat);meta=list(dbcat["meta"][key][0]);meta[3]="2026-12-29T13:00:00Z";dbcat["meta"][key]=[tuple(meta)]
        db=Fake(dbcat)
        with patch.object(h.sqlite3,"connect",return_value=db):
            try:h.verify_scoreboard_subset(c,path,raw,selected)
            except ValueError as error:assert "after scoring start" in str(error)
            else:raise AssertionError("late subset receipt accepted")
        assert db.closed and not any(sql==h.BODY for sql,args in db.calls);passed+=1
        later=deepcopy(rows);later[0]["date"]="2026-12-29";later[0]["game_key"]=later[0]["date"]+"|"+later[0]["away"]+"|"+later[0]["home"]
        newraw=encode(later);cc=deepcopy(c);cc["evidence"]["history"]=hashlib.sha256(newraw).hexdigest()
        reject("history date cutoff",cc=cc,blob=newraw);passed+=1
        dbcat=deepcopy(cat);dbcat["fail_on"]=h.BODY
        try:invoke(dbcat=dbcat)
        except RuntimeError:passed+=1
        else:raise AssertionError("runtime interruption converted")
    return dict(new_control_groups=passed,status="PASS",fictional_full_history_rows=3,
                selected_scoreboard_rows=2,raw_captures_verified=1,history_reports_produced=0,
                actual_source_rows=0,actual_admissions=0,model_games=0,target_results_read=0)


BASELINE_SHA256="5fa1b98a34d194add48433ec0d68fd4bf1bde374348d9d09119100890b4db9f7"

def compare_baseline(reference_bytes):
    """Compare public report/proof bytes to the exact previous research implementation."""
    import types
    assert isinstance(reference_bytes,bytes) and hashlib.sha256(reference_bytes).hexdigest()==BASELINE_SHA256
    baseline=types.ModuleType("pinned_previous_history")
    exec(compile(reference_bytes,"<pinned-previous-history>","exec"),baseline.__dict__)
    with TemporaryDirectory() as directory:
        path=Path(directory)/"opaque.bin";path.write_bytes(b"synthetic baseline snapshot, not SQLite")
        c,raw,cat,_,_,versions=fixture(path);outputs=[]
        for producer in (baseline.produce,h.produce):
            db=Fake(cat)
            with patch.object(h.sqlite3,"connect",return_value=db):
                outputs.append(producer(c,path,raw,versions["history_availability"]))
            assert db.closed
        assert outputs[0]==outputs[1]
        return dict(check_groups_passed=1,baseline_sha256=BASELINE_SHA256,
                    private_report_bytes_equal=True,private_proof_bytes_equal=True,
                    full_public_result_equal=True,fictional_history_rows=3,model_games=0)

if __name__=="__main__":print(json.dumps(run_tests(),sort_keys=True))
