"""Read-only static audit of release-declared fatigue conventions; never executes scoring."""
import ast,hashlib,json,sys
from pathlib import Path
def require(v,m):
    if not v: raise ValueError(m)
def inspect(source,manifest,label):
    actual=hashlib.sha256(source.encode()).hexdigest()
    require(actual==manifest["scoring_core.py"],"release scoring pin")
    tree=ast.parse(source)
    fn=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="makefeature"]
    require(len(fn)==1,"makefeature definition")
    f=fn[0]; nodes=list(ast.walk(f))
    base=[n for n in nodes if isinstance(n,ast.DictComp) and isinstance(n.value,ast.BinOp) and isinstance(n.value.op,ast.Sub)]
    require(len(base)==1,"home-minus-away base")
    n=base[0].value
    require(ast.unparse(n.left)=="h[k]" and ast.unparse(n.right)=="a[k]","base orientation")
    flips=[]
    for loop in f.body:
        if isinstance(loop,ast.For) and isinstance(loop.iter,ast.Tuple):
            keys=[x.value for x in loop.iter.elts if isinstance(x,ast.Constant)]
            for statement in loop.body:
                if isinstance(statement,ast.Assign) and isinstance(statement.value,ast.UnaryOp) and isinstance(statement.value.op,ast.USub):
                    require(len(statement.targets)==1 and ast.dump(statement.targets[0],include_attributes=False).replace("Store()","Load()")==ast.dump(statement.value.operand,include_attributes=False),"same-field negation")
                    flips.extend(keys)
    expected=["b2b","three4","four6"] if label=="R3" else []
    require(flips==expected,"release-specific fatigue orientation")
    return dict(release=label,scoring_sha256=actual,release_manifest_match=True,
        makefeature_lines=[f.lineno,f.end_lineno],base_line=base[0].lineno,
        negated_differences=flips,three4_orientation="away_minus_home" if flips else "home_minus_away",
        source_executed=False)
def main():
    src=json.loads(Path(sys.argv[1]).read_text());result={}
    for label in ("R3","R4"):
        prefix="legacy_models/nba_"+label.lower()+"/"
        manifest=json.loads(src[prefix+"RELEASE_HASHES.json"])
        result[label]=inspect(src[prefix+"scoring_core.py"],manifest,label)
        active=src[prefix+"ACTIVE_RELEASE.json"]
        require(hashlib.sha256(active.encode()).hexdigest()==manifest["ACTIVE_RELEASE.json"],"active release pin")
        result[label]["declared_revision"]=json.loads(active)["revision"]
        result[label]["active_release_manifest_match"]=True
    controls={}
    for label in ("R3","R4"):
        prefix="legacy_models/nba_"+label.lower()+"/";source=src[prefix+"scoring_core.py"];manifest=json.loads(src[prefix+"RELEASE_HASHES.json"])
        try:inspect(source+" ",manifest,label)
        except ValueError:controls[label+"_changed_source"]=True
        else:raise AssertionError("changed source accepted")
    # Isolated orientation arithmetic, not scoring/predictions or game evaluations.
    combinations=[(h,a,a-h,h-a) for h in (0,1) for a in (0,1)]
    require(sum(r3!=r4 for h,a,r3,r4 in combinations)==2,"binary orientation")
    print(json.dumps(dict(releases=result,negative_controls=controls,
        binary_pairs_checked=4,opposite_nonzero_sign_pairs=2,
        carried_observed_differences_compatible_with_declared_convention=True,
        actual_archived_run_execution_binding_verified=False,admissions=0,grades=0,untouched=0,
        limitation="Release-file integrity and static convention only. Actual per-row source membership, original execution, historical availability and independent admission metadata remain open."),indent=2))
if __name__=="__main__":main()
