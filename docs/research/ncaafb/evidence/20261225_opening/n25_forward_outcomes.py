"""Frozen-input diagnostic on one authenticated saved scoreboard; no model fit."""
import csv
from datetime import datetime
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile
import numpy as np

def check(v, msg):
    if not v:
        raise ValueError(msg)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def clock(s):
    t = datetime.fromisoformat(s.replace('Z', '+00:00'))
    check(t.tzinfo is not None, 'naive clock')
    return t

def rows(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))

def implied(odds):
    a = float(odds)
    check(math.isfinite(a) and abs(a) >= 100, 'American price')
    return 100/(100+a) if a > 0 else -a/(100-a)

def vector(r, prefix):
    v = [float(r[prefix+'_p_'+k]) for k in ('win', 'push', 'loss')]
    check(all(math.isfinite(p) and 0 < p < 1 for p in [v[0], v[2]]) and 0 <= v[1] <= 1 and abs(sum(v)-1) < 1e-10, 'invalid probability vector')
    return v

def binary(p, y):
    check(0 < p < 1, 'binary probability')
    return {'brier': (p-y)**2, 'log_loss': -math.log(p if y else 1-p)}

def interval(d):
    a = np.asarray(d, dtype=float)
    samples = np.random.default_rng(20261225).choice(a, (10000, len(a)), replace=True).mean(axis=1)
    return [float(v) for v in np.percentile(samples, [2.5, 97.5])]

