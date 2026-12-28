"""Date-only semantics; all other CSV values traversed for framing then discarded."""
import csv
import datetime as dt
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
PIN='f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485'
HEADER='7c8dd930f10c3c91c273afb58ef18fcf010c9d1e744d4d16b72dba86623550cb'

def parse(s):
    value=s.strip()
    if not value:return None,'missing','empty'
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):
        try:return dt.date.fromisoformat(value),'valid','iso_date'
        except ValueError:return None,'invalid_calendar','iso_date'
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})',value):
        try:v=dt.datetime.fromisoformat(value.replace('Z','+00:00'))
        except ValueError:return None,'invalid_calendar','iso_timestamp'
        if v.utcoffset()!=dt.timedelta(0):return None,'non_utc_offset','iso_timestamp'
        if any((v.hour,v.minute,v.second,v.microsecond)):return None,'non_midnight','iso_timestamp'
        return v.date(),'valid','iso_utc_midnight'
    return None,'unrecognized_format','other'

class Lines:
    def __init__(self,f):self.f=f;self.record_bytes=0
    def __iter__(self):return self
    def __next__(self):
        b=self.f.readline(1048577)
        if not b:raise StopIteration
        self.record_bytes+=len(b)
        if self.record_bytes>1048576:raise ValueError('record byte bound')
        return b.decode('utf-8-sig' if self.f.tell()==len(b) else 'utf-8')

def audit(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError('source pin')
    if hashlib.sha256(raw.splitlines(keepends=True)[0]).hexdigest()!=HEADER:raise ValueError('header pin')
    stats={n:{'status':Counter(),'format':Counter(),'outer_whitespace':0,'minimum':None,'maximum':None} for n in ['Date','_date']}
    total=equal=different=incomparable=raw_equal=0
    csv.field_size_limit(1048576)
    with open(path,'rb') as f:
        lines=Lines(f);reader=csv.reader(lines,strict=True)
        names=next(reader);lines.record_bytes=0
        if len(names)!=61 or len(set(names))!=61 or names[1]!='Date' or names[58]!='_date':raise ValueError('exact schema')
        for row in reader:
            lines.record_bytes=0;total+=1
            if total>20000 or len(row)!=61:raise ValueError('row count/width bound')
            values=[row[1],row[58]];raw_equal+=values[0]==values[1]
            dates=[]
            for n,s in zip(['Date','_date'],values):
                v,status,fmt=parse(s);dates.append(v);c=stats[n]
                c['status'][status]+=1;c['format'][fmt]+=1;c['outer_whitespace']+=s!=s.strip()
                if v is not None:
                    iso=v.isoformat();c['minimum']=min(c['minimum'] or iso,iso);c['maximum']=max(c['maximum'] or iso,iso)
            if all(v is not None for v in dates):
                equal+=dates[0]==dates[1];different+=dates[0]!=dates[1]
            else:incomparable+=1
            del row,values,dates
    return dict(source_sha256=PIN,header_sha256=HEADER,records_framed=total,semantic_columns=['Date','_date'],
        exact_positions_one_based=[2,59],date_stats=stats,raw_value_pairs_equal=raw_equal,
        valid_date_pairs_equal=equal,valid_date_pairs_different=different,noncomparable_pairs=incomparable,
        date_alias_gate_passed=total>0 and equal==total,preferred_column_not_selected_by_outcomes=True,
        new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,fit_chronology_established=False,
        evidence_class='date-column integrity, no model or fit validation')

def validate(path):
    a=audit(path);assert a==audit(path)
    assert parse('2024-02-29')[0]==parse('2024-02-29T00:00:00Z')[0]
    assert parse('2/29/2024')[1]=='unrecognized_format'
    assert parse('2023-02-29')[1]=='invalid_calendar'
    assert parse('2024-02-29T01:00:00Z')[1]=='non_midnight'
    assert parse('')[1]=='missing'
    assert parse('2024-02-28')[0]!=parse('2024-02-29')[0]
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==PIN
    a['tests']=dict(deterministic=True,source_unchanged=True,date_semantic_fixtures=6)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1]),sort_keys=True,indent=2))
