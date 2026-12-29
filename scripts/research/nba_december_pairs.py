"""Read-only paired forecast diagnostics, December 28 model-data backup."""
import csv
import collections
import datetime
import hashlib
import io
import json
import math
import sqlite3
import numpy as np
import nba_same_day_paired_audit as f
from nba_champion_drivers import calibration, bounds

SNAP = "cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056"
NAMES = ("NBA_AUTHORITATIVE_R3_20261029","NBA_PREVIOUS_PRODUCTION_R4_20261030")


def utc(text):
    d = datetime.datetime.fromisoformat(text)
    f.check(d.utcoffset() is not None)
    return d


def pool(db):
    runs = list(db.execute("""select run_id,input_cutoff_utc,created_utc from md_model_runs
        where sport='NBA' and run_kind='LIVE' and input_cutoff_utc >= '2026-12-15'
        order by input_cutoff_utc,run_id"""))
    f.check(len(runs)==36)
    pairs, pins, counts = {}, set(), collections.Counter()
    for rid, cutoff, registered in runs:
        paths = dict(db.execute("select stage_path,source_sha256 from md_run_inputs where run_id=?",(rid,)))
        def data(k):
            h = paths[k]
            content = b''.join(x[0] for x in db.execute(
                "select data from md_source_file_chunks where sha256=? order by chunk_no",(h,)))
            pins.add(h)
            return f.pinned(content,h)
        def csvdata(k):
            return csv.DictReader(io.StringIO(data(k).decode('utf-8-sig')))
        m = json.loads(data('manifest.json'))
        f.check(m['full_market']['release_id']=='NBA_V3_FULL_MARKET_20261122')
        f.check(m['full_market']['fullmarket_csv_sha256']==paths['fullmarket.csv'])
        f.check(m['r3_evidence']['forecasts_sha256']==paths['forecasts_r3.csv'])
        reg = [db.execute('select registered_utc from md_source_files where sha256=?',
               (paths[k],)).fetchone()[0] for k in ('features_r3.csv','features_r4.csv',
               'forecasts_r3.csv','forecasts.csv','fullmarket.csv')]
        captures = [g for g in csvdata('inputs/capture_quotes.csv')
                    if g['sport']=='NBA' and g['physical_game']=='1' and g['live']=='0']
        history = [k for k in paths if k.startswith('inputs/nba_history_through_')]
        f.check(len(history)==1)
        latest = max(x['date'] for x in csvdata(history[0]))
        feat = [list(csvdata('features_'+n+'.csv')) for n in ('r3','r4')]
        forecasts = [list(csvdata(k)) for k in ('forecasts_r3.csv','forecasts.csv')]
        columns = ('Game','Release ID','Probability Basis','Market','Quote As-Of UTC','Scored UTC','Original Tier','Event ID','Price ID','Line','American Odds','Side','P(Win|Decisive)')
        market = [{k:g.get(k) for k in columns} for g in csvdata('fullmarket.csv')]
        for x in feat[0]:
            key = (x['Date'],x['Away'],x['Home'])
            if key[0] <= '2026-12-14':
                continue
            def same(g):
                return (g['Date'],g['Away'],g['Home'])==key
            other = [g for g in feat[1] if same(g)]
            if len(other)!=1:
                counts['unpaired']+=1
                continue
            counts['paired_captures']+=1
            if key in pairs:
                counts['repeats']+=1
                continue
            name = x['Away']+' @ '+x['Home']
            q = [g for g in captures if g['description']==name]
            ff = [[g for g in fs if same(g)] for fs in forecasts]
            broad = [g for g in market if g['Game']==name]
            if len({g["start_utc"] for g in q})==1:
                times = [utc(g["Frozen_UTC"]) for fs in ff for g in fs]
                counts["five_artifacts_before_tip"] += int(max(map(utc,reg)) < utc(q[0]['start_utc']))
                counts["forecast_files_after_freeze_before_tip"] += int(
                    max(times) <= min(map(utc,reg[2:4])) <= max(map(utc,reg[2:4])) < utc(q[0]['start_utc']))
                attempts = {g['source_attempt_id'] for g in q}
                receipts = [db.execute("""select received_utc, body_bytes, body_sha256, http_status
                    from fetch_attempts where sport='NBA' and attempt_id=?""",(i,)).fetchone() for i in attempts]
                counts['receipt_metadata_before_freeze'] += int(all(row and row[1]>0 and
                    len(row[2] or '')==64 and row[3]==200 and utc(row[0])<=min(times) for row in receipts))
                counts['all_bodies_pinned_in_modeldata'] += int(all(row and db.execute(
                    'select 1 from md_source_files where sha256=?',(row[2],)).fetchone() for row in receipts))
            pairs[key] = (x,other[0],ff,q,latest,m['started_utc'],m['finished_utc'],registered,
                          broad,m['validation_status'],m['r3_evidence']['status'],cutoff)
    return pairs,dict(counts,runs=len(runs),verified_unique_pins=len(pins))


