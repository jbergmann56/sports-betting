"""Local golden and corruption checks against recovered external artifacts."""
import csv
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--evaluator',type=Path,default=Path(__file__).with_name('ncaafb_shadow_v3_outcomes.py'))
parser.add_argument('--source-dir',type=Path,required=True)
parser.add_argument('--settlements',type=Path,required=True)
parser.add_argument('--audit',type=Path,required=True)
parser.add_argument('--verification-ledger',type=Path,required=True)
args=parser.parse_args()
script=args.evaluator
settlements=args.settlements
audit=args.audit
def run(path):
    return subprocess.run([sys.executable,str(script),'--source-dir',str(args.source_dir),
        '--settlements',str(path),'--audit',str(audit),'--verification-ledger',str(args.verification_ledger),'--require-primary-complete'],capture_output=True,text=True)
r=run(settlements)
assert r.returncode==0,r.stderr
d=json.loads(r.stdout)
assert d['matched_games']==61 and d['primary_verified_games']==61
assert d['secondary_only_games']==0
assert d['primary_verified_cohort']==d['full_cohort_exploratory']
assert d['full_cohort_exploratory']['outcomes']['PUSH']==4
assert abs(d['full_cohort_exploratory']['shadow']['logloss']-0.8693440674764848)<1e-12
assert abs(d['conditional_paired_metrics']['challenger']['brier']-0.24891463220782095)<1e-12
with settlements.open(newline='') as f: original=list(csv.DictReader(f))
with tempfile.TemporaryDirectory(prefix='shadow-eval-check-') as temp:
    for kind in ['duplicate','score_conflict','identity_conflict','missing']:
        rows=[dict(x) for x in original]
        if kind=='duplicate': rows.append(dict(rows[0]))
        elif kind=='score_conflict': rows[0]['AwayFinal']=str(int(rows[0]['AwayFinal'])+1)
        elif kind=='identity_conflict': rows[0]['EventID']='wrong-event'
        elif kind=='missing': rows.pop()
        p=Path(temp)/(kind+'.csv')
        with p.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(original[0]));w.writeheader();w.writerows(rows)
        r=run(p)
        assert r.returncode!=0,kind+' unexpectedly passed'
print('5/5 checks passed: golden cohort, duplicate ID, score conflict, identity conflict, missing game')
