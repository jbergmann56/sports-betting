"""Normalize pinned nfelo CSV with independently supplied schedule evidence."""
from collections import Counter
from .nfelo_guard import checked_csv, forecast_check, utc
import re

ALIASES={'LA':'LAR','OAK':'LV','SD':'LAC','STL':'LAR','WSH':'WAS'}

def canonical(team):
    return ALIASES.get(team,team)

def identity(k):
    s,w,a,h=k.split('_')
    return int(s),int(w),canonical(a),canonical(h)

def normalize(source_path,schedule_path,*,source_sha256,schedule_sha256,commit,published_utc,retrieved_utc,season):
    if not re.fullmatch(r'[0-9a-f]{40}',commit or ''):raise ValueError('INVALID_COMMIT')
    published,retrieved=utc(published_utc),utc(retrieved_utc)
    if published>retrieved:raise ValueError('PUBLICATION_AFTER_RETRIEVAL')
    schedule={}
    for s in checked_csv(schedule_path,schedule_sha256):
        k=identity(s['game_key'])
        if k[0]!=season:continue
        if k in schedule:raise ValueError('DUPLICATE_SCHEDULE_IDENTITY')
        schedule[k]=s
    accepted=[];rejected=[];seen=set()
    for f in checked_csv(source_path,source_sha256):
        k=identity(f['game_id'])
        if k[0]!=season:continue
        if k in seen:raise ValueError('DUPLICATE_SOURCE_IDENTITY')
        seen.add(k)
        try:
            compact='season' in f
            if compact and k!=(int(f['season']),int(f['week']),canonical(f['away_team']),canonical(f['home_team'])):raise ValueError('SOURCE_IDENTITY_MISMATCH')
            s=schedule.get(k)
            if s is None:raise ValueError('NO_SCHEDULE_MATCH')
            if retrieved>=utc(s['start_utc']):raise ValueError('NOT_OBSERVED_PREGAME')
            if s.get('home_score') not in ('',None) or s.get('away_score') not in ('',None):raise ValueError('FINAL_SCORE_PRESENT')
            if compact and not f.get('nfelo_version'):raise ValueError('MISSING_VERSION')
            # The rounded nfelo projection is NOT the sportsbook line used for cover probabilities.
            # The full nfelo_games.csv exposes both fields. Never infer the latter from the former.
            if f.get('home_line_close') in ('',None):raise ValueError('MARKET_HANDICAP_UNAVAILABLE')
            _,_,away,home=s['game_key'].split('_')
            # Capture time is retrieval, never inferred model generation time.
            row=dict(game_key=s['game_key'],away_team=away,home_team=home,
                     start_utc=s['start_utc'],home_score='',away_score='',
                     source_commit=commit,cohort='PROSPECTIVE_CAPTURE',
                     forecast_observed_utc=retrieved_utc,source_published_utc=published_utc,
                     source_retrieved_utc=retrieved_utc,source_generated_utc='',
                     source_game_id=f['game_id'],nfelo_version=f.get('nfelo_version',''),
                     home_line_close=f['home_line_close'],
                     nfelo_home_probability_close=f['home_probability_nfelo' if compact else 'nfelo_home_probability_close'])
            for side in ('home','away'):
                for outcome in ('cover','push','loss'):
                    key='nfelo_'+side+'_'+outcome+'_prob_close'
                    row[key]=f[side+'_'+outcome+'_prob' if compact else key]
            forecast_check(row,commit)
            accepted.append(row)
        except (ValueError,KeyError,TypeError,ArithmeticError) as exc:
            rejected.append(dict(source_game_id=f['game_id'],reason=str(exc)))
    return accepted,dict(source_commit=commit,source_sha256=source_sha256,schedule_sha256=schedule_sha256,
                         published_utc=published_utc,retrieved_utc=retrieved_utc,
                         accepted=len(accepted),rejected=rejected,reason_counts=dict(Counter(r['reason'] for r in rejected)),
                         production_authority=False)
