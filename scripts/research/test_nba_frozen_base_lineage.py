"""Synthetic base-lineage content/schema controls;no real cohort evaluation."""
from copy import deepcopy
import csv,hashlib,io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import nba_frozen_base_lineage as s

def blob(rows,head=s.HEADERS):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=head);w.writeheader();w.writerows(rows);return out.getvalue().encode()

def fixture():
    rows=[dict(game_key="2026-10-01|A|H",date="2026-10-01",season="2026/2027",away="A",home="H",
        away_score="100",home_score="105",source="FROZEN_V27_MASTER",original_game_id="NBA-1",
        holdout_flag="False",market_model_eligible="False")]
    raw=blob(rows)
    descriptor=dict(repository="synthetic/repo",path="base.csv",commit="a"*40,recorded_commit_utc="2026-11-12T22:07:32Z",
        blob_sha=s.blob_id(raw),bytes=len(raw),sha256=s.sha(raw))
    return rows,raw,descriptor

def run_tests():
    count=0;rows,raw,d=fixture();base=s.authenticate_base(raw,d)
    result=s.compare(base,base,"2026-12-17")
    assert result["status"]=="EXACT_BASE_ROWS_CONFIRMED" and result["non_ESPN_exact_matches"]==1 and result["compared_model_input_fields"]==7;count+=1
    saved=deepcopy((rows,raw,d));s.compare(base,base,"2026-12-17");assert (rows,raw,d)==saved;count+=1
    for key,value in (("sha256","d"*64),("blob_sha","d"*40),("bytes",len(raw)+1),("commit","bad"),("recorded_commit_utc","2026-11-12T22:07:32")):
        changed=deepcopy(d);changed[key]=value
        try:s.authenticate_base(raw,changed)
        except ValueError:count+=1
        else:raise AssertionError("bad descriptor passed")
    try:s.authenticate_base(raw+b" ",d)
    except ValueError:count+=1
    else:raise AssertionError("altered raw base passed")
    decimal=deepcopy(base);decimal[0]["away_score"]="100.0"
    rr=s.compare(base,decimal,"2026-12-17");assert rr["non_ESPN_exact_matches"]==0 and rr["status"]=="SEMANTIC_INPUTS_ONLY";count+=1
    flag=deepcopy(base);flag[0]["holdout_flag"]="True"
    rr=s.compare(base,flag,"2026-12-17");assert rr["status"]=="SEMANTIC_INPUTS_ONLY" and rr["differing_columns"]=={"holdout_flag":1};count+=1
    changed=deepcopy(base);changed[0]["home_score"]="106"
    assert s.compare(base,changed,"2026-12-17")["status"]=="PARTIAL_OR_UNMATCHED";count+=1
    missing=deepcopy(base);missing[0]["game_key"]="foreign"
    rr=s.compare(base,missing,"2026-12-17")
    assert rr["non_ESPN_missing_keys"]==1 and rr["compared_model_input_fields"]==0 and rr["candidate_model_input_fields"]==7;count+=1
    espn=deepcopy(base);espn[0]["source"]="ESPN_SCOREBOARD:"+"a"*16
    rr=s.compare(base,base+espn,"2026-12-17");assert rr["non_ESPN_rows"]==1 and rr["ESPN_rows_not_source_reaudited"]==1;count+=1
    for mode in ("empty","duplicate","schema","width","date","score","negative","fractional"):
        altered=deepcopy(rows);head=s.HEADERS
        if mode=="empty":altered=[]
        elif mode=="duplicate":altered*=2
        elif mode=="schema":head=list(reversed(head))
        elif mode=="date":altered[0]["date"]="2026-10-xx"
        elif mode=="score":altered[0]["away_score"]="nan"
        elif mode=="negative":altered[0]["away_score"]="-1"
        elif mode=="fractional":altered[0]["away_score"]="100.5"
        data=blob(altered,head)
        if mode=="width":data+=b"short,row\n"
        try:s.parse(data)
        except ValueError:count+=1
        else:raise AssertionError("invalid history passed:"+mode)
    try:s.compare(base,base,"2026-10-01")
    except ValueError:count+=1
    else:raise AssertionError("same-day history passed")
    assert s.source_label("ESPN_SCOREBOARD:"+"a"*16)=="ESPN_SCOREBOARD" and s.source_label("https://www.espn.com/nba/game/_/gameId/1")=="ESPN_GAME_URL";count+=1
    class Cursor:
        def __init__(self,rows):self.rows=rows
        def fetchall(self):return self.rows
    class Fake:
        def __init__(self,mode=None):self.mode=mode;self.calls=[];self.closed=False
        def execute(self,sql,args=()):
            self.calls.append((sql,args))
            if sql=="pragma query_only=on":return Cursor([])
            if self.mode=="read_error":raise RuntimeError("simulated read failure")
            if sql==s.RUNS:
                assert args==("inputs/nba_history_through_2026-10-01.csv",s.sha(raw))
                values=[("run-a","2026-12-17T10:00:00Z","2026-12-17T11:00:00Z")]
                if self.mode=="missing_run":values=[]
                if self.mode=="duplicate_run":values*=2
                return Cursor(values)
            if sql==s.META:
                assert args==(s.sha(raw),)
                values=[(len(raw),"2026-12-17T10:30:00Z","synthetic input")]
                if self.mode=="bad_length":values=[(len(raw)+1,values[0][1],values[0][2])]
                if self.mode=="late_registration":values=[(len(raw),"2026-12-17T12:00:00Z",values[0][2])]
                if self.mode=="duplicate_metadata":values*=2
                return Cursor(values)
            raise AssertionError("unexpected SQL")
        def close(self):self.closed=True
    with TemporaryDirectory(prefix="nba-base-lineage-") as temp:
        path=Path(temp)/"opaque.bin";path.write_bytes(b"synthetic snapshot, not SQLite")
        expected=s.sha(path.read_bytes())
        def invoke(mode=None,descriptor=d,pin=expected):
            db=Fake(mode)
            try:
                with patch.object(s.sqlite3,"connect",return_value=db) as connect:
                    out=s.audit(path,pin,raw,raw,descriptor,"inputs/nba_history_through_2026-10-01.csv","2026-12-17")
                    assert connect.call_args.kwargs=={"uri":True} and connect.call_args.args[0].endswith("?mode=ro&immutable=1")
                return out
            finally:
                if db.calls:assert db.closed
        assert invoke()["source_run_references"]==1;count+=1
        for mode in ("missing_run","duplicate_run","bad_length","late_registration","duplicate_metadata"):
            try:invoke(mode)
            except ValueError:count+=1
            else:raise AssertionError("invalid scoped metadata passed")
        descriptor=deepcopy(d);descriptor["recorded_commit_utc"]="2026-12-18T00:00:00Z"
        try:invoke(descriptor=descriptor)
        except ValueError:count+=1
        else:raise AssertionError("base availability after input passed")
        try:invoke(pin="d"*64)
        except ValueError:count+=1
        else:raise AssertionError("wrong snapshot passed")
        try:invoke("read_error")
        except RuntimeError:count+=1
        else:raise AssertionError("read failure hidden")
    return dict(check_groups_passed=count,synthetic_base_rows=1,model_games_evaluated=0,certified_untouched=0)
