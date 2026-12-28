"""Compare original receipt identities and initial review states, without execution."""
import argparse,hashlib,json
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime

def sha(b):return hashlib.sha256(b).hexdigest()
def checked(path,pin):
 b=Path(path).read_bytes()
 if sha(b)!=pin:raise ValueError('Hash mismatch')
 return b

def compare(a,b):
 if a['release']!=b['release'] or a['model_sha256']!=b['model_sha256']:raise ValueError('Release/model mismatch')
 return dict(inputs={k:dict(earlier=a['inputs'][k],verified=b['inputs'][k],same=a['inputs'][k]==b['inputs'][k]) for k in a['inputs']},
             outputs={k:dict(earlier=a['outputs'][k],verified=b['outputs'][k],same=a['outputs'][k]==b['outputs'][k]) for k in a['outputs']})

def reviews(initial,later,lock):
 for d in (initial,later):
  if d['lock']!=lock or d['version']!='NCAAFB_P7_JOINT_TILT_20261219_V1' or d['production']!='NO':raise ValueError('Wrong review identity')
  if sum(d['states'].values())!=34 or d['settled_sides']!=0 or d['markets']:raise ValueError('Unexpected review population/results')
 if initial['observations'] or len(later['observations'])!=1:raise ValueError('Unexpected observation coverage')
 if datetime.fromisoformat(initial['checked'])>=datetime.fromisoformat(later['observations'][0]['observed']):raise ValueError('Reversed declared chronology')
 return dict(initial_checked=initial['checked'],initial_states=initial['states'],initial_observations=0,later_checked=later['checked'],later_states=later['states'],
             settled_sides=0,observation_pointer=later['observations'][0],games_pins=[initial['hashes']['games.csv'],later['hashes']['games.csv']],independent_possession_verified=False)

def audit(package,early,initial,later,prose):
 checked(package,'723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5')
 eb=checked(early,'4c013c8395d7674669dc2cf37ee65a623437854a76d613e490877a03978bbea3')
 ib=checked(initial,'0c7065ae8c768c59a44477970361b7efa1e150fd9e2767892402f33dc2656a17')
 lb=checked(later,'6caed8e0339d9e7b3864119c97d57417a0837c6b0041692931f50f1deacc1d52')
 pr=checked(prose,'577c813a78edc515115f3fa56e3a978f84b26502b5bd012968ce52971f2fa416')
 with ZipFile(package) as z:
  vb=z.read('data/p6verified_receipt.json')
  if sha(vb)!='03804f0ae0dc08335a9c24dd9e028ee104aa3f4acd2aebee0ab81f480890f257':raise ValueError('Wrong verified receipt')
  lock=sha(z.read('data/p7/lock.json'))
 e=json.loads(eb);v=json.loads(vb)
 return dict(night='2026-12-27',item='N27-1c',source_files=[dict(name=n,bytes=len(b),sha256=sha(b)) for n,b in [('earlier_receipt',eb),('initial_review',ib),('later_review',lb),('audit_prose',pr)]],
             p6_declared_clocks=dict(earlier_started=e['started'],earlier_finished=e['finished'],verified_started=v['started'],verified_finished=v['finished']),
             receipt_comparison=compare(e,v),p7_reviews=reviews(json.loads(ib),json.loads(lb),lock),
             source_observation_body_recovered=False,original2023_tuples_recovered=False,model_or_metrics_payloads_redownloaded=False,performance_recomputed=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('package','early','initial','later','prose','output'):p.add_argument('--'+k,required=True)
 a=p.parse_args();r=audit(a.package,a.early,a.initial,a.later,a.prose);Path(a.output).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
