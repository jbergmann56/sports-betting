"""Aggregate-only audit of an authorized Nov 26 archival capture; never emits row data."""
import csv, hashlib, io, json, sys, zipfile
from collections import Counter
from datetime import datetime
from pathlib import PurePosixPath


def audit(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts for n in names):
            raise ValueError('unsafe or duplicate archive members')
        if z.testzip() is not None:
            raise ValueError('CRC failure')
        p = 'source_captures/NCAABB_20261126_USER_PASTE/'
        def load(f): return json.loads(z.read(p+f))
        def rows(f): return list(csv.DictReader(io.StringIO(z.read(p+f).decode('utf-8-sig'))))
        def dt(s):
            t = datetime.fromisoformat(s)
            if t.tzinfo is None: raise ValueError('naive timestamp')
            return t
        def index(rs, key):
            out = {r[key]:r for r in rs}
            if len(out)!=len(rs): raise ValueError('duplicate identity')
            return out
        def sha(f): return hashlib.sha256(z.read(p+f)).hexdigest()
        a=load('NCAABB_20261126_USER_PASTE_CANONICAL_IMPORT.json')
        q=index(a['market_quotes'],'quote_id'); e=index(a['events'],'event_id'); scores=index(a['model_scores'],'score_id')
        summary=Counter(); roles=Counter(); sources=Counter(); lags=[]; leads=[]
        for s in scores.values():
            v=q[s['quote_id']]; event=e[s['event_id']]
            roles[s['model_version']]+=1; sources[s['model_version']+' | '+s['source_file']]+=1
            summary['identity_match']+=all(s[k]==v[k] for k in ('event_id','game_key','market','quote_captured_utc')) and s['selection_side']==v['side'] and s['quoted_line']==v['line'] and s['quoted_odds']==v['odds_american']
            start,quote,score=map(dt,(event['start_utc'],v['quote_captured_utc'],s['scored_at_utc']))
            summary['recorded_pregame_order']+=quote<=score<start
            summary['missing_probability_asof']+=not s['model_probability_asof_utc']
            summary['score_source_hash_matches']+=sha(s['source_file'])==s['source_sha256']
            summary['corroborated_score_rows']+=v['quote_status']=='USER_SUPPLIED_CORROBORATED'
            lags.append((score-quote).total_seconds()); leads.append((start-score).total_seconds()/60)
        manifest=load('scoreboard_fetch_manifest.json'); cap=load('quote_capture.json'); inputs=rows('V4_scoring_inputs.csv'); preds=rows('V5_predictions.csv')
        return {'archive_members':len(names),'events':len(e),'quotes':len(q),'scores':len(scores),'model_counts':dict(roles),'score_sources':dict(sources),**dict(summary),
            'source_manifest_matches':sum(sha(x['source_name'])==x['file_sha256'] for x in a['source_files']), 'source_manifest_count':len(a['source_files']),
            'quote_source_hash_matches':sum(sha(x['source_file'])==x['source_sha256'] for x in q.values()),
            'quote_status':dict(Counter(x['quote_status'] for x in q.values())), 'original_book_timestamp':cap['original_book_timestamp'],
            'score_lag_seconds_range':[min(lags),max(lags)], 'score_lead_minutes_range':[min(leads),max(leads)],
            'quote_observation_utc':cap['captured_utc'],'score_completion_utc':next(iter(scores.values()))['scored_at_utc'],
            'manifest_retrieval_count':len(manifest),'manifest_before_quote':sum(dt(x['retrieved_utc'])<=dt(cap['captured_utc']) for x in manifest),
            'feature_rating_asof_dates':dict(Counter(x['rating_asof_date'] for x in inputs)), 'feature_latest_result_dates':dict(Counter(x['rating_max_result_date'] for x in inputs)),
            'v5_recorded_cutoffs':dict(Counter(x['data_cutoff_timestamp_utc'] for x in preds)),
            'v5_recorded_score_times':dict(Counter(x['scored_timestamp_utc'] for x in preds)),
            'v5_recorded_quote_times':dict(Counter(x['quote_timestamp_utc'] for x in preds)),
            'independently_authenticated_predictions':0, 'combined_offers_authenticated':0,
            'classification':'archive_internal_chronology_only'}

if __name__=='__main__':
    print(json.dumps(audit(sys.argv[1]),indent=2,sort_keys=True))
