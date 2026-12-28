"""Describe saved quote/cohort scope without adopting odds or certifying intake."""
import argparse,csv,io,json
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from n27_source_screen import sha,check,index,clock

def scope(board,cohort,frozen_ids):
 b=index(board,'reference_id'); c=index(cohort,'reference_id')
 listed=[r for r in cohort if r['listing']=='LISTED' and r['matchup_status']=='CONFIRMED']
 if {r['reference_id'] for r in listed}!=set(b):raise ValueError('Board/listed reference mismatch')
 ids=index(listed,'espn_id')
 if '' in ids:raise ValueError('Missing ESPN mapping')
 for r in listed:
  row=b[r['reference_id']]
  if r['matchup']!=row['away']+' @ '+row['home']:raise ValueError('Board/cohort name conflict')
 extra=sorted(set(ids)-set(frozen_ids));missing=sorted(set(frozen_ids)-set(ids))
 return dict(board_rows=len(board),cohort_rows=len(cohort),listed_confirmed=len(listed),
  state_counts=[dict(listing=k[0],matchup_status=k[1],rows=v) for k,v in sorted(Counter((r['listing'],r['matchup_status']) for r in cohort).items())],
  frozen_ids=len(frozen_ids),frozen_ids_present=len(set(frozen_ids)&set(ids)),missing_frozen_ids=missing,
  reference_event_matches=sum(r['event_id']==r['reference_id'] for r in listed),
  reference_event_conflicts=[dict(espn_id=r['espn_id'],reference_id=r['reference_id'],event_id=r['event_id'],matchup=r['matchup']) for r in listed if r['event_id']!=r['reference_id']],
  extra_games=[dict(espn_id=e,reference_id=ids[e]['reference_id'],matchup=ids[e]['matchup'],scheduled_tip=b[ids[e]['reference_id']]['tip']) for e in extra],
  source_counts=dict(Counter(r.get('source') for r in board)),
  row_capture_fields=sorted({k for r in board for k in r if any(v in k.lower() for v in ('quote','as_of','capture','observed','received','manual','timestamp'))}),
  manual_intake_verified=False,independent_quote_timing_verified=False,new_forecasts_adopted=0)

def audit(package,receipt,board,cohort):
 pb=check(Path(package).read_bytes(),'723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5')
 rb=check(Path(receipt).read_bytes(),'613e0d0b2abe427863593daaa0063e57c4aa0f282fb906feb456b308c81422a6');rec=json.loads(rb)
 bb=check(Path(board).read_bytes(),rec['files']['board_input.json']);cb=check(Path(cohort).read_bytes(),rec['files']['cohort.csv'])
 with ZipFile(io.BytesIO(pb)) as z:
  lock=json.loads(check(z.read('data/p7/lock.json'),'c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b'))
  rows=list(csv.DictReader(io.StringIO(check(z.read('data/p7/forward.csv'),lock['hashes']['forward.csv']).decode('utf-8-sig'))))
 frozen={r['espn_id'] for r in rows}
 if len(rows)!=204 or len(frozen)!=34:raise ValueError('Wrong frozen population')
 b=json.loads(bb);c=list(csv.DictReader(io.StringIO(cb.decode('utf-8-sig'))));r=scope(b,c,frozen)
 serializations=[]
 for sort in (False,True):
  for compact in (False,True):
   for newline in (False,True):
    value=json.dumps(b,sort_keys=sort,separators=(',',':') if compact else None)+('\n' if newline else '')
    if sha(value.encode())==rec['quotes_sha256']:serializations.append(dict(sort_keys=sort,compact=compact,trailing_newline=newline))
 return dict(night='2026-12-27',item='N27-2d',files=[dict(name=n,bytes=len(v),sha256=sha(v)) for n,v in [('receipt',rb),('board',bb),('cohort',cb)]],
  receipt_scope=rec['scope'],capture=rec['capture'],declared_quote=rec['first_quote_utc'],declared_quote_last=rec['last_quote_utc'],
  declared_observed=rec['observed'],declared_score=rec['score_utc'],quotes_sha256=rec['quotes_sha256'],
  quote_digest_raw_board_match=sha(bb)==rec['quotes_sha256'],quote_digest_serialization_candidates=serializations,
  declared_quote_to_source_seconds=(clock(rec['observed'])-clock(rec['first_quote_utc'])).total_seconds(),**r,
  new_outcomes_admitted=0,new_performance_computed=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('package','receipt','board','cohort','output'):p.add_argument('--'+k,required=True)
 a=p.parse_args();r=audit(a.package,a.receipt,a.board,a.cohort);Path(a.output).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
