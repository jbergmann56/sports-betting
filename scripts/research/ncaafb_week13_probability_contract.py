"""Copy pinned Week13 research snapshots into the probability contract; no scorer."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

VERSION = 'NCAAFB-W13-PROBABILITY-ADAPTER-v1'
SHADOW = 'NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119'
WORKBOOK = 'NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx'
QUOTES = 'NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv'
FEATURES = 'NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv'
MANIFEST = 'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json'
HASHES = {WORKBOOK:'0e873d78adaa29db99759b6bb7419aaf9234fd69bb740df47c7b341ae085ddd4',
          QUOTES:'54820950c4680281e0ff34db20d3125b5b81503839b0a4e50a2cf3c1ea553d6c',
          FEATURES:'8a414740a10765fc44a6862bf9d7d2eb864d575b434ca7684569e993e74fefba',
          MANIFEST:'85a745eb7fc6a7e4975a747b5f0965ac3a24ecaac835e36130327655e99645b8'}
ALIASES = {'Boston College @ Miami (FL)':'Boston College @ Miami Florida',
           'New Mexico State @ Middle Tennessee':'New Mexico State @ Middle Tennessee State',
           'Marshall @ Louisiana-Monroe':'Marshall @ UL Monroe','UCF @ Colorado':'Central Florida @ Colorado',
           'Louisiana @ Georgia State':'UL Lafayette @ Georgia State',
           'Sam Houston @ Florida International':'Sam Houston State @ Florida International'}
MODELS = {
 'Key-aware Shadow v3':('Key-aware coherent slope',SHADOW,'SHADOW'),
 'W8+ Spread Champion v2':('Spread partial pooling','NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028','CHAMPION'),
 'Frozen Continuous v1':('Continuous slope','FROZEN-CONTINUOUS-v1-20261023','CHALLENGER'),
 'Shared W8+ ML':('Existing W8+ moneyline','EXISTING-W8PLUS-ML-UNCHANGED','SHARED_COMPONENT'),
 'Existing OU Research':('Existing PFPA totals','EXISTING-OU-RESEARCH-UNCHANGED','SHARED_COMPONENT')}
FEATURE_ALIASES = {'App State @ South Alabama':'Appalachian State @ South Alabama',
    'North Dakota State @ San José State':'North Dakota State @ San Jose State',
    "Sacramento State @ Hawai'i":'Sacramento State @ Hawaii',
    'Boston College @ Miami':'Boston College @ Miami (FL)',
    'UConn @ Wyoming':'Connecticut @ Wyoming',
    'Southern Miss @ Old Dominion':'Southern Mississippi @ Old Dominion'}


def digest(data): return hashlib.sha256(data).hexdigest()


def number(v):
    if isinstance(v,bool) or not math.isfinite(float(v)):
        raise ValueError('INVALID_NUMBER')
    return float(v)


def vector(values):
    ps=[number(p) for p in values]
    if any(not 0 <= p <= 1 for p in ps) or abs(sum(ps)-1)>1e-10:
        raise ValueError('INVALID_VECTOR')
    return ps


def start_utc(value):
    if isinstance(value,(int,float)):
        # Modern Excel dates use the 1899-12-30 epoch (the 1900 leap-year quirk is outside this cohort).
        dt=(datetime(1899,12,30)+timedelta(days=number(value))).replace(microsecond=0)
    else:
        dt=datetime.strptime(value,'%Y-%m-%d %I:%M %p')
    return dt.replace(tzinfo=ZoneInfo('America/Chicago')).astimezone(timezone.utc).isoformat()


def quote_values(q,market,side):
    away=side=='Away'
    if market=='Spread': return number(q['spread'])*(1 if away else -1), number(q['aspo' if away else 'hspo'])
    if market=='Moneyline':
        price=q['aml' if away else 'hml']
        return None,number(price) if price else None
    if market=='Total': return number(q['total']),number(q['over' if side=='Over' else 'under'])
    raise ValueError('UNKNOWN_MARKET')


def build_records(rows,quotes,features,hashes):
    qb={q['away']+' @ '+q['home']:q for q in quotes}
    if len(qb)!=len(quotes): raise ValueError('DUPLICATE_QUOTE')
    fb={r['EventID']:r for r in features}
    if len(fb)!=len(features): raise ValueError('DUPLICATE_FEATURE')
    seen=set(); identities={}; id_matchups={}; groups=defaultdict(list); output=[]; used_quotes=set()
    bundle=digest(json.dumps(hashes,sort_keys=True).encode())
    for i,r in enumerate(rows,2):
        label=r['Model']; market=r['Market']; side=r['Side']; matchup=r['Matchup']
        if label not in MODELS or (market,side) not in {('Spread','Away'),('Spread','Home'),('Moneyline','Away'),('Moneyline','Home'),('Total','Over'),('Total','Under')}:
            raise ValueError('UNKNOWN_MODEL_OR_SIDE')
        if market != ('Moneyline' if label=='Shared W8+ ML' else 'Total' if label=='Existing OU Research' else 'Spread'):
            raise ValueError('MODEL_MARKET_CONFLICT')
        if r['Production approved']!='NO': raise ValueError('UNEXPECTED_AUTHORIZATION')
        start=start_utc(r['Kickoff CT / ISO']); eid=str(r['Event ID']) if r['Event ID'] is not None else None
        identity=(eid,start)
        if matchup in identities and identities[matchup]!=identity: raise ValueError('IDENTITY_CONFLICT')
        if eid is not None and eid in id_matchups and id_matchups[eid]!=matchup: raise ValueError('EVENT_ID_REUSED')
        identities[matchup]=identity
        if eid is not None: id_matchups[eid]=matchup
        key=(matchup,label,side)
        if key in seen: raise ValueError('DUPLICATE_MODEL_SIDE')
        seen.add(key); groups[matchup].append((label,side))
        game='derived:roster:'+digest((start+'|'+matchup).encode())[:24]
        q=qb.get(ALIASES.get(matchup,matchup)); f=fb.get(eid)
        if eid is not None and f is None: raise ValueError('MISSING_ARCHIVED_FEATURE_ID')
        if f:
            feature_matchup=f['Away']+' @ '+f['Home']
            feature_matchup=FEATURE_ALIASES.get(feature_matchup,feature_matchup)
            if ALIASES.get(feature_matchup,feature_matchup)!=ALIASES.get(matchup,matchup):
                raise ValueError('FEATURE_IDENTITY_CONFLICT')
        line=r['Line (Nov25)']; price=r['Odds (Nov25)']; p=r['P(win)']; conditional=r['Conditional P(win)']
        if q is None:
            if r['Scoring status']!='NO_SNAPSHOT_QUOTE' or any(v is not None for v in [line,price,p,conditional]): raise ValueError('MISSING_QUOTE_CONFLICT')
        else:
            used_quotes.add(ALIASES.get(matchup,matchup))
            expected=quote_values(q,market,side)
            if (line,price)!=expected or r['Scoring status']=='NO_SNAPSHOT_QUOTE': raise ValueError('QUOTE_CONFLICT')
            if price is None:
                if any(v is not None for v in [p,conditional]) or r['Scoring status']!='UNSCORED': raise ValueError('MISSING_PRICE_CONFLICT')
            elif abs(price)<100 or not float(price).is_integer(): raise ValueError('INVALID_PRICE')
            if line is not None and not (2*number(line)).is_integer(): raise ValueError('INVALID_LINE_GRID')
            if f is None: raise ValueError('QUOTED_GAME_WITHOUT_FEATURES')
        board_start=datetime.fromisoformat(q['kickoff']).astimezone(timezone.utc).isoformat() if q else None
        start_conflict=board_start is not None and board_start!=start
        feature_start=f.get('KickoffUTC') if f else None
        feature_start_comparison='NOT_COMPARED'
        if feature_start and board_start:
            feature_start_comparison='AGREES' if datetime.fromisoformat(feature_start.replace('Z','+00:00')).astimezone(timezone.utc).isoformat()==board_start else 'CONFLICT'
        family,release,role=MODELS[label]
        record=dict(probability_record_id=game+':'+label+':'+side.upper(), event_id=eid,
            research_game_key=game, identity_status='ARCHIVED_PROVIDER_ID' if eid else 'PROVIDER_ID_UNRESOLVED',
            matchup=matchup,sport='NCAAFB',market=market.upper(),selection=side.upper(),line=line,
            american_price=price,implied_break_even=None if price is None else (abs(price)/(abs(price)+100) if price<0 else 100/(price+100)),
            start_time_utc=None if start_conflict else start,source_kickoff_raw=r['Kickoff CT / ISO'],
            workbook_start_as_ct_candidate_utc=start,quote_board_start_utc=board_start,
            source_feature_kickoff_utc_raw=feature_start,feature_board_start_status=feature_start_comparison,
            start_time_basis='SOURCE_START_CONFLICT_UNRESOLVED' if start_conflict else 'SAVED_CT_ROSTER_CONVERSION_NOT_CAPTURE_TIME',
            quote_as_of_utc=None,score_as_of_utc=None,feature_cutoff_utc=None,
            timing_status=['QUOTE_TIME_UNKNOWN','FEATURE_CUTOFF_UNVERIFIED','SCORE_TIME_UNKNOWN'],
            bookmaker='BOVADA_SOURCE_DECLARED_NOT_NATIVE_RECEIPT',quote_id=None,
            line_source=QUOTES if q else None,quote_key_kind='DERIVED_SNAPSHOT_KEY' if q else 'NO_SNAPSHOT_QUOTE',
            model_label=label,model_family=family,model_release_id=release,model_role=role,
            source_identity_basis='PRIOR_RECOVERY_MAPPING_NOT_NEW_RELEASE_CERTIFICATION',scorer_version=None,adapter_version=VERSION,
            input_bundle_id=bundle,input_hash=hashes[WORKBOOK],feature_status='ARCHIVED_FEATURE_ROW' if f else 'FEATURE_ROW_UNAVAILABLE',
            input_status='TIMING_UNVERIFIED' if q else 'NO_SNAPSHOT_QUOTE',p_win=None,p_push=None,p_loss=None,
            p_win_given_decisive=None,probability_status='UNSUPPORTED',probability_reason='NO_SNAPSHOT_QUOTE' if q is None else 'NO_EMITTED_ESTIMATE_SELECTIVE_SOURCE',
            archived_probability=p,archived_conditional_probability=conditional,original_tier=r['Original tier'],
            source_scoring_status=r['Scoring status'],source_reason=r['Reason'],source_model_ev=r['Model EV'],
            source_conditional_ev=r['Conditional EV'],source_production_approved=r['Production approved'],
            eligibility_status='BLOCKED',eligibility_reason='RESEARCH_ONLY_NO_OPERATIONAL_AUTHORIZATION',wager_authorized=False,
            research_state='EXPLORATORY',approval_state='UNREVIEWED',comparison_cohort_id='W13_SAVED_69_ROSTER',
            settlement_status='NOT_JOINED',actual_outcome=None,source_workbook=WORKBOOK,source_sheet='All Model Sides',source_row=i)
        if q and price is not None: record['quote_id']='derived:'+digest(json.dumps([hashes[QUOTES],matchup,market,side,line,price]).encode())
        if q and price is None:
            record.update(input_status='MISSING_MARKET_SIDE_PRICE',quote_key_kind='MISSING_MARKET_SIDE_PRICE',probability_reason='MISSING_MARKET_SIDE_PRICE')
        if start_conflict: record['timing_status'].append('SOURCE_START_CONFLICT_UNRESOLVED')
        if conditional is not None:
            if p is not None or not 0<=number(conditional)<=1: raise ValueError('CONDITIONAL_CONFLICT')
            record.update(p_win_given_decisive=conditional,probability_reason='PUSH_PROBABILITY_UNAVAILABLE')
        if p is not None:
            if label=='Key-aware Shadow v3':
                ps=vector([p,r['P(push) — shadow'],r['P(loss) — shadow']])
            elif market=='Moneyline' or line is not None and not float(line).is_integer():
                ps=vector([p,0,1-number(p)])
            else: raise ValueError('UNQUALIFIED_INTEGER_PROBABILITY')
            if line is not None and not float(line).is_integer() and ps[1]!=0: raise ValueError('HALF_POINT_PUSH')
            record.update(p_win=ps[0],p_push=ps[1],p_loss=ps[2],probability_status='SUPPORTED',probability_reason='ARCHIVED_VECTOR_TIMING_UNVERIFIED')
        output.append(record)
    expected_pairs={(label,side) for label in MODELS for side in (['Over','Under'] if label=='Existing OU Research' else ['Away','Home'])}
    if any(set(v)!=expected_pairs for v in groups.values()): raise ValueError('INCOMPLETE_GAME_RECORDS')
    if used_quotes!=set(qb): raise ValueError('UNMATCHED_QUOTE')
    # Validate the frozen Shadow pair without recomputing or normalizing either vector.
    for matchup in groups:
        pair=[r for r in output if r['matchup']==matchup and r['model_label']=='Key-aware Shadow v3']
        a,b=sorted(pair,key=lambda r:r['selection'])
        if a['probability_status']=='SUPPORTED' and (a['p_win'],a['p_push'],a['p_loss'])!=(b['p_loss'],b['p_push'],b['p_win']):
            raise ValueError('OPPOSITE_VECTOR_CONFLICT')
    for r in list(output):
        if r['model_label']!='W8+ Spread Champion v2': continue
        c=dict(r); c.update(probability_record_id=r['research_game_key']+':Challenger 2:'+r['selection'],
            model_label='Challenger 2',model_family='Unidentified',model_role='CHALLENGER',model_release_id=None,
            source_identity_basis='NO_DISTINCT_RELEASE_IDENTIFIED',p_win=None,p_push=None,p_loss=None,p_win_given_decisive=None,
            archived_probability=None,archived_conditional_probability=None,probability_status='UNSUPPORTED',
            probability_reason='MISSING_RELEASE_ID',original_tier=None,source_scoring_status=None,source_reason=None,
            source_model_ev=None,source_conditional_ev=None,source_production_approved=None,source_row=None,
            source_sheet=None,source_workbook=None)
        output.append(c)
    return sorted(output,key=lambda r:(r['workbook_start_as_ct_candidate_utc'],r['research_game_key'],r['model_label'],r['selection']))


def project(source_dir):
    root=Path(source_dir)
    for name,sha in HASHES.items():
        if digest((root/name).read_bytes())!=sha: raise ValueError('SOURCE_HASH_MISMATCH: '+name)
    manifest=json.loads((root/MANIFEST).read_text())
    if manifest['model_id']!=SHADOW: raise ValueError('RELEASE_CONFLICT')
    import openpyxl
    w=openpyxl.load_workbook(root/WORKBOOK,read_only=True,data_only=True)
    it=iter(w['All Model Sides'].values); headers=next(it); rows=[dict(zip(headers,r)) for r in it]; w.close()
    with (root/QUOTES).open() as f: quotes=list(csv.DictReader(f))
    with (root/FEATURES).open() as f: features=list(csv.DictReader(f))
    if (len(rows),len(quotes),len(features),len({r['Matchup'] for r in rows}))!=(690,50,65,69): raise ValueError('FROZEN_COVERAGE_CONFLICT')
    records=build_records(rows,quotes,features,HASHES)
    game_rows=[r for r in records if r['model_label']=='Key-aware Shadow v3' and r['selection']=='AWAY']
    return dict(adapter_version=VERSION,input_hashes=HASHES,manifest_release_id=SHADOW,
        manifest_freeze_utc=manifest['freeze_created_utc'],research_state='EXPLORATORY_TIMING_UNVERIFIED',
        counts=dict(games=69,records=len(records),quoted_games=50,missing_quote_games=19,missing_provider_id_games=4,
            probability_status=dict(Counter(r['probability_status'] for r in records)),
            conditional_only=sum(r['p_win_given_decisive'] is not None for r in records),
            workbook_board_start_conflict_games=sum(r['start_time_basis']=='SOURCE_START_CONFLICT_UNRESOLVED' for r in game_rows),
            feature_board_start_conflict_games=sum(r['feature_board_start_status']=='CONFLICT' for r in game_rows),
            wager_authorized=sum(r['wager_authorized'] for r in records),prospective_games_added=0),
        by_model={label:dict(records=len(rs),supported=sum(r['probability_status']=='SUPPORTED' for r in rs),
            conditional_only=sum(r['p_win_given_decisive'] is not None for r in rs),
            unsupported_reasons=dict(Counter(r['probability_reason'] for r in rs if r['probability_status']!='SUPPORTED')))
            for label in sorted({r['model_label'] for r in records}) for rs in [[r for r in records if r['model_label']==label]]},records=records)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source-dir',required=True);p.add_argument('--out',required=True)
    args=p.parse_args(); result=project(args.source_dir)
    with Path(args.out).open('x') as f: f.write(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
