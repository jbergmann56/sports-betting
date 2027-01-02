"""Static fatigue-window/common-contract audit. Never imports or executes model code."""
import ast,copy,hashlib,json,sys
from pathlib import Path

def require(ok,message):
    if not ok: raise ValueError(message)
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def tree(s): return ast.parse(s)
def function(s,name):
    found=[n for n in tree(s).body if isinstance(n,ast.FunctionDef) and n.name==name]
    require(len(found)==1,"missing/ambiguous function "+name)
    return found[0]
def expression(s): return ast.dump(ast.parse(s,mode="eval").body,include_attributes=False)
def same(node,s): return ast.dump(node,include_attributes=False)==expression(s)
def require_expr(node,s):
    matches=[n for n in ast.walk(node) if same(n,s)]
    require(len(matches)==1,"missing/changed declared expression: "+s)
    return matches[0].lineno
def inspect(src):
    releases={}
    for label in ("R3","R4"):
        base="legacy_models/nba_"+label.lower()+"/"
        manifest=json.loads(src[base+"RELEASE_HASHES.json"])
        for file in ("scoring_core.py","nba.py"):
            require(sha(src[base+file])==manifest[file],"frozen pin "+label+"/"+file)
        core=src[base+"scoring_core.py"]; snap=function(core,"snapshot")
        calls=[n for n in ast.walk(snap) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="dict"]
        require(len(calls)==1,"snapshot dict")
        values={k.arg:k.value for k in calls[0].keywords}
        for key,expected in (
            ("three4","int(sum((day-x).days<=3 for x in t['dates'])>=2)"),
            ("four6","int(sum((day-x).days<=5 for x in t['dates'])>=3)")):
            require(key in values and same(values[key],expected),"window "+key)
        prune=require_expr(tree(core),"[v for v in t['dates'] if (day-v).days<=5]")
        loop=require_expr(tree(core),"sorted(bydate.items())")
        cutoff=require_expr(function(src[base+"nba.py"],"score"),"max(dates)>=cutoff")
        releases[label]=dict(three4=dict(prior_count_threshold=2,maximum_day_lag_inclusive=3,line=values["three4"].lineno),
            four6=dict(prior_count_threshold=3,maximum_day_lag_inclusive=5,line=values["four6"].lineno),
            dates_retention_line=prune,history_sorted_line=loop,history_date_rejection_line=cutoff,
            core_sha256=sha(core),entry_sha256=sha(src[base+"nba.py"]),manifest_pins_checked=2)
    normal=src["scripts/research/nba_prospective_normalization.py"]; nf=function(normal,"normalize")
    segment_line=require_expr(nf,"dict(home_b2b=common_b2b[0],away_b2b=common_b2b[1],games_home=None,games_away=None)")
    count_line=require_expr(nf,'(team_counts["games_home"]+team_counts["games_away"])/2')
    evaluator=src["scripts/research/nba_prospective_evaluation.py"]; ef=function(evaluator,"segments")
    stage_line=require_expr(ef,'"BOTH_BELOW_20" if max(h,a)<20 else "BOTH_AT_LEAST_20" if min(h,a)>=20 else "MIXED"')
    fatigue_line=require_expr(ef,'"EQUAL_B2B" if hb==ab else "UNEQUAL_B2B"')
    read_fields=sorted({n.args[0].value for n in ast.walk(ef) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
        and n.func.attr=="get" and isinstance(n.func.value,ast.Name) and n.func.value.id=="features"
        and n.args and isinstance(n.args[0],ast.Constant)})
    require(read_fields==["away_b2b","games_away","games_home","home_b2b"],"common segment fields")
    parity=src["scripts/research/nba_feature_parity_report.py"]; hf=function(parity,"history")
    season_line=require_expr(function(parity,"season"),"d.year if d.month>=8 else d.year-1")
    counts_line=require_expr(hf,'{side:sum(row["season"]==current and candidate[side] in (row["away"],row["home"]) for row in rows) for side in ("away","home")}')
    scope_line=require_expr(hf,"min(counts.values())<10")
    flow_line=require_expr(function(src["scripts/research/nba_verified_admission_flow.py"],"verify_one"),'f.derive_team_counts(candidate,blobs["history"])')
    return dict(releases=releases,frozen_pins_checked=4,
        common_contract=dict(normalizer_segments_line=segment_line,normalizer_average_check_line=count_line,
            evaluator_stage_line=stage_line,evaluator_fatigue_line=fatigue_line,evaluator_fields=read_fields,
            season_boundary_month=8,season_definition_line=season_line,current_season_count_line=counts_line,
            minimum_current_season_games_supported=10,minimum_scope_line=scope_line,checked_flow_count_call_line=flow_line,
            three4_four6_evaluation_segments_declared=False),
        limitation="Static declared rules only. Strictly prior history is a required precondition, not independently authenticated availability. No actual game metadata was derived; no model/scorer code executed.")

def main():
    src=json.loads(Path(sys.argv[1]).read_text());positive=inspect(src);controls={}
    mutations=[
        ("changed_frozen_byte","legacy_models/nba_r3/scoring_core.py",lambda s:s+" ",False),
        ("missing_three4","legacy_models/nba_r4/scoring_core.py",lambda s:s.replace("three4=int(","removed_three4=int(",1),True),
        ("changed_window_boundary","legacy_models/nba_r3/scoring_core.py",lambda s:s.replace("(day-x).days<=3","(day-x).days<3",1),True),
        ("changed_common_stage_threshold","scripts/research/nba_prospective_evaluation.py",lambda s:s.replace("max(h,a)<20","max(h,a)<21",1),False)]
    for name,path,mutate,repin in mutations:
        changed=copy.deepcopy(src);changed[path]=mutate(changed[path])
        require(changed[path]!=src[path],"ineffective control")
        if repin:
            mp=path.rsplit("/",1)[0]+"/RELEASE_HASHES.json";m=json.loads(changed[mp]);m["scoring_core.py"]=sha(changed[path]);changed[mp]=json.dumps(m)
        try: inspect(changed)
        except ValueError: controls[name]="REJECTED"
        else: raise AssertionError("control accepted "+name)
    result=dict(protocol="NBA_STATIC_FATIGUE_WINDOW_CONTRACT_V1",**positive,
        source_identities={p:sha(s) for p,s in sorted(src.items())},negative_controls=controls,
        source_objects=len(src),negative_controls_rejected=len(controls),actual_metadata_derived=0,
        source_BLOBs_read=0,outcomes_read=0,admissions=0,grades=0,certified_untouched=0)
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":main()
