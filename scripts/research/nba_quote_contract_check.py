"""Read-only retained NBA quote contract comparison; no outcomes or account reads."""
import csv,io,json,hashlib,sqlite3
from pathlib import Path
from datetime import datetime,timezone

def check(db,rawdir):
 c=sqlite3.connect(Path(db).resolve().as_uri()+'?mode=ro',uri=True);result=[]
 for f in sorted(Path(rawdir).glob('*.meta.json')):
  m=json.loads(f.read_text());b=f.with_name(f.name.replace('.meta.json','.body')).read_bytes()
  assert hashlib.sha256(b).hexdigest()==m['body_sha256'];idx={}
  def walk(x):
   if isinstance(x,list):
    for y in x:walk(y)
   elif isinstance(x,dict):
    if 'displayGroups' in x and 'startTime' in x:
     for d in x['displayGroups']:
      for market in d.get('markets',[]):
       for o in market.get('outcomes',[]):
        if 'price' in o:idx[(str(x['id']),str(market['id']),str(o['id']),str(o['price']['id']))]=(x,o['price'])
    else:
     for y in x.values():walk(y)
  walk(json.loads(b));counts={};seen=set()
  for h, in c.execute("select distinct source_sha256 from md_run_inputs where stage_path='inputs/capture_quotes.csv'"):
   data=b''.join(x[0] for x in c.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(h,)));assert hashlib.sha256(data).hexdigest()==h
   for r in csv.DictReader(io.StringIO(data.decode('utf-8-sig'))):
    if r['source_attempt_id']!=m['attempt_id']:continue
    key=tuple(r[k] for k in ['event_id','market_id','outcome_id','price_id'])
    if key in seen:continue
    seen.add(key)
    try:
     e,p=idx[key]
     assert float(r['odds_american'])==(100.0 if p['american']=='EVEN' else float(p['american']))
     assert float(r['odds_decimal'])==float(p['decimal'])
     assert not r['line'] or float(r['line'])==float(p['handicap'])
     assert datetime.fromisoformat(r['start_utc'])==datetime.fromtimestamp(e['startTime']/1000,timezone.utc)
     status='pass'
    except (KeyError,AssertionError,ValueError):status='mismatch'
    counts[status]=counts.get(status,0)+1
  result.append(dict(attempt_id=m['attempt_id'],unique_contracts=len(seen),counts=counts))
 c.close();return result
