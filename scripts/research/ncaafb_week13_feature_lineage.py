"""Compare retained feature values and normalization populations; never fits or scores."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import statistics
import unicodedata
import zipfile

RUN='NCAAFB_WEEK13_REPRODUCIBLE_RESEARCH_RUN_20261124.zip'
NEW='NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv'
DESC='NCAAFB_20261125_WEEK13_RECONSTRUCTED_DESCRIPTIVE_FEATURES.csv'
ARCHIVE='GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip'
RAW65='NCAAFB_WEEK13_RECOVERED_FEATURES_65.csv'
FULL69='NCAAFB_WEEK13_RECOVERED_FEATURES_FULL69_20261124.csv'
MANIFEST='NCAAFB_WEEK13_RESEARCH_RUN_MANIFEST_20261124.json'
WRITER='ncaafb_week13_scored_refresh_20261124.py'
HISTORY='NCAAFB_20261117_134423Z_WEEK12_RESEARCH/research_features/features_weeks8_12.csv'
PINS={RUN:'505a5a3555be3ae8909addd823136ed7f29b2bab515f0bfc53325b928fed462a',
 NEW:'8a414740a10765fc44a6862bf9d7d2eb864d575b434ca7684569e993e74fefba',
 DESC:'fcb880c7e2ccf6f7a11e07b26a4163566b4b5a6db1b9f1b692c915525ee7ec01',
 ARCHIVE:'d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf'}
MEMBERS={RAW65:'75e9cc0db7161dc4ee3863e8fba1aea2ed0ae38ad71a5312a8efe70ec12088ea',
 FULL69:'88b971afd5f7765164df0413c6730a3a10277ae6266b9bfe8791407846533087',
 MANIFEST:'4e899d968cfc9b633e4d8f969007e1a15e818fc8f463fd557fca8944287ab6e3',
 WRITER:'fefb3a328d80267d31f5e949eb3e02db95965d14cec1ae9f5568230f425f0d3b',
 HISTORY:'5b8e148037bed2953dd8837cd91b2cf91f8926fd93610e1bfcb090bd5943db04'}


def digest(data):return hashlib.sha256(data).hexdigest()
def read_csv(data):return list(csv.DictReader(io.StringIO(data.decode())))
def num(v):
    x=float(v)
    if not math.isfinite(x):raise ValueError('NONFINITE_FEATURE')
    return x


def index(rows,key):
    out={r[key]:r for r in rows}
    if len(out)!=len(rows) or '' in out:raise ValueError('DUPLICATE_OR_EMPTY_ID')
    return out


def canon(v):
    s=re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',v.lower()).encode('ascii','ignore').decode())
    # The two explicit aliases in the pinned original Nov24 writer; no fuzzy match.
    return {'middletennessee':'middletennesseestate','pittsburgh':'pitt'}.get(s,s)


def pfpa_from_means(row):return sum(num(row[k]) for k in ['AwayPFAvg','AwayPAAvg','HomePFavg','HomePAAvg'])/2


def compare(old_rows,full_rows,new_rows,desc_rows,history_rows):
    old=index(old_rows,'game_id');new=index(new_rows,'EventID');desc=index(desc_rows,'EventID')
    if set(old)!=set(new) or set(new)!=set(desc):raise ValueError('FEATURE_ID_SET_CONFLICT')
    pairs={(r['a'],r['h']):gid for gid,r in old.items()}
    if len(pairs)!=len(old):raise ValueError('DUPLICATE_OLD_PAIR')
    full_by_old_id={};outside=[];seen_pairs=set()
    for r in full_rows:
        pair=(canon(r['Away']),canon(r['Home']))
        if pair in seen_pairs:raise ValueError('DUPLICATE_FULL_ROSTER_PAIR')
        seen_pairs.add(pair);gid=pairs.get(pair)
        num(r['SlopeDiff']);num(r['Z'])
        if gid:
            if r['Archived Week13 GameID'] and r['Archived Week13 GameID']!=gid:raise ValueError('FULL_ROSTER_ID_CONFLICT')
            full_by_old_id[gid]=r
        else:outside.append(r)
    if set(full_by_old_id)!=set(old):raise ValueError('FULL_ROSTER_COVERAGE_CONFLICT')
    h=[num(r['SlopeDiff']) for r in history_rows if r['SlopeDiff']!='']
    raw=[num(r['slope_diff']) for r in old_rows]
    rounded69=[num(r['SlopeDiff']) for r in full_rows]
    sigma65=statistics.stdev(h+raw);sigma69=statistics.stdev(h+rounded69)
    if sigma65<=0 or sigma69<=0:raise ValueError('INVALID_REFERENCE_SCALE')
    rows=[]
    for gid in sorted(old):
        a,b,d,f=old[gid],new[gid],desc[gid],full_by_old_id[gid]
        if (a['a'],a['h'])!=(b['AwayCanonical'],b['HomeCanonical']):raise ValueError('CANONICAL_IDENTITY_CONFLICT')
        prior=num(a['slope_diff']);current=num(b['SlopeDiff_Rebuilt']);z=num(b['Z_Rebuilt']);stored=num(b['SlopeReferenceStdThroughW13'])
        if stored<=0:raise ValueError('INVALID_STORED_SCALE')
        rows.append(dict(event_id=gid,away=a['away'],home=a['home'],old_raw_slope=prior,new_raw_slope=current,
            raw_slope_delta=current-prior,old_full69_rounded_slope=num(f['SlopeDiff']),old_full69_rounded_z=num(f['Z']),
            old_full69_archived_id_raw=f['Archived Week13 GameID'] or None,
            full69_identity_join_basis='EXISTING_ID_AND_PAIR' if f['Archived Week13 GameID'] else 'EXPLICIT_CANONICAL_PAIR_TO_EXISTING_RAW65_ID_NOT_SOURCE_ID_REWRITE',
            old_pfpa=num(a['pfpa_total']),new_pfpa_from_rounded_descriptive_means=pfpa_from_means(d),
            pfpa_rounding_delta=pfpa_from_means(d)-num(a['pfpa_total']),stored_new_sigma=stored,new_z=z,
            old_population_sigma_candidate=sigma69,old_population_z_candidate=prior/sigma69,
            new_z_minus_old_population_candidate=z-prior/sigma69,
            new_z_formula_residual=z-current/stored,stored_new_sigma_minus_307_plus65_sample_sd=stored-sigma65,
            old_rounded_z_formula_residual=num(f['Z'])-num(f['SlopeDiff'])/sigma69,
            old_away_rating=num(a['away_2026_rating_w12']),old_home_rating=num(a['home_2026_rating_w12']),
            new_away_rating=None,new_home_rating=None,ratings_lineage_status='NOV25_INPUT_HAS_NO_RATING_COLUMNS',
            feature_cutoff_utc=None,feature_execution_utc=None,wager_authorized=False))
    return dict(rows=rows,coverage=dict(old_raw65_ids=len(old),new65_ids=len(new),descriptive_ids=len(desc),
        full_roster_games=len(full_rows),full_roster_matched_to_raw65=len(full_by_old_id),
        full_roster_blank_archived_ids=sum(not r['Archived Week13 GameID'] for r in full_rows),
        full_roster_blank_ids_joined_to_existing_raw65=sum(not r['Archived Week13 GameID'] for r in full_by_old_id.values()),
        outside_raw65_roster_games=len(outside)),
        normalization=dict(historical_rows=len(h),historical_plus65_n=len(h)+len(raw),historical_plus69_n=len(h)+len(rounded69),
            ddof=1,sigma_307_plus65=sigma65,sigma_307_plus69_from_rounded_roster=sigma69,
            stored_nov25_sigma_values=sorted({num(r['SlopeReferenceStdThroughW13']) for r in new_rows}),
            implied_uniform_z_relative_change=sigma69/sigma65-1,
            history_only_sample_sd=statistics.stdev(h),week13_only_sample_sd=statistics.stdev(raw),
            scope='ARITHMETIC_SOURCE_POPULATION_DIAGNOSTIC_NOT_MODEL_REFIT_OR_SELECTED_REPLACEMENT'),
        max_abs_raw_slope_delta=max(abs(r['raw_slope_delta']) for r in rows),
        max_abs_pfpa_rounding_delta=max(abs(r['pfpa_rounding_delta']) for r in rows),
        max_abs_new_z_formula_residual=max(abs(r['new_z_formula_residual']) for r in rows),
        max_abs_old_rounded_z_formula_residual=max(abs(r['old_rounded_z_formula_residual']) for r in rows),
        max_abs_stored_sigma_population_residual=max(abs(r['stored_new_sigma_minus_307_plus65_sample_sd']) for r in rows),
        max_abs_z_population_difference=max(abs(r['new_z_minus_old_population_candidate']) for r in rows),
        omitted_from65_population=[dict(matchup=r['Matchup'],rounded_slope=num(r['SlopeDiff']),archived_event_id=r['Archived Week13 GameID'] or None) for r in outside])


def audit(source_dir):
    root=Path(source_dir);raw={}
    for name,sha in PINS.items():
        b=(root/name).read_bytes()
        if digest(b)!=sha:raise ValueError('SOURCE_HASH_MISMATCH: '+name)
        raw[name]=b
    members={}
    with zipfile.ZipFile(io.BytesIO(raw[RUN])) as z:
        for n in [RAW65,FULL69,MANIFEST,WRITER]:members[n]=z.read(n)
    with zipfile.ZipFile(io.BytesIO(raw[ARCHIVE])) as z:members[HISTORY]=z.read(HISTORY)
    for name,b in members.items():
        if digest(b)!=MEMBERS[name]:raise ValueError('MEMBER_HASH_MISMATCH: '+name)
    manifest=json.loads(members[MANIFEST])
    for n in [RAW65,FULL69,WRITER]:
        if manifest['file_sha256'][n]!=MEMBERS[n]:raise ValueError('INTERNAL_MANIFEST_CONFLICT')
    writer=members[WRITER].decode()
    line="sigma=statistics.stdev([float(x['SlopeDiff']) for x in f if x['SlopeDiff']!='']+slopes)"
    if line not in writer:raise ValueError('NORMALIZATION_SOURCE_EXPRESSION_CHANGED')
    result=compare(read_csv(members[RAW65]),read_csv(members[FULL69]),read_csv(raw[NEW]),read_csv(raw[DESC]),read_csv(members[HISTORY]))
    c=result['coverage']
    if (c['old_raw65_ids'],c['new65_ids'],c['full_roster_games'],c['outside_raw65_roster_games'])!=(65,65,69,4):raise ValueError('PINNED_COVERAGE_CONFLICT')
    if result['max_abs_raw_slope_delta']>1e-12 or result['max_abs_pfpa_rounding_delta']>1e-4 or result['max_abs_new_z_formula_residual']>1e-12 or result['max_abs_old_rounded_z_formula_residual']>1e-8 or result['max_abs_stored_sigma_population_residual']>1e-12:
        raise ValueError('FEATURE_LINEAGE_TOLERANCE_FAILURE')
    result.update(source_sha256=PINS,member_sha256=MEMBERS,manifest_asof=manifest['asof'],manifest_asof_precision='DATE_ONLY_NOT_EXECUTION_RECEIPT',
        normalization_writer_line_19=line,research_state='DESCRIPTIVE_FEATURE_VALUE_LINEAGE_NOT_TIMING_OR_RELEASE_CERTIFICATION',
        source_scripts_executed=False,outcomes_joined=0,independent_timing_ready_games=0,model_authority_changed=False,actual_cash_pnl=None,modeldata_import_receipt=None)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source-dir',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();r=audit(a.source_dir)
    with Path(a.out).open('x') as f:f.write(json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+'\n')
