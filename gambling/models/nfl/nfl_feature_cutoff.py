"""Schedule-cutoff audit for recovered NFL features; research only."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ALIASES={'OAK':'LV','SD':'LAC','STL':'LA'}
KEYS=('srs','off','defense','margin','srs_slope','off_slope','defense_slope','margin_slope')

def prepare(history, season, week):
    if week<5: raise ValueError('Four prior weekly snapshots required')
    g=history.loc[history.game_type.eq('REG') & history.season.eq(season) & history.week.le(week)].copy()
    if g.game_id.duplicated().any(): raise ValueError('Duplicate game IDs')
    if g.gameday.isna().any(): raise ValueError('Missing schedule dates')
    g['gameday']=pd.to_datetime(g.gameday,format='%Y-%m-%d',errors='raise').dt.strftime('%Y-%m-%d')
    for c in ('away_team','home_team'): g[c]=g[c].replace(ALIASES)
    for w in range(week-4,week+1):
        if not g.week.eq(w).any(): raise ValueError(f'Missing schedule week {w}')
    prior=g[g.week.lt(week)].copy()
    if prior[['away_score','home_score']].isna().any().any(): raise ValueError('Incomplete prior-week finals')
    if not np.isfinite(prior[['away_score','home_score']].to_numpy(dtype=float)).all(): raise ValueError('Nonfinite scores')
    target=g[g.week.eq(week)].copy()
    target.loc[:,['away_score','home_score']]=np.nan
    return prior,pd.concat([prior,target],ignore_index=True)

def audit(history,quotes,season,week,feature_module):
    prior,corrected=prepare(history,season,week)
    old=feature_module.team_features(prior,season,week,{})
    new=feature_module.team_features(corrected,season,week,{})
    if set(old)!=set(new): raise ValueError('Feature team coverage mismatch')
    cuts=[]
    for w in range(week-4,week):
        def cutoff(g):
            d=g.loc[g.week.eq(w+1),'gameday']; return d.min() if len(d) else feature_module.ASOF
        a,b=cutoff(prior),cutoff(corrected)
        cuts.append({'through_week':w,'old_cutoff':a,'corrected_cutoff':b,'old_games':int((prior.week.le(w)&prior.gameday.lt(a)).sum()),'corrected_games':int((prior.week.le(w)&prior.gameday.lt(b)).sum())})
    delta={k:max(abs(old[t][k]-new[t][k]) for t in new) for k in KEYS}
    target=corrected[corrected.week.eq(week)].set_index('game_id')
    board=quotes.drop_duplicates('event_id')
    conflicts=[]; missing=[]; no_stamp=[]
    for r in board.itertuples():
        if r.game_key not in target.index:
            missing.append(str(r.game_key));continue
        game=target.loc[r.game_key]
        tip=pd.to_datetime(str(r.tip_ct).removesuffix(' CT'),errors='coerce')
        scheduled=pd.to_datetime(str(game.gameday)+' '+str(game.gametime),errors='coerce')
        if pd.notna(scheduled): scheduled=scheduled.tz_localize('America/New_York').tz_convert('America/Chicago').tz_localize(None)
        if pd.isna(tip) or pd.isna(scheduled) or tip!=scheduled: conflicts.append({'game_key':r.game_key,'board_tip_ct':str(r.tip_ct),'schedule_tip_ct':str(scheduled)})
        ts=pd.to_datetime(getattr(r,'book_quote_utc',None),errors='coerce',utc=True)
        if pd.isna(ts): no_stamp.append(r.game_key)
    return {'season':season,'week':week,'status':'RESEARCH_ONLY_NOT_CERTIFIED','schedule_time_assumption':'history gametime interpreted as Eastern; needs source verification','snapshots':cuts,'teams':len(new),'teams_with_feature_changes':sum(any(abs(old[t][k]-new[t][k])>1e-10 for k in KEYS) for t in new),'max_abs_feature_delta':delta,'board_games':len(board),'unmatched_schedule_games':missing,'kickoff_conflicts':conflicts,'missing_quote_timestamp_games':no_stamp,'final_availability_timestamps_verified':False,'production_authority':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('history','quotes','feature-dir','report'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--season',type=int,required=True);p.add_argument('--week',type=int,required=True)
    a=p.parse_args();sys.path.insert(0,str(a.feature_dir.resolve()));import reconstruction
    r=audit(pd.read_csv(a.history),pd.read_csv(a.quotes,dtype={'event_id':str}),a.season,a.week,reconstruction)
    a.report.write_text(json.dumps(r,indent=2)); print(json.dumps(r,indent=2))
if __name__=='__main__':main()
