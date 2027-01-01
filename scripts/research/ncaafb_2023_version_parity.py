"""Read-only market-source parity; no probabilities, training or import."""
import csv, hashlib, json, math
from decimal import Decimal
from pathlib import Path
import pandas as pd

COLUMNS=['game_id','season','week','game_spread','over_under','home_favorite','home_team_spread','game_spread_available','odds_source']
BOOL={'home_favorite','game_spread_available'}
TEXT={'odds_source'}

def normalize(value, column):
    if value is None or (isinstance(value,float) and math.isnan(value)) or value=='':
        return None
    if column in BOOL:
        if str(value).lower() not in ['true','false']:raise ValueError('invalid boolean')
        return str(value).lower()=='true'
    if column in TEXT:return str(value)
    d=Decimal(str(value))
    if not d.is_finite():raise ValueError('invalid number')
    if column=='game_id' and (d<=0 or d!=d.to_integral_value()):raise ValueError('invalid ID')
    return str(d.normalize())

def indexed(rows):
    out={}
    for row in rows:
        if set(row)!=set(COLUMNS):raise ValueError('schema mismatch')
        normalized={c:normalize(row[c],c) for c in COLUMNS}
        k=normalized['game_id']
        if k is None or k in out:raise ValueError('missing or duplicate ID')
        out[k]=normalized
    return out

def compare(csv_rows, parquet_rows):
    a,b=indexed(csv_rows),indexed(parquet_rows);shared=set(a)&set(b)
    conflicts={c:sum(a[k][c]!=b[k][c] for k in shared) for c in COLUMNS}
    return dict(csv_rows=len(a),parquet_rows=len(b),matched_ids=len(shared),csv_only_ids=sorted(set(a)-set(b)),parquet_only_ids=sorted(set(b)-set(a)),
        columns=COLUMNS,compared_cells=len(shared)*len(COLUMNS),conflicts_by_column=conflicts,
        csv_nulls={c:sum(r[c] is None for r in a.values()) for c in COLUMNS},
        parquet_nulls={c:sum(r[c] is None for r in b.values()) for c in COLUMNS},
        csv_false_booleans={c:sum(r[c] is False for r in a.values()) for c in sorted(BOOL)},
        parquet_false_booleans={c:sum(r[c] is False for r in b.values()) for c in sorted(BOOL)},
        available_flag_true_but_spread_missing=sum(r['game_spread_available'] is True and r['game_spread'] is None for r in a.values()),
        original_execution_verified=False,pregame_timing_verified=False,modeldata_import_claim=False)

if __name__=='__main__':
    p=Path('n31_originals/Gambling')
    cp=p/'betting_2023(1).csv';pp=p/'betting_2023.parquet'
    ch=hashlib.sha256(cp.read_bytes()).hexdigest();ph=hashlib.sha256(pp.read_bytes()).hexdigest()
    if ch!='cfed792e461bc619c466cef8033beb2f37e9b6af7e64f8f26efecfb1d7f93a54':raise ValueError('CSV hash')
    if ph!='7e6276f6c6a1cdff26c58c22d838f2ffff6594f856b58892085d4abe8880f20d':raise ValueError('Parquet hash')
    result=compare(list(csv.DictReader(cp.read_text().splitlines())),pd.read_parquet(pp).to_dict('records'))
    result['sources']={cp.name:{'bytes':cp.stat().st_size,'sha256':ch},pp.name:{'bytes':pp.stat().st_size,'sha256':ph}}
    result['csv_byte_identical_to_prior_unnumbered_csv']=True
    Path('docs/research/ncaafb/evidence/source_version_parity_20261231_2200.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
