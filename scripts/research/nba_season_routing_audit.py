"""Static localization of calendar/declared-season compatibility. No model execution."""
import ast,hashlib,json,copy,sys
from pathlib import Path
def require(v,m):
    if not v:raise ValueError(m)
def sig(x):return ast.dump(x,include_attributes=False)
def expr(s):return ast.parse(s,mode="eval").body
def find(t,s):
    found=[n for n in ast.walk(t) if sig(n)==sig(expr(s))]
    require(len(found)==1,"changed/missing "+s);return found[0].lineno
def inspect(src):
    out={}
    for label in ("R3","R4"):
        p="legacy_models/nba_"+label.lower()+"/"
        s=src[p+"scoring_core.py"];m=json.loads(src[p+"RELEASE_HASHES.json"])
        require(hashlib.sha256(s.encode()).hexdigest()==m["scoring_core.py"],"frozen pin")
        t=ast.parse(s)
        a=[n for n in ast.walk(t) if isinstance(n,ast.Assign) and any(isinstance(v,ast.Name) and v.id=="ss" for v in n.targets)]
        require(len(a)==1 and sig(a[0].value)==sig(expr("games[0]['season']")),"declared season selector")
        check=find(t,"all(g['season']==ss for g in games)")
        transitions=[n for n in ast.walk(t) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Name) and n.value.id=="ss" and any(isinstance(v,ast.Name) and v.id=="season" for v in n.targets)]
        require(len(transitions)==1,"season state transition")
        out[label]=dict(selector_line=a[0].lineno,same_day_label_check_line=check,state_assignment_line=transitions[0].lineno,source_sha256=hashlib.sha256(s.encode()).hexdigest())
    s=src["scripts/research/nba_feature_parity_report.py"];t=ast.parse(s)
    out["research"]=dict(calendar_line=find(t,"d.year if d.month>=8 else d.year-1"),
        history_validator_line=find(t,'row["season"]==season(row["date"])'),source_sha256=hashlib.sha256(s.encode()).hexdigest())
    return out
def main():
    src=json.loads(Path(sys.argv[1]).read_text());out=inspect(src);controls={}
    for name,path,old,new,repin in [
        ("changed_declared_selector","legacy_models/nba_r3/scoring_core.py","ss=games[0]['season']","ss=games[0]['date']",True),
        ("changed_calendar_boundary","scripts/research/nba_feature_parity_report.py","d.month>=8","d.month>=9",False)]:
        alt=copy.deepcopy(src);require(old in alt[path],"control target");alt[path]=alt[path].replace(old,new,1)
        if repin:
            mp=path.rsplit("/",1)[0]+"/RELEASE_HASHES.json";m=json.loads(alt[mp]);m["scoring_core.py"]=hashlib.sha256(alt[path].encode()).hexdigest();alt[mp]=json.dumps(m)
        try:inspect(alt)
        except ValueError:controls[name]="REJECTED"
        else:raise AssertionError(name)
    print(json.dumps(dict(protocol="NBA_STATIC_SEASON_ROUTING_V1",sources=out,source_objects=len(src),negative_controls=controls,
        checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),model_execution=False,actual_metadata_comparisons=0,
        admissions=0,grades=0,untouched=0,decision="STATIC_ROUTING_DIFFERENCE_VERIFIED_POLICY_NOT_REPAIRED",
        limitation="Frozen source consumes declared history season; research gate derives a calendar label. Does not prove original execution or correctness/availability of history labels. No exception, relabeling or bypass."),indent=2))
if __name__=="__main__":main()
