"""Reproduce archived postseason schedules and R13 inputs without fitting."""
import ast, csv, datetime, hashlib, io, json, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scripts.research.bowl_history import SEASONS, read

ARCHIVE_SHA="01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247"

def sha(b): return hashlib.sha256(b).hexdigest()
def selected(source,names,namespace):
    tree=ast.parse(source)
    nodes=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in names]
    if {node.name for node in nodes}!=set(names): raise ValueError("missing source functions")
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"<reviewed source functions>","exec"),namespace)

def audit(root,archive,output):
    if sha(archive.read_bytes())!=ARCHIVE_SHA: raise ValueError("wrong R13 archive")
    output.mkdir(exist_ok=False)
    z=zipfile.ZipFile(archive)
    for name in ("src/sports_platform/contracts.py","src/sports_platform/models/cfb_features.py"):
        p=output/name;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(z.read(name))
    sys.path.insert(0,str(output/"src"))
    from sports_platform.models.cfb_features import compute
    receipt=json.loads((root/'research_receipt.json').read_bytes())
    source=Path("scripts/research/bowl_candidates.py").read_bytes()
    if sha(source)!=receipt["script_sha256"]: raise ValueError("candidate source differs from receipt")
    ns=dict(np=np,pd=pd,read=read,FBS={"1","12","15","151","17","18","37","4","5","8","9"},
            datetime=datetime.datetime,timezone=datetime.timezone)
    selected(Path("bowl_inputs_source.py").read_text(),["stamp","sides"],ns)
    selected(source.decode(),["schedule","features"],ns)
    observations=[];records=[];seasons=[]
    for year in SEASONS:
        for week in [*range(1,16),"post"]:
            raw=root/f"{year}_{week}.json.receipt"
            if sha(raw.read_bytes())!=receipt["sources"][raw.name]: raise ValueError("changed source receipt")
            events=read(root,year,week)
            observations.append(dict(year=year,week=week,events=len(events),
                                     receipt_sha256=sha(raw.read_bytes()),**json.loads(raw.read_bytes())))
        frame,actual=ns['schedule'](root,year)
        generated=list(ns['features'](frame,actual,output,compute))
        new=(output/f"schedule_{year}.csv").read_bytes()
        saved=(root/f"schedule_{year}.csv").read_bytes()
        if list(csv.DictReader(io.StringIO(new.decode())))!=list(csv.DictReader(io.StringIO(saved.decode()))) or sha(saved)!=receipt["files"][f"schedule_{year}.csv"]:
            raise ValueError("schedule changed")
        orig=list(csv.DictReader((root/('training.csv' if year<2023 else 'holdout.csv')).read_text().splitlines()))
        orig={r['id']:r for r in orig if int(r['year'])==year}
        if set(orig)!={r['id'] for r in generated}: raise ValueError("feature population changed")
        errors={k:0.0 for k in ("srs","slope","z","pfpa","total","margin")}
        for row in generated:
            old=orig[row['id']]
            for k in errors:
                v=float(row[k]);a=float(old[k])
                if not np.isfinite(v) or not np.isfinite(a): raise ValueError("nonfinite")
                errors[k]=max(errors[k],abs(v-a))
            if row["start"]!=old["start"] or row["cutoff"]!=old["cutoff"]: raise ValueError("timing mismatch")
        if max(errors.values())>1e-10: raise ValueError("feature mismatch")
        regular=frame[frame.completed];target=frame[~frame.completed]
        first=min(ns['stamp'](x) for x in target.start_date)
        last=max(ns['stamp'](x) for x in regular.start_date)
        if (first-last).total_seconds()<86400: raise ValueError("result lag")
        seasons.append(dict(year=year,regular_games=len(regular),postseason_games=len(target),
                            first_postseason=first.isoformat(),last_regular=last.isoformat(),
                            gap_hours=(first-last).total_seconds()/3600,errors=errors,
                            schedule_sha256=sha(saved),generated_schedule_sha256=sha(new),byte_equal=new==saved))
        records.extend(generated)
    return dict(archive_sha256=ARCHIVE_SHA,candidate_source_sha256=sha(source),
                compute_sha256=sha(z.read("src/sports_platform/models/cfb_features.py")),
                sources=observations,seasons=seasons,rows=len(records),
                training_rows=sum(r["year"]<2023 for r in records),
                holdout_rows=sum(r["year"]>=2023 for r in records),
                prospective_admissions=0,model_fits=0,
                versions=dict(numpy=np.__version__,pandas=pd.__version__),
                limitation="All original source observations are retrospective. Scheduled event starts do not prove actual completion times.")

if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3])),indent=2,allow_nan=False))