def inspect(pairs, config):
    valid, counts, coverage = {}, collections.Counter(), collections.Counter()
    for key, (x,y,ff,q,latest,start,end,registered,market,wrapper,r3,cutoff) in pairs.items():
        counts['selected']+=1
        counts[wrapper]+=1
        counts[r3]+=1
        for g in market:
            basis = (g['Probability Basis'] or '').split(':')[0]
            coverage[basis+' '+g['Market']]+=1
        if not all(len(fs)==3 and all(g['Release']==name for g in fs) for fs,name in zip(ff,NAMES)):
            counts['bad_release']+=1
            continue
        if len({g['start_utc'] for g in q})!=1:
            counts['no_unique_tip']+=1
            continue
        tip = utc(q[0]['start_utc'])
        freezes = [utc(g['Frozen_UTC']) for fs in ff for g in fs]
        if not (max(utc(g['snapshot_as_of_utc']) for g in q)<=utc(start)<=min(freezes)
                and max(freezes)<tip and 0<(f.DATE(key[0])-f.DATE(latest)).days<=7):
            counts['failed_clock']+=1
            continue
        counts['finish_before_freeze']+=int(utc(end)<max(freezes))
        counts['registered_after_freeze_before_tip']+=int(max(freezes)<=utc(registered)<tip)
        counts['untimestamped_label']+=int(any(g['Quote_Source']=='USER_BOVADA_UNTIMESTAMPED' for fs in ff for g in fs))
        predictions = []
        for row,name,fs in zip((x,y),NAMES,ff):
            f.check(row['Release']==name)
            output = []
            for k,col in [('moneyline_structural','Structural_Home_Win_P'),
                          ('spread_structural','Model_Home_Margin'),('total_structural','Predicted_Total')]:
                model = config['models'][k]
                z = model['intercept']
                for feat in model['features']:
                    z += feat['Coefficient_Standardized']*(float(row['f_'+feat['Feature']])-feat['Scaler_Mean'])/feat['Scaler_Scale']
                v = 1/(1+math.exp(-z)) if k=='moneyline_structural' else z
                f.check(all(abs(float(g[col])-v)<1e-8 for g in [row,*fs]))
                output.append(v)
            predictions.append(output)
        valid[key] = predictions, int(float(x['f_away_b2b'])!=float(x['f_home_b2b']))
    return valid, dict(counts), dict(coverage)


def connect(path):
    with path.open('rb') as stream:
        f.check(hashlib.file_digest(stream,'sha256').hexdigest()==SNAP)
    db = sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    db.execute('pragma query_only=on')
    f.check(db.execute('pragma quick_check').fetchone()[0]=='ok')
    return db

def game_date_check(days, diff):
    unique = sorted(set(days))
    blocks = [diff[np.array(days)==day] for day in unique]
    sizes = np.array([len(x) for x in blocks])
    sums = np.array([np.sum(x,axis=0) for x in blocks])
    idx = np.random.default_rng(2911).integers(0,len(blocks),(3000,len(blocks)))
    reps = sums[idx].sum(axis=1)/sizes[idx].sum(axis=1)[:,None]
    return np.quantile(reps,[.025,.975],axis=0).T.tolist()


