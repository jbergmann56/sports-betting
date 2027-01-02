"""Read-only saved forecast coverage by strict-prior current-season games."""
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

ARCHIVE='52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65'


def sha(raw): return hashlib.sha256(raw).hexdigest()


def counts(history,day,away,home):
    if not history or len({r['game_key'] for r in history})!=len(history):
        raise ValueError('Missing/duplicate history')
    if any(r['date']>=day for r in history):
        raise ValueError('Same-day/future history')
    last=max(r['date'] for r in history)
    seasons={r['season'] for r in history if r['date']==last}
    if len(seasons)!=1: raise ValueError('Ambiguous latest season')
    season=next(iter(seasons));current=[r for r in history if r['season']==season]
    # The inventory follows the represented history season. It does not define a new season reset.
    result=[]
    for team in (away,home):
        games=[r for r in current if team in (r['away'],r['home'])]
        if len({r['date'] for r in games})!=len(games):
            raise ValueError('Same-day team collision')
        result.append(len(games))
    return tuple(result),season


def pair_summary(pairs):
    team_counts=[n for p in pairs for n in p]
    return {'games':len(pairs),'team_observations':len(team_counts),
            'minimum_prior_games':min(team_counts),'maximum_prior_games':max(team_counts),
            'team_prior_game_counts':dict(sorted(collections.Counter(team_counts).items())),
            'team_bins':{'zero':sum(n==0 for n in team_counts),'one_to_nine':sum(1<=n<=9 for n in team_counts),
                         'exactly_ten':sum(n==10 for n in team_counts),'eleven_plus':sum(n>=11 for n in team_counts)},
            'pair_bins':{'both_zero':sum(a==b==0 for a,b in pairs),'either_zero':sum(min(p)==0 for p in pairs),
                         'either_under_ten':sum(min(p)<10 for p in pairs),'both_at_least_ten':sum(min(p)>=10 for p in pairs)}}


def audit(archive_raw):
    if sha(archive_raw)!=ARCHIVE: raise ValueError('Original archive fingerprint mismatch')
    sources={};runs=[];selected={};mirrors=[];pred_total=0
    with zipfile.ZipFile(io.BytesIO(archive_raw)) as z:
        folders=sorted({n.rsplit('/',1)[0] for n in z.namelist()
                        if n.startswith('platform/live_platform/runs/') and n.endswith('/PREDICTIONS.csv')})
        if len(folders)!=5: raise ValueError('Primary archive scope changed')
        def read(path):
            raw=z.read(path);sources[path]=sha(raw)
            return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        for folder in folders+['platform/FROZEN_NATIVE_CAPTURE']:
            mirror=folder=='platform/FROZEN_NATIVE_CAPTURE'
            predictions=read(folder+'/PREDICTIONS.csv');history=read(folder+'/HISTORY_ASOF.csv')
            physical=sorted({(r['date'],r['away'],r['home']) for r in predictions})
            key_sets=collections.defaultdict(set)
            for r in predictions: key_sets[r['game_key']].add((r['date'],r['away'],r['home']))
            if any(len(v)!=1 for v in key_sets.values()): raise ValueError('Inconsistent prediction key')
            if not mirror: pred_total+=len(predictions)
            run_pairs=[];seasons=set()
            for key in physical:
                pair,season=counts(history,*key);seasons.add(season);run_pairs.append(pair)
                opaque=sha(json.dumps(key,separators=(',',':')).encode())
                if mirror:
                    mirrors.append((opaque,pair,season))
                else:
                    item={'candidate_sha256':opaque,'date':key[0],'away_prior_games':pair[0],
                          'home_prior_games':pair[1],'represented_season':season}
                    if opaque in selected and item!=selected[opaque]:
                        raise ValueError('Repeated candidate count/season disagreement')
                    selected[opaque]=item
            runs.append({'folder':folder,'is_mirror':mirror,'prediction_rows':len(predictions),
                         'physical_games':len(physical),'history_rows':len(history),
                         'history_first':min(r['date'] for r in history),'history_last':max(r['date'] for r in history),
                         'forecast_dates':sorted({k[0] for k in physical}),'represented_seasons':sorted(seasons),
                         'coverage':pair_summary(run_pairs)})
    for opaque,pair,season in mirrors:
        if opaque not in selected or (selected[opaque]['away_prior_games'],selected[opaque]['home_prior_games'])!=pair or selected[opaque]['represented_season']!=season:
            raise ValueError('Native mirror not identical to primary coverage')
    pairs=[(v['away_prior_games'],v['home_prior_games']) for v in selected.values()]
    captures=sum(r['physical_games'] for r in runs if not r['is_mirror'])
    return {'evidence_class':'RETAINED_FORECAST_EARLY_SEASON_COVERAGE_INVENTORY',
            'archive_sha256':ARCHIVE,'primary_runs':5,'mirror_runs':1,'primary_prediction_rows':pred_total,
            'primary_game_captures':captures,'unique_physical_games':len(selected),
            'primary_repeated_game_captures':captures-len(selected),'mirrored_game_captures':len(mirrors),
            'forecast_date_counts':dict(sorted(collections.Counter(v['date'] for v in selected.values()).items())),
            'unique_coverage':pair_summary(pairs),'source_sha256':sources,'run_inventory':runs,
            'candidate_manifest':sorted(selected.values(),key=lambda x:x['candidate_sha256']),
            'training_reference_rows_used_as_forecasts':0,'new_evaluation_games':0,'new_certified_oos_games':0,
            'scope_limitation':'Only pinned retained archive; represented history season, no new season-reset rule or global absence claim',
            'passed':True}


def validate(archive_raw):
    r=audit(archive_raw)
    if r!=audit(archive_raw): raise AssertionError('Nonrepeatable inventory')
    h=[{'game_key':'old','date':'2025-11-01','season':'2025/2026','away':'A','home':'H'}]
    assert counts(h,'2026-11-01','A','H')==((1,1),'2025/2026')
    h.append({'game_key':'new','date':'2026-10-31','season':'2026/2027','away':'X','home':'Y'})
    assert counts(h,'2026-11-01','A','H')==((0,0),'2026/2027')
    t=pair_summary([(0,0),(1,9),(10,11)])
    assert t['team_bins']=={'zero':2,'one_to_nine':2,'exactly_ten':1,'eleven_plus':1}
    assert t['pair_bins']=={'both_zero':1,'either_zero':1,'either_under_ten':2,'both_at_least_ten':1}
    negatives=0
    def rejects(fn):
        nonlocal negatives
        try: fn()
        except ValueError: negatives+=1
        else: raise AssertionError('Invalid source/chronology accepted')
    rejects(lambda:audit(archive_raw+b' '))
    rejects(lambda:counts(h+[h[0]],'2026-11-01','A','H'))
    for d in ('2026-11-01','2026-11-02'):
        rejects(lambda d=d:counts([dict(h[1],date=d)],'2026-11-01','X','Y'))
    rejects(lambda:counts([h[1],dict(h[1],game_key='other',season='2025/2026')],'2026-11-01','X','Y'))
    rejects(lambda:counts([h[1],dict(h[1],game_key='other')],'2026-11-01','X','Y'))
    r['tests']={'repeatability':True,'analytical_count_and_bin_checks':4,'negative_rejections':negatives}
    return r
