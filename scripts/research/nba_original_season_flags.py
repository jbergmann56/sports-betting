"""Aggregate season/date/three raw eligibility flags; no outcome analysis."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from nba_original_date_reconciliation import PIN, HEADER, Lines, parse
POSITIONS={'Season':0,'Date':1,'Holdout_2024_25':39,'Training_Eligible':56,'Holdout_Flag':57}
FLAGS=['Holdout_2024_25','Training_Eligible','Holdout_Flag']
ALLOWED={'','0','1','0.0','1.0','False','True','false','true','FALSE','TRUE'}

def validate_values(season,flags):
    if not re.fullmatch(r'\d{4}(?:[-/]\d{2,4})?',season):raise ValueError('season category')
    if any(f not in ALLOWED for f in flags):raise ValueError('flag category')

def add(groups,key,date):
    g=groups.setdefault(key,dict(records=0,minimum=date,maximum=date))
    g['records']+=1;g['minimum']=min(g['minimum'],date);g['maximum']=max(g['maximum'],date)

def aggregate(records):
    seasons={};groups={};flag_groups={};counts={n:Counter() for n in FLAGS};total=0
    for season,date,flags in records:
        total+=1
        if total>20000:raise ValueError('row count')
        validate_values(season,flags)
        v,status,_=parse(date)
        if status!='valid':raise ValueError('date invalid')
        day=v.isoformat();add(seasons,(season,),day);add(groups,(season,*flags),day);add(flag_groups,tuple(flags),day)
        for n,value in zip(FLAGS,flags):counts[n][value]+=1
        if len(seasons)>25 or len(groups)>256 or any(len(c)>8 for c in counts.values()):raise ValueError('category bound')
    return dict(records=total,seasons=[dict(Season=k[0],**v) for k,v in sorted(seasons.items())],
        season_flag_groups=[dict(zip(['Season',*FLAGS],k),**v) for k,v in sorted(groups.items())],
        raw_flag_groups=[dict(zip(FLAGS,k),**v) for k,v in sorted(flag_groups.items())],
        raw_flag_counts=counts,excluded_records=0)

def audit(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError('source pin')
    if hashlib.sha256(raw.splitlines(keepends=True)[0]).hexdigest()!=HEADER:raise ValueError('header pin')
    def selected():
        csv.field_size_limit(1048576)
        with open(path,'rb') as f:
            lines=Lines(f);reader=csv.reader(lines,strict=True);header=next(reader);lines.record_bytes=0
            if len(header)!=61 or len(set(header))!=61 or any(header[i]!=n for n,i in POSITIONS.items()):raise ValueError('exact schema')
            for row in reader:
                lines.record_bytes=0
                if len(row)!=61:raise ValueError('row width')
                yield row[0],row[1],[row[POSITIONS[n]] for n in FLAGS]
    result=aggregate(selected())
    result.update(source_sha256=PIN,header_sha256=HEADER,semantic_columns=list(POSITIONS),
        new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,
        actual_training_membership_verified=False,fit_execution_verified=False,
        evidence_class='source season/eligibility metadata only')
    return result

def validate(path):
    a=audit(path);assert a==audit(path)
    r=aggregate([('2024-25','2024-10-22',['1','0','1']),('2024-25','2025-01-01',['1','','0'])])
    assert r['records']==2 and len(r['raw_flag_groups'])==2
    assert r['raw_flag_counts']['Training_Eligible']['']==1
    assert r['seasons'][0]['minimum']=='2024-10-22'
    for season,flags in [('unknown',['1','0','1']),('2024-25',['1','yes','1'])]:
        try:validate_values(season,flags)
        except ValueError:pass
        else:raise AssertionError('bad category accepted')
    for records in [[(str(1900+i),'2024-01-01',['0','1','0']) for i in range(26)],
                    [('2024-25','2024-01-01',[v,'1','0']) for v in sorted(ALLOWED)[:9]]]:
        try:aggregate(records)
        except ValueError:pass
        else:raise AssertionError('category bound not enforced')
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==PIN
    a['tests']=dict(deterministic=True,source_unchanged=True,mismatched_blank_flags_preserved=True,
        synthetic_group_dates=True,invalid_category_fixtures=2,category_bound_fixtures=2)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1]),sort_keys=True,indent=2))
