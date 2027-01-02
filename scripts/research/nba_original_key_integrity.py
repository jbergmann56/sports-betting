"""Exact source-key metadata only; never publish individual identities."""
import csv
import hashlib
import json
from collections import Counter,defaultdict
from pathlib import Path
from nba_original_date_reconciliation import PIN, HEADER, Lines
FIELDS={'Season':0,'Date':1,'Away':2,'Home':3,'Game_Key':4,'Physical_Game_ID':47,
        'Holdout_2024_25':39,'Training_Eligible':56,'Holdout_Flag':57}
KINDS=('Game_Key','Physical_Game_ID','Date_Away_Home','Season_Date_Away_Home')

def summarize(records):
    counts={k:Counter() for k in KINDS};parts={k:{'development':set(),'holdout':set()} for k in KINDS}
    missing=Counter();whitespace=Counter();partition_rows=Counter();maps=defaultdict(lambda:defaultdict(set));n=0
    for r in records:
        n+=1
        if n>20000:raise ValueError('record bound')
        for name in FIELDS:
            v=r[name]
            if len(v)>512 or any(ord(c)<32 or ord(c)==127 for c in v):raise ValueError('invalid key component')
            missing[name]+=not v.strip();whitespace[name]+=v!=v.strip()
        flags=(r['Holdout_2024_25'],r['Training_Eligible'],r['Holdout_Flag'])
        if flags==('False','True','False'):part='development'
        elif flags==('True','False','True'):part='holdout'
        else:raise ValueError('partition flags changed')
        partition_rows[part]+=1
        keys={'Game_Key':(r['Game_Key'],),'Physical_Game_ID':(r['Physical_Game_ID'],),
              'Date_Away_Home':tuple(r[k] for k in ('Date','Away','Home')),
              'Season_Date_Away_Home':tuple(r[k] for k in ('Season','Date','Away','Home'))}
        valid={k:v for k,v in keys.items() if all(x.strip() for x in v)}
        for k,v in valid.items():counts[k][v]+=1;parts[k][part].add(v)
        for a,b in [('Game_Key','Physical_Game_ID'),('Physical_Game_ID','Game_Key'),
                    ('Game_Key','Date_Away_Home'),('Date_Away_Home','Game_Key')]:
            if a in valid and b in valid:maps[a+'__to__'+b][valid[a]].add(valid[b])
    result={}
    for k,c in counts.items():
        result[k]=dict(unique_nonempty_keys=len(c),duplicate_groups=sum(v>1 for v in c.values()),
            duplicate_excess=sum(v-1 for v in c.values()),records_with_missing_component=n-sum(c.values()),
            development_unique=len(parts[k]['development']),holdout_unique=len(parts[k]['holdout']),
            cross_partition_intersection=len(parts[k]['development']&parts[k]['holdout']))
    return dict(records=n,partition_records=partition_rows,missing_components=missing,
        outer_whitespace_components=whitespace,key_checks=result,
        mapping_conflict_source_keys={k:sum(len(v)>1 for v in m.values()) for k,m in sorted(maps.items())},
        unique_mapping_pairs={k:sum(len(v) for v in m.values()) for k,m in sorted(maps.items())})

def audit(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError('source pin')
    if hashlib.sha256(raw.splitlines(keepends=True)[0]).hexdigest()!=HEADER:raise ValueError('header pin')
    def selected():
        csv.field_size_limit(1048576)
        with open(path,'rb') as f:
            lines=Lines(f);reader=csv.reader(lines,strict=True);header=next(reader);lines.record_bytes=0
            if len(header)!=61 or len(set(header))!=61 or any(header[i]!=k for k,i in FIELDS.items()):raise ValueError('exact schema')
            for row in reader:
                lines.record_bytes=0
                if len(row)!=61:raise ValueError('row width')
                yield {k:row[i] for k,i in FIELDS.items()}
    a=summarize(selected());a.update(source_sha256=PIN,header_sha256=HEADER,semantic_columns=list(FIELDS),
        excluded_records=0,new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,
        provider_identity_authenticated=False,actual_fit_membership_verified=False,
        evidence_class='exact source-internal key integrity and partition separation')
    return a

def validate(path):
    a=audit(path);assert a==audit(path)
    r=dict(Season='2024/2025',Date='2024-10-22',Away='A',Home='H',Game_Key='k',Physical_Game_ID='p',
           Holdout_2024_25='False',Training_Eligible='True',Holdout_Flag='False')
    duplicate=summarize([r,r]);assert duplicate['key_checks']['Game_Key']['duplicate_excess']==1
    h=dict(r,Holdout_2024_25='True',Training_Eligible='False',Holdout_Flag='True')
    assert summarize([r,h])['key_checks']['Game_Key']['cross_partition_intersection']==1
    assert summarize([r,dict(r,Physical_Game_ID='q')])['mapping_conflict_source_keys']['Game_Key__to__Physical_Game_ID']==1
    assert summarize([dict(r,Game_Key='')])['key_checks']['Game_Key']['records_with_missing_component']==1
    w=summarize([r,dict(r,Game_Key=' k')]);assert w['key_checks']['Game_Key']['unique_nonempty_keys']==2 and w['outer_whitespace_components']['Game_Key']==1
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==PIN
    a['tests']=dict(deterministic=True,source_unchanged=True,key_integrity_fixtures=5)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1]),sort_keys=True,indent=2))
