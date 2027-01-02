"""New review byte/coverage audit only; no new scoring or timing certification."""
import csv,json,hashlib
from pathlib import Path
from collections import Counter
P=Path('n01_review')
PINS={'review.json':'433b763c3e04144205a9b77554cb618d4204985d2087e95c11c299cac14bb97b','games.csv':'be817a57ae4f1a0fa71e922ae7f49c7fa472d7d54e07a4cabcb3af269a050579','grades.csv':'b781633ab6d67e03c50f1fdded98f25e881a1aefdca4232ccb9482adc0dbc069'}
def sha(b):return hashlib.sha256(b).hexdigest()
def parse(b):return list(csv.DictReader(b.decode('utf-8-sig').splitlines()))
def check(c,m):
 if not c:raise ValueError(m)
def audit(review,gb,grb,oldgb,oldgrb):
 check(sha(gb)==review['files']['games.csv'] and sha(grb)==review['files']['grades.csv'],'child hash mismatch')
 games,grades,og,ogr=map(parse,[gb,grb,oldgb,oldgrb])
 def idx(rows):
  d={r['espn_id']:r for r in rows};check(len(d)==len(rows),'duplicate ID');return d
 g,q,o,oq=map(idx,[games,grades,og,ogr])
 check(set(g)==set(o),'review roster changed')
 check(all(g[k]['matchup']==o[k]['matchup'] for k in g),'matchup changed')
 states=dict(Counter(r['state'] for r in games));check(states==review['states'],'state counts differ')
 check(set(q)=={k for k,r in g.items() if r['state']=='FINAL'},'grade/final IDs differ')
 check(set(oq)<=set(q),'prior final missing')
 check(all(q[k]['margin']==oq[k]['margin'] for k in oq),'prior margin changed')
 return {'games':len(g),'grades':len(q),'states':states,'prior_final_margins_unchanged':len(oq),'new_grade_ids':sorted(set(q)-set(oq)),
 'matchups_unchanged':len(g),'reported_newest_observation':max(s['observed'] for s in review['sources']),
 'reported_newest_source':max(review['sources'],key=lambda s:s['observed']),
 'source_receipt_body_chain_verified':False,'new_admissions':0,'probabilities_rescored':0,'authority_changed':False}
def inputs():
 b={n:(P/n).read_bytes() for n in PINS}
 for n,h in PINS.items():check(sha(b[n])==h,'source pin mismatch')
 old=Path('n31_review_recovery/0');r=json.loads((old/'review.json').read_text())
 ob=(old/'games.csv').read_bytes();oq=(old/'grades.csv').read_bytes()
 check(sha(ob)==r['files']['games.csv'] and sha(oq)==r['files']['grades.csv'],'prior child pin')
 return json.loads(b['review.json']),b['games.csv'],b['grades.csv'],ob,oq
if __name__=='__main__':
 r=audit(*inputs());r.update(night='2027-01-01',slot='22:00',hashes=PINS,evidence_class='new review bytes/child integrity and source-only comparison; underlying new receipt chain unverified')
 Path('docs/research/ncaafb/evidence/jan1_opening_review_20270101_2200.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
