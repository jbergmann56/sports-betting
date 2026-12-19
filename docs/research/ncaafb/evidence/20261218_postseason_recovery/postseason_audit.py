"""Read-only reproduction of archived postseason predictions and chronology."""
import csv, datetime as dt, gzip, hashlib, itertools, json, math, statistics, sys
from pathlib import Path

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def audit(root):
    receipt=json.loads((root/'research_receipt.json').read_bytes())
    files={}
    for name,digest in receipt['files'].items():
        raw=(root/name).read_bytes()
        if sha(raw)!=digest: raise ValueError('changed '+name)
        files[name]=digest
    raw=(root/'parameters.json').read_bytes()
    if sha(raw)!='c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e':
        raise ValueError('parameters')
    p=json.loads(raw)
    def read(name): return list(csv.DictReader((root/name).read_text().splitlines()))
    train,test=read('training.csv'),read('holdout.csv')
    if len(train)!=274 or len(test)!=119: raise ValueError('cohort size')
    if set(r['id'] for r in train)&set(r['id'] for r in test): raise ValueError('split overlap')
    if len({r['id'] for r in train+test})!=393: raise ValueError('duplicate game')
    if sorted({int(r['year']) for r in train})!=p['years']: raise ValueError('training years')
    if any(int(r['year'])>=2023 for r in train): raise ValueError('training split')
    sources={}
    snapshots={}
    for year in (2023,2024,2025):
        name=str(year)+'_post.json'
        info=json.loads((root/(name+'.receipt')).read_bytes())
        if sha((root/(name+'.receipt')).read_bytes())!=receipt['sources'][name+'.receipt']:
            raise ValueError('changed receipt')
        raw=gzip.decompress((root/(name+'.gz')).read_bytes())
        if sha(raw)!=info['sha256']: raise ValueError('changed response')
        for e in json.loads(raw)['events']:
            if e['season']['year']!=year or e['season']['type']!=3: raise ValueError('source season')
            if e['id'] in snapshots: raise ValueError('duplicate source game')
            snapshots[e['id']]=e
        sources[name]=dict(raw_sha256=sha(raw),observed=info['observed'],url=info['url'])
    derived=[]
    maxerr=0
    for r in test:
        year=int(r['year'])
        if year not in (2023,2024,2025): raise ValueError('holdout split')
        e=snapshots[r['id']]
        if e['status']['type']['name']!='STATUS_FINAL': raise ValueError('unfinished')
        score={c['homeAway']:int(c['score']) for c in e['competitions'][0]['competitors']}
        margin=score['away']-score['home'];total=sum(score.values());win=int(margin>0)
        vals={k:float(v) for k,v in r.items() if k not in ('id','start','cutoff')}
        if not all(math.isfinite(x) for x in vals.values()): raise ValueError('nonfinite')
        srs,slope,pfpa=(vals[k] for k in ('srs','slope','pfpa'))
        predictions=dict(pred_margin=p['margin'][0]*srs+p['margin'][1]*slope,
                         pred_total=p['total'][0]+p['total'][1]*pfpa,
                         pred_win=1/(1+math.exp(-p['win'][0]*srs-p['win'][1]*slope)),
                         margin=margin,total=total,win=win)
        err=max(abs(vals[k]-v) for k,v in predictions.items())
        maxerr=max(maxerr,err)
        if err>1e-10: raise ValueError('prediction or outcome')
        if not 0<predictions['pred_win']<1: raise ValueError('probability')
        start=dt.datetime.fromisoformat(r['start'].replace('Z','+00:00'))
        if start!=dt.datetime.fromisoformat(e['date'].replace('Z','+00:00')): raise ValueError('source event start')
        cut=dt.datetime.fromisoformat(r['cutoff'])
        if not cut<start: raise ValueError('cutoff after start')
        schedule=read('schedule_'+str(year)+'.csv')
        target=[q for q in schedule if q['completed']=='False']
        if {q['game_id'] for q in target}!={x['id'] for x in test if int(x['year'])==year}:
            raise ValueError('target population')
        if any(q['away_points'] or q['home_points'] for q in target): raise ValueError('target scores populated')
        teams=[q[k] for q in target for k in ('a','h')]
        if len(set(teams))!=len(teams): raise ValueError('repeat postseason participant')
        latest=max(dt.datetime.fromisoformat(q['start_date'].replace('Z','+00:00')) for q in schedule if q['completed']=='True')
        if not latest<cut: raise ValueError('regular schedule cutoff')
        prob=predictions['pred_win']
        derived.append(dict(year=year,id=r['id'],p=prob,win=win,
                            margin_base=abs(srs-margin),margin=abs(predictions['pred_margin']-margin),
                            total_base=abs(pfpa-total),total=abs(predictions['pred_total']-total),
                            win_base=(p['constant_win']-win)**2,win_loss=(prob-win)**2))
    def summarize(rows):
        return dict(n=len(rows),away_wins=sum(r['win'] for r in rows),
                    predicted_away_wins=sum(r['p'] for r in rows),
                    **{k:statistics.mean(r[k] for r in rows) for k in ('margin_base','margin','total_base','total','win_base','win_loss')})
    stats={'all':summarize(derived)}
    for year in (2023,2024,2025):stats[str(year)]=summarize([r for r in derived if r['year']==year])
    bins={}
    for lo,hi in [(0,.4),(.4,.6),(.6,1)]:
        group=[r for r in derived if lo<=r['p']<(hi if hi<1 else 1.01)]
        bins[str(lo)+'_'+str(hi)]=dict(n=len(group),wins=sum(r['win'] for r in group),expected=sum(r['p'] for r in group))
    ranges={}
    for metric,base in [('margin','margin_base'),('total','total_base'),('win_loss','win_base')]:
        means=[stats[str(y)][metric]-stats[str(y)][base] for y in (2023,2024,2025)]
        samples=[statistics.mean(v) for v in itertools.product(means,repeat=3)]
        ranges[metric]=dict(equal_season_mean=statistics.mean(means),exhaustive_min=min(samples),exhaustive_max=max(samples))
    return dict(files=files,sources=sources,max_prediction_error=maxerr,train=len(train),holdout=len(test),
                stats=stats,bins=bins,season_ranges=ranges,prospective_admissions=0,
                limitation='Retrospective source observations. Feature values not independently recomputed in this audit.')
if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2,allow_nan=False))
