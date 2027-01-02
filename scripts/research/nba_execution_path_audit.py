"""Static declared producer path audit only; never imports or executes model code."""
import ast,json,hashlib,sys
from pathlib import Path
def require(ok,m):
    if not ok:raise ValueError(m)
def function(raw,name):
    return next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name)
def audit(s):
    pipeline=s["gambling/pipeline/nba.py"];fm=s["gambling/models/nba/fullmarket.py"];common=s["gambling/pipeline/common.py"]
    run=function(fm,"run_frozen")
    calls=[(ast.unparse(n.func),n.lineno) for n in ast.walk(run) if isinstance(n,ast.Call)]
    verify=[i for c,i in calls if c=="verify_release"];execute=[i for c,i in calls if c=="subprocess.run"]
    require(len(verify)==len(execute)==1 and verify[0]<execute[0],"verify before subprocess")
    require('"code_uncommitted_changes": git_dirty()' in pipeline,"manifest dirty field")
    require("return fm.run_frozen(\"R3\"" in s["gambling/models/nba/r3_legacy.py"],"R3 launcher")
    require("return fm.run_frozen(\"R4\"" in s["gambling/models/nba/r4_legacy.py"],"R4 launcher")
    dirty=function(common,"git_dirty")
    raw=ast.get_source_segment(common,dirty)
    require("--untracked-files=no" in raw and '"gambling", "legacy_models"' in raw,"dirty scope")
    require("scorer or r4.run_frozen_scorer" in pipeline and "r3_scorer(quotes_json, history) if r3_scorer" in pipeline,"callable overrides")
    require('("Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P")' in pipeline and "fm.feature_snapshot(" in pipeline,"feature replay comparison")
    return dict(source_files=len(s),default_adapter_routes=2,shared_launcher_verified_before_subprocess=True,
        launcher_verify_line=verify[0],launcher_subprocess_line=execute[0],
        manifest_worktree_field="code_uncommitted_changes",dirty_scope_tracked_roots=["gambling","legacy_models"],
        untracked_files_included=False,callable_scorer_override_points=2,feature_snapshot_is_separate_replay=True,
        feature_snapshot_compared_prediction_fields=3,feature_snapshot_failures_nonblocking=True,
        actual_manifest_values_inspected=False,actual_default_route_used_verified=False,actual_execution_authenticated=False)
def main():
    src=json.loads(Path(sys.argv[1]).read_text());result=audit(src);controls={}
    for name,path,old,new in (("missing_manifest_dirty_field","gambling/pipeline/nba.py","code_uncommitted_changes","removed_field"),
        ("missing_launcher_verification","gambling/models/nba/fullmarket.py","src = verify_release(model, release_dir)","src = unverified_release(model, release_dir)")):
        changed=dict(src);require(old in changed[path],"control target")
        changed[path]=changed[path].replace(old,new,1)
        try:audit(changed)
        except ValueError:controls[name]=True
        else:raise AssertionError(name)
    result.update(ref="a49a4a255f3df1a775e8b55cc466081980d8decd",
        source_sha256={p:hashlib.sha256(v.encode()).hexdigest() for p,v in src.items()},
        negative_controls=controls,scorer_executed=False,admissions=0,grades=0,untouched=0,
        limitation="Static declared path/guards only. Need archived manifest values, default-launcher execution evidence and local-file identities; original fitting/history availability and private admission remain open.")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
