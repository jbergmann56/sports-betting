"""N21-2d original active packet integrity, coverage and recorded chronology.

No model execution, outcome scoring or historical timing certification.
"""
import argparse,csv,hashlib,json,math
from collections import Counter
from datetime import datetime
from datetime import timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

RECEIPT='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17'
P7_FORWARD='4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9'
VERSION='NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220'
def require(x,msg):
    if not x: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def dt(s): return datetime.fromisoformat(s.replace('Z','+00:00'))
def readcsv(path):
    with path.open(encoding='utf-8-sig') as file: return list(csv.DictReader(file))
def implied(s):
    if s=='EVEN': return .5
    v=float(s)
    require(v<=-100 or v>=100,'Invalid American price')
    return abs(v)/(abs(v)+100) if v<0 else 100/(100+v)
def analyze(receipt,params,forward,excluded,quotes,historical,december,old):
    require(receipt['version']==params['version']==VERSION,'Release identity')
    require(receipt['production']==params['production']=='NO','Research authority')
    require(dt(receipt['feature_cutoff'])<dt(receipt['start'])<=dt(receipt['frozen'])<=dt(receipt['sealed']),'Freeze chronology')
    def unique(rows,key):
        result={r[key]:r for r in rows}
        require(len(result)==len(rows),'Duplicate event identity')
        return result
    f=unique(forward,'espn_id');ex=unique(excluded,'espn_id');prior={r['espn_id']:r for r in old}
    require(not(set(f)&set(ex)),'Forward/excluded overlap')
    require(set(f)<=set(prior),'Unexpected locked event')
    require(len({r['event_id'] for r in forward+excluded})==len(f)+len(ex),'Duplicate provider identity')
    for i,r in f.items():
        o=prior[i]
        for key in ['event_id','away_id','home_id']:
            require(r[key]==o[key],'Locked participant/provider conflict')
        require(dt(r['start_utc'])==dt(o['start_utc']),'Locked start conflict')
    require(all(r['status']=='FORECAST' and r['production']=='NO' and r['release']==VERSION for r in forward),'Forward state')
    require(all(r['status']=='BLOCKED_REPEAT_POSTSEASON' and r['production']=='NO' and r['release']==VERSION for r in excluded),'Excluded state')
    qkeys=[(r['event_id'],r['market'],r['side']) for r in quotes]
    require(len(set(qkeys))==len(qkeys),'Duplicate quote')
    expected={('Moneyline','Away'),('Moneyline','Home'),('Spread','Away'),('Spread','Home'),('Total','Over'),('Total','Under')}
    require(set(r['event_id'] for r in quotes)==set(r['event_id'] for r in forward+excluded),'Quote population')
    index={}
    for q in quotes:
        index.setdefault(q['event_id'],{})[(q['market'],q['side'])]=q
    residuals=[];quotes_before_seal=0;quotes_after_p7=0
    for r in forward+excluded:
        group=index[r['event_id']]
        require(set(group)==expected,'Quote contract coverage')
        for q in group.values():
            require(dt(q['start_utc'])==dt(r['start_utc']),'Quote start conflict')
            require(dt(receipt['feature_cutoff'])<dt(q['snapshot_as_of_utc'])<=dt(q['received_utc'])<=dt(receipt['frozen'])<=dt(receipt['sealed'])<dt(r['start_utc']),'Quote/freeze/start chronology')
            require(q['live']=='0' and q['quote_status']=='OFFERED_PREGAME','Quote support state')
            quotes_before_seal+=1
            quotes_after_p7+=dt(q['snapshot_as_of_utc'])>dt('2026-12-20T04:48:29.002828+00:00')
        a=implied(group[('Moneyline','Away')]['odds_american']);b=implied(group[('Moneyline','Home')]['odds_american'])
        residuals.append(abs(a/(a+b)-float(r['book_win'])))
        require(residuals[-1]<1e-12,'Stored no-vig reference differs')
        require(float(r['book_margin'])==-float(group[('Spread','Away')]['line']),'Stored spread reference differs')
    probabilities=[float(r[k+'_win']) for r in forward for k in ['r1','strength','active']]
    require(all(math.isfinite(p) and 0<=p<=1 for p in probabilities),'Invalid stored win scalar')
    hist=unique(historical,'id')
    require(all(dt(r['cutoff'])<dt(r['start']) for r in historical),'Historical cutoff order')
    require(set(int(r['year']) for r in historical).isdisjoint(params['years']),'Declared training/test years overlap')
    return {'analysis':'N21-2d active packet source and chronology','release':VERSION,'production':'NO',
      'feature_cutoff':receipt['feature_cutoff'],'frozen':receipt['frozen'],'sealed':receipt['sealed'],
      'declared_training_rows':params['training_rows'],'declared_training_years':params['years'],
      'historical_rows':len(hist),'historical_year_counts':dict(sorted(Counter(r['year'] for r in historical).items())),
      'historical_declared_cutoffs':sorted({r['cutoff'] for r in historical}),
      'historical_recorded_order_pass':len(historical),'december_rows_unscored_this_run':len(december),
      'locked_games':len(prior),'forward_games':len(f),'excluded_games':len(ex),
      'locked_missing_forward':sorted(set(prior)-set(f)),'excluded_outside_p7':sorted(set(ex)-set(prior)),
      'forward_gate_counts':dict(Counter(r['pp_reference'] for r in forward)),
      'all_gate_counts':dict(Counter(r['pp_reference'] for r in forward+excluded)),
      'stored_binary_win_scalars':len(probabilities),'quote_rows':len(quotes),'quote_games':len(index),
      'quote_recorded_order_pass':quotes_before_seal,'quote_rows_after_p7_seal':quotes_after_p7,
      'quote_snapshots':sorted({r['snapshot_as_of_utc'] for r in quotes}),
      'quote_received':sorted({r['received_utc'] for r in quotes}),
      'capture_attempts':sorted({r['source_attempt_id'] for r in quotes}),
      'native_body_hashes_unrecovered':sorted({r['raw_sha256'] for r in quotes}),
      'max_no_vig_reference_residual':max(residuals),
      'first_start':min(r['start_utc'] for r in forward),
      'lead_from_seal_to_first_start_seconds':(min(dt(r['start_utc']) for r in forward)-dt(receipt['sealed'])).total_seconds(),
      'source_code_pins':receipt['source_code'],'other_dependency_pins':{k:receipt[k] for k in ['source','history','r1_sha256','code']},
      'new_outcome_games':0,'prospective_admissions':0,'models_fit':0,
      'limits':['Recorded timing only; no independent forecast possession or feature/training availability certification.',
      'Native quote response and exact runtime/input dependencies remain unverified.',
      '119 historical and 8 December rows inventoried only; no paired outcome analysis repeated.',
      '31 stored forecasts belong to a separate unapproved research release and later quote snapshot.',
      'Declared training years/274 rows do not prove original training membership or construction.']}