def evaluate(package, receipt_path, sources_path, board_path):
    receipt_bytes = Path(receipt_path).read_bytes()
    sources_bytes = Path(sources_path).read_bytes()
    board_bytes = Path(board_path).read_bytes()
    receipt, sources, board = [json.loads(b) for b in (receipt_bytes, sources_bytes, board_bytes)]
    check(sha(sources_bytes) == receipt['files']['sources.json'], 'source receipt hash')
    source = sources['espn_bowls.json']
    check(sha(board_bytes) == source['sha256'] == receipt['files']['espn_bowls.json'], 'scoreboard hash')
    observed = clock(source['observed'])
    check(observed == clock(receipt['observed']) and observed <= clock(receipt['score_utc']), 'observation order')
    with zipfile.ZipFile(package) as z:
        lock = json.loads(z.read('data/p7/lock.json'))
        frozen_bytes = z.read('data/p7/forward.csv')
        active_bytes = z.read('data/w8/forward.csv')
        active_receipt = json.loads(z.read('data/w8/receipt.json'))
        check(sha(z.read('data/p7/lock.json')) == 'c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b', 'lock anchor')
        check(sha(z.read('data/w8/receipt.json')) == '9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17', 'active anchor')
    check(sha(frozen_bytes) == lock['hashes']['forward.csv'], 'forward hash')
    check(sha(active_bytes) == active_receipt['files']['forward.csv'], 'active hash')
    f, active = rows(frozen_bytes), rows(active_bytes)
    check(len(f) == 204 and len({r['espn_id'] for r in f}) == 34, 'frozen population')
    check(len(active) == 31 and len({r['espn_id'] for r in active}) == 31, 'active population')
    events = board['events']
    check(len(events) == len({e['id'] for e in events}), 'duplicate source event')
    byid = {str(e['id']): e for e in events}
    roster = {r['espn_id']: r for r in f}
    dispositions, admitted = [], {}
    for eid, r in roster.items():
        check(r['production'] == 'NO', 'production state')
        start = clock(r['start_utc'])
        check(clock(lock['sealed']) < start, 'lock after start')
        e = byid.get(eid)
        if e is None:
            dispositions.append({'espn_id': eid, 'state': 'MISSING'})
            continue
        comps = e['competitions']
        check(len(comps) == 1 and len(comps[0]['competitors']) == 2, 'competition ambiguity')
        competitors = {v['homeAway']: v for v in comps[0]['competitors']}
        check(set(competitors) == {'away', 'home'}, 'side ambiguity')
        check(all(str(competitors[k]['team']['id']) == r[k+'_id'] for k in ('away', 'home')), 'participant mismatch')
        if clock(e['date']) != start:
            dispositions.append({'espn_id':eid,'matchup':r['matchup'],'start_utc':r['start_utc'],'observed_start_utc':e['date'],'state':'QUARANTINED_START_CHANGE'})
            continue
        status = e['status']['type']
        state = 'PENDING'
        d = {'espn_id': eid, 'matchup': r['matchup'], 'start_utc': r['start_utc'], 'state': state}
        if status['completed'] or status['state'] == 'post':
            check(status['completed'] and status['state'] == 'post' and status['name'] in ('STATUS_FINAL', 'STATUS_FINAL_OVERTIME'), 'ambiguous final')
            check(observed > start and observed > clock(lock['sealed']), 'premature final')
            points = [competitors[k]['score'] for k in ('away', 'home')]
            check(all(str(p).isdigit() for p in points), 'invalid final points')
            away, home = map(int, points)
            check(away != home, 'tied football final')
            d.update(state='FINAL', away=away, home=home)
            admitted[eid] = d
        dispositions.append(d)
    scores = []
    for eid, final in admitted.items():
        game = [r for r in f if r['espn_id'] == eid]
        check(len(game) == 6, 'six quote sides')
        for market in ('Moneyline', 'Spread', 'Total'):
            pair = [r for r in game if r['market'] == market]
            canonical = 'Over' if market == 'Total' else 'Away'
            other = 'Under' if market == 'Total' else 'Home'
            check(len(pair) == 2 and {r['side'] for r in pair} == {canonical, other}, 'paired quote identity')
            r = next(r for r in pair if r['side'] == canonical)
            o = next(r for r in pair if r['side'] == other)
            for row in pair:
                check(clock(row['feature_cutoff']) <= clock(row['quote_as_of_utc']) <= clock(row['received_utc']) <= clock(row['score_utc']) <= clock(row['candidate_score_utc']) <= clock(lock['sealed']), 'forecast chronology')
            margin, total = final['away']-final['home'], final['away']+final['home']
            value = margin if market == 'Moneyline' else margin+float(r['line']) if market == 'Spread' else total-float(r['line'])
            if market == 'Spread': check(float(r['line']) == -float(o['line']), 'spread pair')
            if market == 'Total': check(float(r['line']) == float(o['line']), 'total pair')
            outcome = 0 if value > 0 else 1 if value == 0 else 2
            v6, v7 = vector(r, 'raw'), vector(r, 'cal')
            q6, q7 = vector(o, 'raw'), vector(o, 'cal')
            for a, b in ((v6, q6), (v7, q7)):
                check(max(abs(a[0]-b[2]), abs(a[1]-b[1]), abs(a[2]-b[0])) < 1e-10, 'opposite probability mismatch')
            row = {'espn_id': eid, 'market': market, 'outcome': ('WIN','PUSH','LOSS')[outcome]}
            for name, v in (('P6', v6), ('P7', v7)):
                row[name+'_half_brier3'] = .5*sum((p-int(j==outcome))**2 for j,p in enumerate(v))
                check(v[outcome] > 0, 'zero observed probability')
                row[name+'_log3'] = -math.log(v[outcome])
            if outcome != 1:
                b1, b2 = implied(r['odds']), implied(o['odds'])
                for name,p in (('P6',v6[0]/(1-v6[1])),('P7',v7[0]/(1-v7[1])),('market',b1/(b1+b2))):
                    row.update({name+'_'+k:v for k,v in binary(p,int(outcome==0)).items()})
            scores.append(row)
    summary = []
    for market in ('Moneyline','Spread','Total'):
        group = [r for r in scores if r['market'] == market]
        decisive = [r for r in group if r['outcome'] != 'PUSH']
        for metric, population, models in [('brier',decisive,('P6','P7','market')),('log_loss',decisive,('P6','P7','market')),('half_brier3',group,('P6','P7')),('log3',group,('P6','P7'))]:
            if not population: continue
            row = {'market':market,'metric':metric,'n':len(population),'pushes':len(group)-len(decisive)}
            for name in models: row['market_reference' if name=='market' else name] = float(np.mean([r[name+'_'+metric] for r in population]))
            d = [r['P7_'+metric]-r['P6_'+metric] for r in population]
            row['P7_minus_P6'] = float(np.mean(d));row['P7_minus_P6_interval'] = interval(d)
            if 'market' in models:
                d = [r['P7_'+metric]-r['market_'+metric] for r in population]
                row['P7_minus_market'] = float(np.mean(d));row['P7_minus_market_interval'] = interval(d)
            summary.append(row)
    arows = []
    for r in active:
        eid=r['espn_id']
        if eid not in admitted: continue
        check(eid in roster and all(r[k]==roster[eid][k] for k in ('event_id','away_id','home_id','start_utc')), 'active identity')
        check(clock(active_receipt['sealed']) < clock(r['start_utc']), 'active lock after start')
        g=admitted[eid];margin=g['away']-g['home'];y=int(margin>0)
        row={'espn_id':eid}
        for name in ('r1','strength','active','book'):
            row.update({name+'_'+k:v for k,v in binary(float(r[name+'_win']),y).items()})
            row[name+'_absolute_margin_error']=abs(float(r[name+'_margin'])-margin)
        arows.append(row)
    active_summary={name:{metric:float(np.mean([r[name+'_'+metric] for r in arows])) for metric in ('brier','log_loss','absolute_margin_error')} for name in ('r1','strength','active','book')} if arows else {}
    active_deltas=[]
    for baseline in ('r1','book'):
        for metric in ('brier','log_loss','absolute_margin_error'):
            d=[r['active_'+metric]-r[baseline+'_'+metric] for r in arows]
            if d: active_deltas.append({'baseline':baseline,'metric':metric,'n':len(d),'active_minus_baseline':float(np.mean(d)),'interval':interval(d)})
    from collections import Counter
    counts=dict(Counter(d['state'] for d in dispositions))
    return {'source_hashes':{'receipt':sha(receipt_bytes),'sources':sha(sources_bytes),'scoreboard':sha(board_bytes)},'observed':source['observed'],'source_url':source['url'],'source_events':len(events),'source_states':dict(Counter(e['status']['type']['name'] for e in events)),'roster_games':len(roster),'dispositions':dispositions,'disposition_counts':counts,'final_games':len(admitted),'pending_games':counts.get('PENDING',0),'canonical_market_records':len(scores),'quote_sides_covered':2*len(scores),'active_n':len(arows),'p7_summary':summary,'active_summary':active_summary,'active_deltas':active_deltas,'canonical_scores':scores,'active_scores':arows,'bootstrap':{'draws':10000,'seed':20261225,'unit':'game within market','interval':'pointwise empirical percentile 95%; not simultaneous, not season/parameter uncertainty'},'evidence_class':'Recorded-lock forward outcome diagnostic, not independently certified prospective validation','limits':['One saved scoreboard as of its observed clock, not current game status.','No fresh odds or new forecasts; both studies keep their own frozen prices.','Market three-category baseline unavailable without push model; decisive comparison excludes pushes.','Immature chronological subset, overlapping models and games, reused releases and unresolved independent training/feature/runtime possession.','No cash/ROI/sizing, no promotion or calibration fit.']}

if __name__ == '__main__':
    import sys
    print(json.dumps(evaluate(*sys.argv[1:]),indent=2,sort_keys=True))
