"""Read-only audit of archived raw versus normalized quotes. No acquisition or scoring."""
import csv,json,hashlib,re
from pathlib import Path
from decimal import Decimal,InvalidOperation
from datetime import datetime,timezone
from zoneinfo import ZoneInfo

def number(v):
    if v is None or str(v).strip() in ('','x'):raise ValueError('missing numeric quote')
    s=str(v).strip();s='100' if s.upper()=='EVEN' else s
    try:d=Decimal(s)
    except InvalidOperation as e:raise ValueError('invalid numeric quote') from e
    if not d.is_finite():raise ValueError('nonfinite quote')
    return d

def event_contracts(event):
    competitors=event['competitors'];away=[c for c in competitors if c['home'] is False];home=[c for c in competitors if c['home'] is True]
    if len(away)!=1 or len(home)!=1:raise ValueError('ambiguous event orientation')
    who={'A':away[0],'H':home[0]};out={}
    for group in event['displayGroups']:
        for m in group.get('markets',[]):
            if m.get('key') not in ['2W-HCAP','2W-12','2W-OU']:continue
            period=m.get('period',{})
            if period.get('description')!='Game' or period.get('main') is not True or period.get('live') is not False:continue
            if m.get('status')!='O':raise ValueError('market not open')
            for o in m['outcomes']:
                key=(m['key'],o['type'])
                if key in out:raise ValueError('duplicate main contract')
                if o.get('status')!='O':raise ValueError('outcome not open')
                if m['key']!='2W-OU':
                    if o['type'] not in who or o.get('competitorId')!=who[o['type']]['id']:raise ValueError('competitor-side conflict')
                elif o['type'] not in ['O','U']:raise ValueError('unsupported total side')
                price=number(o['price'].get('american'));line=None if m['key']=='2W-12' else number(o['price'].get('handicap'))
                out[key]={'odds':price,'line':line,'market_id':str(m['id']),'outcome_id':str(o['id']),'price_id':str(o['price']['id'])}
    expected={('2W-HCAP','A'),('2W-HCAP','H'),('2W-12','A'),('2W-12','H'),('2W-OU','O'),('2W-OU','U')}
    if not set(out)<=expected:raise ValueError('unsupported contract')
    return out,away[0]['name'],home[0]['name']

MAP=[('2W-HCAP','A','AwaySpreadOdds','AwaySpread'),('2W-HCAP','H','HomeSpreadOdds','HomeSpread'),('2W-12','A','AwayML',None),('2W-12','H','HomeML',None),('2W-OU','O','OverOdds','Total'),('2W-OU','U','UnderOdds','Total')]
def compare(event,row):
    raw,a,h=event_contracts(event);diff=[]
    for field,value in [('Away',a),('Home',h)]:
        if re.sub(r'\s*\(#[0-9]+\)','',row[field]).strip()!=re.sub(r'\s*\(#[0-9]+\)','',value).strip():diff.append({'field':field,'raw':value,'normalized':row[field]})
    start=datetime.fromtimestamp(event['startTime']/1000,timezone.utc).astimezone(ZoneInfo('America/Chicago')).strftime('%Y-%m-%d %H:%M')
    supplied=datetime.fromisoformat(row['KickoffCT'])
    if supplied.tzinfo is None:supplied=supplied.replace(tzinfo=ZoneInfo('America/Chicago'))
    normalized_start=supplied.astimezone(ZoneInfo('America/Chicago')).strftime('%Y-%m-%d %H:%M')
    if normalized_start!=start:diff.append({'field':'KickoffCT','raw':start,'normalized':row['KickoffCT']})
    for market,side,pricefield,linefield in MAP:
        if (market,side) not in raw:
            if row[pricefield].strip() not in ('','x'):diff.append({'field':pricefield,'raw':'MISSING','normalized':row[pricefield]})
            continue
        for f,rawfield in [(pricefield,'odds')]+([(linefield,'line')] if linefield else []):
            if number(row[f])!=raw[(market,side)][rawfield]:diff.append({'field':f,'side':side,'raw':str(raw[(market,side)][rawfield]),'normalized':row[f]})
    return diff

def audit(root):
    result=[];man=[]
    for folder,rawpath in [('nov02_production_feature_rebuild','inputs/raw_bovada_response.json'),('nov08_week11_rollforward','raw_bovada.json')]:
        r=root/folder;events=json.loads((r/rawpath).read_text())[0]['events'];rows=list(csv.DictReader((r/'inputs/quoted_lines.csv').open()));raw={str(x['id']):x for x in events}
        if len(raw)!=len(events) or len({x['EventID'] for x in rows})!=len(rows):raise ValueError('duplicate event IDs')
        if set(raw)!={x['EventID'] for x in rows}:raise ValueError('unmatched event IDs')
        diffs=[];contract_ids=[];missing=[];price_count=0;line_count=0
        for row in rows:
            e=raw[row['EventID']];dd=compare(e,row)
            if dd:diffs.append({'event_id':row['EventID'],'differences':dd})
            cc,_,_=event_contracts(e)
            price_count+=len(cc);line_count+=sum(x['line'] is not None for x in cc.values())
            for m,side,pf,lf in MAP:
                if (m,side) not in cc:missing.append({'event_id':row['EventID'],'market':m,'side':side,'normalized_missing':row[pf].strip() in ('','x')})
            contract_ids.extend((row['EventID'],m,s,x['market_id'],x['outcome_id'],x['price_id']) for (m,s),x in cc.items())
        digest=hashlib.sha256(json.dumps(sorted(contract_ids),separators=(',',':')).encode()).hexdigest()
        result.append({'cohort':folder,'events':len(events),'contracts':price_count,'price_comparisons':price_count,'line_comparisons':line_count,'missing_contracts':missing,'name_comparisons':2*len(events),'start_comparisons':len(events),'event_set_exact':True,'matching_events':len(rows)-len(diffs),'differences':diffs,'contract_identity_digest_sha256':digest,'independent_capture_receipt':False})
        for p in [r/rawpath,r/'inputs/quoted_lines.csv']:
            man.append({'path':str(p.relative_to(root)),'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    return {'night':'2026-12-25','checkpoint':'2026-12-26 03:00 Central','cohorts':result,'sources':man,'new_probabilities':0,'new_performance_evaluations':0,'limits':['No raw-response capture timestamp proof','Explicit competitor home flags; only (#rank) suffix and whitespace removed in name comparison','EVEN normalized to +100; no missing values filled','Only archived open main Game markets compared; no live odds acquired']}
if __name__=='__main__':
    r=audit(Path('n25e_inputs'));Path('n25f_result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
