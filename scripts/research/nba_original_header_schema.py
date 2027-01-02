"""Decode only the first bounded logical CSV record; never inspect rows."""
import csv
import hashlib
import io
import json
import re
from pathlib import Path
PIN='f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485'
LIMIT=65536
ALIASES={'date':{'date','game_date','gamedate'},'season':{'season','season_id','season_year'},
         'home':{'home','home_team','hometeam'},'away':{'away','away_team','awayteam'},
         'game_id':{'game_id','gameid','event_id','eventid'}}

class HeaderSchemaError(ValueError):
    def __init__(self,details):
        super().__init__('empty/duplicate field')
        self.details=details

def normalize(s):return re.sub(r'[^a-z0-9]+','_',s.strip().lower()).strip('_')

def header(stream,limit=LIMIT):
    raw=b''
    while len(raw)<=limit:
        part=stream.readline(limit-len(raw)+1)
        if not part or not part.endswith(b'\n') or len(raw)+len(part)>limit:
            raise ValueError('missing newline or byte bound')
        raw+=part
        try:
            rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True))
        except csv.Error as e:
            if 'unexpected end of data' in str(e):continue
            raise ValueError('malformed header') from e
        if len(rows)!=1 or not rows[0] or len(rows[0])>512:raise ValueError('record/field bound')
        names=rows[0];normal=[normalize(n) for n in names]
        if any(not n for n in normal) or len(set(normal))!=len(normal):
            raise HeaderSchemaError(dict(header_sha256=hashlib.sha256(raw).hexdigest(),header_bytes=len(raw),
                header_fields=len(names),column_names=names,empty_normalized_positions=[i+1 for i,n in enumerate(normal) if not n],
                duplicate_normalized_names=sorted({n for n in normal if normal.count(n)>1}),
                duplicate_exact_names=sorted({n for n in names if names.count(n)>1})))
        return raw,names
    raise ValueError('header bound')

def audit(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    if h.hexdigest()!=PIN:raise ValueError('source pin')
    try:
        with open(path,'rb') as f:raw,names=header(f);offset=f.tell()
    except HeaderSchemaError as e:
        return dict(source_sha256=PIN,status='blocked_schema_validation',failure=str(e),
            header_diagnostics=e.details,role_mapping_withheld=True,rows_decoded=0,
            new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,
            fit_chronology_established=False,evidence_class='bounded original header failed schema gate')
    candidates={role:[n for n in names if normalize(n) in aliases] for role,aliases in ALIASES.items()}
    return dict(source_sha256=PIN,header_sha256=hashlib.sha256(raw).hexdigest(),header_bytes=len(raw),
        header_fields=len(names),column_names=names,candidate_roles=candidates,
        ambiguous_roles=[k for k,v in candidates.items() if len(v)>1],missing_roles=[k for k,v in candidates.items() if not v],
        header_stream_end_offset=offset,rows_decoded=0,row_dtypes_inferred=False,
        data_date_coverage_verified=False,season_encoding_verified=False,
        fit_chronology_established=False,new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,
        evidence_class='pinned original CSV header schema only')

def validate(path):
    a=audit(path);assert a==audit(path)
    stream=io.BytesIO(b'Date,Home,Away\nprivate,row,values\n')
    assert header(stream)[1]==['Date','Home','Away'] and stream.tell()==15
    assert header(io.BytesIO(b'"Game\nDate",Home,Away\nsecret\n'))[1]==['Game\nDate','Home','Away']
    for b,lim in [(b'A,A\n',LIMIT),(b'"bad\n',LIMIT),(b'abcdef\n',3)]:
        try:header(io.BytesIO(b),lim)
        except ValueError:pass
        else:raise AssertionError('negative fixture accepted')
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==PIN
    a['tests']=dict(deterministic=True,source_unchanged=True,positive_header_fixtures=2,
        negative_header_fixtures=3,no_second_record_decoded=True)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1]),sort_keys=True,indent=2))
