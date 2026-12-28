"""Compare a saved follow-up source to the frozen roster without forecast replay."""
import argparse,csv,io,json
from pathlib import Path
from zipfile import ZipFile
from n27_source_screen import check,sha,index,event_check,clock

def compare(roster_rows,earlier,later):
 roster=index(roster_rows,'espn_id'); a=index(earlier,'id'); b=index(later,'id')
 checks=[]
 for eid,r in roster.items():
  if eid not in a or eid not in b:raise ValueError('Missing roster event')
  x=event_check(r,a[eid]); y=event_check(r,b[eid])
  checks.append(dict(espn_id=eid,earlier=x,later=y,changed=x!=y,
                     earlier_date=a[eid]['date'],later_date=b[eid]['date']))
 outside=[eid for eid,e in b.items() if eid not in roster and e['status']['type']['completed']]
 newoutside=[eid for eid in outside if eid not in a or not a[eid]['status']['type']['completed']]
 return dict(roster_games=len(roster),participant_matches=len(checks),
             unchanged_roster_records=sum(not x['changed'] for x in checks),
             later_roster_start_matches=sum(not x['later']['start_changes'] for x in checks),
             later_roster_finals=sum(x['later']['final'] for x in checks),
             outside_roster_finals=outside,new_outside_roster_finals=newoutside,checks=checks)

def audit(package,earlier,receipt,sources,body):
 pb=check(Path(package).read_bytes(),'723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5')
 ab=check(Path(earlier).read_bytes(),'21909974720059987df107d6dcf44e9c84ccac969d0b02269ee45fc1bf219bd2')
 rb=check(Path(receipt).read_bytes(),'613e0d0b2abe427863593daaa0063e57c4aa0f282fb906feb456b308c81422a6')
 rec=json.loads(rb);sb=check(Path(sources).read_bytes(),rec['files']['sources.json']);src=json.loads(sb)['espn_bowls.json']
 eb=check(Path(body).read_bytes(),rec['files']['espn_bowls.json'])
 if sha(eb)!=src['sha256'] or clock(src['observed'])!=clock(rec['observed']):raise ValueError('Source reference conflict')
 if not clock(rec['observed'])<clock(rec['selection_utc'])<clock(rec['score_utc']):raise ValueError('Declared chronology conflict')
 with ZipFile(io.BytesIO(pb)) as z:
  lock=json.loads(check(z.read('data/p7/lock.json'),'c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b'))
  rows=list(csv.DictReader(io.StringIO(check(z.read('data/p7/forward.csv'),lock['hashes']['forward.csv']).decode('utf-8-sig'))))
 # Each physical game has six contracts; use one representative identity after verifying consistency.
 roster_map={}
 for row in rows:
  v={k:row[k] for k in ('espn_id','away_id','home_id','start_utc')}
  if row['espn_id'] in roster_map and roster_map[row['espn_id']]!=v:raise ValueError('Inconsistent frozen identity')
  roster_map[row['espn_id']]=v
 if len(rows)!=204 or len(roster_map)!=34:raise ValueError('Wrong frozen population')
 old=json.loads(ab)['events'];new=json.loads(eb)['events'];r=compare(list(roster_map.values()),old,new)
 return dict(night='2026-12-27',item='N27-2c',source_files=[dict(name=n,bytes=len(v),sha256=sha(v)) for n,v in [('receipt',rb),('sources',sb),('body',eb)]],
   source_url=src['url'],capture=rec['capture'],observed=rec['observed'],selection_utc=rec['selection_utc'],score_utc=rec['score_utc'],previous_score=rec['previous_score'],
   receipt_declared_quote=rec['first_quote_utc'],receipt_scheduled_games=rec['scheduled_games'],receipt_model_rows=rec['model_rows'],
   earlier_source_events=len(old),later_source_events=len(new),earlier_all_finals=sum(e['status']['type']['completed'] for e in old),later_all_finals=sum(e['status']['type']['completed'] for e in new),
   **r,quarantine=[v for v in r['checks'] if v['espn_id']=='401874411'][0],archive_index_listed=False,
   independent_pregame_possession_verified=False,new_outcomes_admitted=0,old_forecasts_rescored=0,new_performance_computed=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('package','earlier','receipt','sources','body','output'):p.add_argument('--'+k,required=True)
 a=p.parse_args();r=audit(a.package,a.earlier,a.receipt,a.sources,a.body);Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:v for k,v in r.items() if k!='checks'},indent=2))