def broad(pairs,keys,final):
    labels = {'NBA_R3_20261029':'R3','NBA_R4_V27_20261030':'R4'}
    selected = {'Spread':'Home','Moneyline':'Home','Total':'Over'}
    coverage = collections.Counter()
    probs = collections.defaultdict(list)
    signals = collections.defaultdict(collections.Counter)
    def number(x):
        return None if x in (None,'','NA','nan') else float(x)
    def implied(g):
        price = float(g['American Odds'])
        return 100/(100+price) if price>0 else -price/(100-price)
    for key in keys:
        a,h = final[key][0]
        q = pairs[key][3]
        groups = collections.defaultdict(list)
        for g in pairs[key][8]:
            market, side = g['Market'],g['Side']
            tag = labels[g['Release ID']]+' '+market
            coverage['rows']+=1
            matches = [r for r in q if r['event_id']==g['Event ID'] and r['price_id']==g['Price ID']
                and r['market']==market and r['side']==side and number(r['line'])==number(g['Line'])
                and number(r['odds_american'])==number(g['American Odds'])
                and utc(r['snapshot_as_of_utc'])==utc(g['Quote As-Of UTC'])]
            if len(matches)!=1:
                coverage['unmatched']+=1
                continue
            if not utc(g['Quote As-Of UTC'])<=utc(g['Scored UTC'])<utc(matches[0]['start_utc']):
                coverage['clock_rejected']+=1
                continue
            coverage['matched']+=1
            if market=='Total':
                difference = h+a-float(g['Line'])
            elif market=='Spread':
                difference = (h-a if side=='Home' else a-h)+float(g['Line'])
            else:
                difference = h-a
            if side in ('Under','Away') and market!='Spread':
                difference *= -1
            outcome = 'win' if difference>0 else 'loss' if difference<0 else 'push'
            if g['Probability Basis'].startswith('ORIGINAL_TIER'):
                signals[tag+' '+g['Original Tier']][outcome]+=1
            elif g['Probability Basis'].startswith('BROAD_V3'):
                groups[tag].append((g,outcome))
        for tag, group in groups.items():
            if len(group)!=2:
                coverage['incomplete_groups']+=1
                continue
            group.sort(key=lambda r:r[0]['Side']!=selected[r[0]['Market']])
            (g,outcome),(other,opposite)=group
            f.check(g['Side']==selected[g['Market']] and other['Side']!=g['Side'])
            f.check((outcome,opposite) in [('win','loss'),('loss','win'),('push','push')])
            p = float(g['P(Win|Decisive)'])
            f.check(abs(p+float(other['P(Win|Decisive)'])-1)<1e-8)
            market = implied(g)/(implied(g)+implied(other))
            probs[tag].append([p,market,1 if outcome=='win' else 0 if outcome=='loss' else -1])
    result = {}
    for tag, records in probs.items():
        x = np.array(records)
        p,base,y = x[x[:,2]>=0].T
        if len(y):
            result[tag]=dict(n=len(y),push=len(x)-len(y),p=float(p.mean()),observed=float(y.mean()),
                brier=float(np.mean((p-y)**2)),quote_brier=float(np.mean((base-y)**2)))
    return dict(coverage=dict(coverage),conditional=result,original=dict(signals))


def evaluate(path, config_path):
    db = connect(path)
    config = json.loads(f.pinned(config_path.read_bytes(), f.CONFIG))
    pairs, inventory = pool(db)
    valid, checks, coverage = inspect(pairs,config)
    final = collections.defaultdict(list)
    for day,a,h,away,home in db.execute("""select game_date,away_team,home_team,away_score,home_score
            from official_game_results where sport='NBA' and status='Final' and game_date>'2026-12-14'"""):
        final[day,a,h].append((float(away),float(home)))
    db.close()
    keys = sorted(k for k in valid if len(final[k])==1)
    missing = collections.Counter(k[0] for k in valid if len(final[k])!=1)
    res = dict(inventory=inventory,checks=checks,market_rows=coverage,first=min(k[0] for k in pairs),
               last=max(k[0] for k in pairs),no_unique_final=dict(missing), n=len(keys),
               completion_clock_pass=len(valid)-checks.get("finish_before_freeze",0))
    res['V3'] = broad(pairs,keys,final)
    for segment in ('all',0,1):
        sub = [k for k in keys if segment=='all' or valid[k][1]==segment]
        if not sub:
            continue
        days = [f.DATE(k[0]) for k in sub]
        observed = np.array([final[k][0] for k in sub])
        forecasts = np.array([valid[k][0] for k in sub])
        margin = observed[:,1]-observed[:,0]
        f.check(np.all(margin!=0))
        win = (margin>0).astype(float)
        p = forecasts[:,:,0]
        ml = (p-win[:,None])**2
        log = -np.log(np.where(win[:,None],p,1-p))
        mae = abs(forecasts[:,:,1]-margin[:,None])
        total = abs(forecasts[:,:,2]-observed.sum(axis=1)[:,None])
        raw = (ml,log,mae,total)
        ci = bounds(days,np.column_stack([v[:,0]-v[:,1] for v in raw]))
        res[str(segment)] = dict(n=len(sub),first=str(min(days)),last=str(max(days)),
            weeks=len({d.isocalendar()[:2] for d in days}),
            scores={label:v.mean(axis=0).tolist()+interval for label,v,interval in
                    zip(('brier','log_loss','margin_mae','total_mae'),raw,ci,strict=True)})
        if segment=='all':
            res['calibration']={n:calibration(p[:,i],win,days) for i,n in enumerate(('R3','R4'))}
            res['day_ci_brier_margin'] = game_date_check(days,np.column_stack(
                [v[:,0]-v[:,1] for v in (ml,mae)]))
            res['dates']=dict(collections.Counter(k[0] for k in sub))
    f.check(checks['selected']==len(valid)==checks['finish_before_freeze'])
    return res