def audit(root='active_originals',prior='new_sources/phase7/forward.csv'):
    p=Path(root);raw=(p/'receipt.json').read_bytes();require(sha(raw)==RECEIPT,'Receipt pin');r=json.loads(raw)
    for name,pin in r['files'].items():require(sha((p/name).read_bytes())==pin,'Payload pin: '+name)
    require(r['model_sha256']==r['files']['parameters.json'],'Model/parameter binding')
    old=Path(prior);require(sha(old.read_bytes())==P7_FORWARD,'P7 forward pin')
    result=analyze(r,json.loads((p/'parameters.json').read_bytes()),*[readcsv(p/n) for n in ['forward.csv','excluded.csv','quote_evidence.csv','historical.csv','december.csv']],readcsv(old))
    result['receipt_sha256']=sha(raw);result['payload_hashes']=r['files'];result['matching_payloads']=len(r['files'])
    result['native_capture']=native_audit(p,readcsv(p/'quote_evidence.csv'))
    result['native_body_hashes_unrecovered']=[]
    result['limits'][1]='Selected native body/IDs/prices and recorded Date/Age clocks verified; exact runtime/input dependencies remain unverified.'
    return result
def native_audit(root,quotes):
    p=Path(root)/'native';body=(p/'0001.body').read_bytes();meta=json.loads((p/'0001.meta.json').read_bytes())
    require(sha(body)==meta['body_sha256'] and len(body)==meta['body_bytes'],'Native body integrity')
    server=parsedate_to_datetime(meta['response_headers']['Date']);age=int(meta['response_headers']['Age'])
    require(server==dt(meta['server_date_utc']) and age==meta['cdn_age_seconds'],'Native header clock')
    require(server-timedelta(seconds=age)==dt(meta['snapshot_as_of_utc']),'Native derived snapshot')
    events={e['id']:e for group in json.loads(body) for e in group['events']}
    require(len(events)==meta['event_count']==len({q['event_id'] for q in quotes}),'Native event population')
    lookup={}
    for e in events.values():
        for group in e['displayGroups']:
            for market in group['markets']:
                for outcome in market['outcomes']:
                    lookup[(e['id'],market['id'],outcome['id'],outcome['price']['id'])]=outcome['price']
    for q in quotes:
        require(q['raw_sha256']==sha(body) and q['source_attempt_id']==meta['attempt_id'],'Native quote binding')
        require(q['quote_source']==meta['url'] and dt(q['snapshot_as_of_utc'])==dt(meta['snapshot_as_of_utc']) and dt(q['received_utc'])==dt(meta['received_utc']),'Native quote clock/source')
        require(int(dt(q['start_utc']).timestamp()*1000)==events[q['event_id']]['startTime'],'Native start')
        price=lookup.get((q['event_id'],q['market_id'],q['outcome_id'],q['price_id']))
        require(price is not None,'Native quote IDs')
        require(implied(price['american'])==implied(q['odds_american']),'Native American price')
        if q['line']:require(float(q['line'])==float(price['handicap']),'Native line')
    return {'matched_quotes':len(quotes),'events':len(events),'body_sha256':sha(body),'body_bytes':len(body),
      'metadata_sha256':sha((p/'0001.meta.json').read_bytes()),'manifest_sha256':sha((p/'manifest.json').read_bytes()),
      'server_date_utc':meta['server_date_utc'],'cdn_age_seconds':age,
      'snapshot_as_of_utc':meta['snapshot_as_of_utc'],'received_utc':meta['received_utc'],
      'scope':'Selected attempt0001 only; other three capture attempts not audited.'}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',default='active_originals');parser.add_argument('--prior',default='new_sources/phase7/forward.csv');parser.add_argument('--output',required=True);a=parser.parse_args()
    with open(a.output,'x') as f:json.dump(audit(a.root,a.prior),f,indent=2,sort_keys=True);f.write('\n')
