"""Research-only arithmetic and chronology audit. No archived code execution or fitting."""
import csv, hashlib, json, math
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd

def stamp(v):
    d=datetime.fromisoformat(str(v).replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('timestamp lacks timezone')
    return d

def prior_rows(schedule, week):
    return schedule[(schedule.week < week) & schedule.completed.eq(True)]

def replay(features, schedule, ratings):
    rating={(int(r.Week),r.Team):float(r.SRS) for r in ratings.itertuples()}
    out=[]
    for r in features.itertuples():
        w=int(r.week); prior=prior_rows(schedule,w)
        slope=sum(c*(rating[(t,r.a)]-rating[(t,r.h)]) for c,t in zip([-.3,-.1,.1,.3],range(w-4,w)))
        def averages(team):
            away=prior[prior.a==team];home=prior[prior.h==team];n=len(away)+len(home)
            if not n: raise ValueError('missing team history')
            return ((away.away_points.sum()+home.home_points.sum())/n,(away.home_points.sum()+home.away_points.sum())/n)
        af,aa=averages(r.a);hf,ha=averages(r.h)
        denom=features[features.week<=w].SlopeDiff.std(ddof=1)
        if not math.isfinite(denom) or denom<=0:raise ValueError('invalid Z denominator')
        out.append({'game_id':int(r.game_id),'week':w,'slope_error':abs(slope-r.SlopeDiff),'pfpa_error':abs((af+ha+hf+aa)/2-r.PFPA_Total),'z_error':abs(r.SlopeDiff/denom-r.Z)})
    return out

def manifest_check(root):
    path=root/'FILE_HASHES.json'
    if not path.exists():return []
    return [{'path':p,'expected_sha256':h,'actual_sha256':hashlib.sha256((root/p).read_bytes()).hexdigest(),'match':hashlib.sha256((root/p).read_bytes()).hexdigest()==h} for p,h in json.loads(path.read_text()).items()]

def audit(root, paired_path, holdout_path):
    results=[];man=[]
    for folder,week,raw,scored in [('nov02_production_feature_rebuild',10,'inputs/raw_bovada_response.json','results/ALL_62_GAMES_BOTH_MODEL_TIERS.csv'),('nov08_week11_rollforward',11,'raw_bovada.json','NCAAFB_WEEK11_ALL_67_GAMES_DUAL_SCORE.csv')]:
        r=root/folder;f=pd.read_csv(r/'results'/('features_weeks8_10.csv' if week==10 else 'features_weeks8_11.csv'));s=pd.read_csv(r/'results'/('updated_schedule2026.csv' if week==10 else 'schedule_through_week10.csv'));ratings=pd.read_csv(r/'results/weekly_ratings.csv');o=pd.read_csv(r/scored);q=pd.read_csv(r/'inputs/quoted_lines.csv');events=json.loads((r/raw).read_text())[0]['events'];v=replay(f,s,ratings)
        target=f[f.week==week];ids=set(target.game_id.astype(str));paired=set(pd.read_csv(paired_path).game_id.astype(str));holdout=set(pd.read_csv(holdout_path).id.astype(str));capture=stamp(q.CapturedUTC.iloc[0]);ev={str(e['id']):e for e in events}
        before_start=sum(capture < datetime.fromtimestamp(ev[str(x.EventID)]['startTime']/1000,timezone.utc) for x in q.itertuples())
        modified=[e.get('lastModified') for e in events];late=sum(float(t)/1000>capture.timestamp() for t in modified if t is not None)
        pri=prior_rows(s,week);late_prior=pri[pd.to_datetime(pri.start_date,utc=True)>=capture]
        fieldcounts={m:{prefix:int(o[o.Market==m][prefix+'P'].notna().sum()) for prefix in ['Champion','Challenger']} for m in ['Spread','ML','Total']}
        manifest=[]
        hp=r/'FILE_HASHES.json'
        if hp.exists():
            manifest=manifest_check(r)
        results.append({'cohort':folder,'target_week':week,'target_games':len(target),'feature_rows':len(f),'prior_result_rows':len(pri),'prior_result_start_at_or_after_declared_capture':len(late_prior),'raw_events':len(events),'quoted_games':len(q),'quote_clock':capture.isoformat(),'raw_start_after_declared_quote':before_start,'raw_last_modified_after_declared_quote':late,'raw_last_modified_missing':sum(t is None for t in modified),'stored_rows':len(o),'probability_coverage':fieldcounts,'scoring_status_counts':o.ScoringStatus.value_counts().to_dict() if 'ScoringStatus' in o else {},'arithmetic_max_abs_error':{k:max(x[k] for x in v) for k in ['slope_error','pfpa_error','z_error']},'within_1e_9_all_rows':all(max(x['slope_error'],x['pfpa_error'],x['z_error'])<1e-9 for x in v),'manifest_entries':len(manifest),'manifest_matches':sum(x['match'] for x in manifest),'manifest_mismatches':[x for x in manifest if not x['match']],'overlap_prior_111':len(ids&paired),'overlap_historical_119':len(ids&holdout),'raw_top_fields':list(json.loads((r/raw).read_text())[0]),'independent_observation_receipt':False})
        for p in sorted(r.rglob('*')):
            if p.is_file():man.append({'path':str(p.relative_to(root)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    targetsets=[set(pd.read_csv(root/x/'results'/y).query('week==@w').game_id) for x,y,w in [('nov02_production_feature_rebuild','features_weeks8_10.csv',10),('nov08_week11_rollforward','features_weeks8_11.csv',11)]]
    return {'night':'2026-12-25','checkpoint':'2026-12-26 02:00 Central','cohorts':results,'target_overlap_between_two_archives':len(targetsets[0]&targetsets[1]),'new_performance_evaluations':0,'files':man,'limits':['Arithmetic reconstruction uses stored ratings, no rating fit or original execution certification','Declared capture timestamps and provider lastModified are not independent response/possession receipts','Probability presence does not override archived eligibility or ScoringStatus','No archived code executed; no raw private payload committed']}
if __name__=='__main__':
    result=audit(Path('n25e_inputs'),Path('n25e_prior_paired.csv'),Path('historical_inputs/holdout.csv'))
    Path('n25e_result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='files'},indent=2))
