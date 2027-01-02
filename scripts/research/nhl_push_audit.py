"""December 18 night P3/A3.7. Run in the private input directory with Python 3.12."""
import csv
import openpyxl
import hashlib
import io
import json
import math
import random
import statistics as st
import zipfile
from collections import defaultdict
from pathlib import Path

if not __debug__:
    raise RuntimeError('Assertions required')
sha = lambda b: hashlib.sha256(b).hexdigest()
pins = {
    'OBSERVED_PRICE_ALL_CONTROLS.csv':'4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15',
    'NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv':'ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12',
    'NHL_DB_Gamble91.xlsx':'4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159',
    'replay.json':'01967119d8d4009d2212a1397190f9046802c9ff24b52b7ba3b9b2766c9c9d8c',
}
for n,h in pins.items():
    assert sha(Path(n).read_bytes())==h
prior=json.loads(Path('replay.json').read_bytes())
report=dict(inputs=pins,archives=prior['archives'],members={},model_files={})
for n,h in prior['archives'].items():
    assert sha(Path(n).read_bytes())==h
with zipfile.ZipFile(next(iter(prior['archives']))) as z:
    bundle=z.read('authority/NHL_BETSHEET_AUTHORITY_V11.zip')
assert sha(bundle)==prior['authority_sha256']
report['authority']=sha(bundle)
with zipfile.ZipFile(io.BytesIO(bundle)) as z:
    for n in ['models/FROZEN_day0_production.py','models/segment_nhl.py','pipeline/structural.py',
              'pipeline/score.py','pipeline/grand_salami.py','models/FROZEN_DAY0_SEGMENT_PARAMETERS.json']:
        raw=z.read('NHL_BETSHEET_AUTHORITY_V11/'+n)
        report['model_files'][n]=sha(raw)
    params=json.loads(raw)['coefficients']

def bucket(line):
    assert line*2==int(line*2)
    return 'low_le5.5' if line<=5.5 else 'six' if line==6 else 'high_ge6.5'

def rates(group):
    return [params[f'OU|{s}|{s}_{group}'] for s in ('over','under')]

def read(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))

def wilson(k,n):
    z=st.NormalDist().inv_cdf(.975)
    x=(k+z*z/2)/(n+z*z)
    d=z*math.sqrt(k*(1-k/n)+z*z/4)/(n+z*z)
    return [x-d,x+d]

master={g['game_id']:g for g in read(Path('NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv').read_bytes())}
assert len(master)==6551
pairs=defaultdict(dict)
for item in read(Path('OBSERVED_PRICE_ALL_CONTROLS.csv').read_bytes()):
    if item['market']=='OU':
        assert item['side'] not in pairs[item['game_id']]
        pairs[item['game_id']][item['side']]=item
assert len(pairs)==1635
book=openpyxl.load_workbook('NHL_DB_Gamble91.xlsx',read_only=True,data_only=False)
sheet=list(book.worksheets[0].values)
book.close()
t=sheet[0].index('Away')
k=sheet[0].index('Over Under')
history=[]
for gid,pair in pairs.items():
    assert set(pair)=={'over','under'}
    g=master[gid]
    assert g['game_type']=='R' and g['result_source']=='NHL API via SportsDataverse'
    line=float(g['total_line'])
    goals=float(g['total_goals'])
    assert goals==float(g['away_goals'])+float(g['home_goals'])
    for side,c in pair.items():
        for l,r in [('date','date'),('year','season_end'),('away','away_abbr'),('home','home_abbr'),('book_source','total_source')]:
            assert c[l]==g[r]
        assert c['segment']==side+'_'+bucket(line)
        assert float(c['odds'])==float(g[side+'_price'])
        assert int(c['push'])==(line==goals)
        assert int(c['outcome'])==((goals>line) if side=='over' else (goals<line))
    verified=False
    if g['total_source']=='Workbook':
        row=sheet[int(float(g['total_source_row']))-1]
        verified=(str(row[2])[:10]==g['date'] and row[t:t+2]==(g['away_team'],g['home_team']) and row[k]==line)
    history.append(dict(verified=verified,date=g['date'],season=int(g['season_end']),line=line,group=bucket(line),
                        push=int(goals==line),valid=g['day0_line_class'] in ('observed','direct_multibook_observed')
                        and line==float(g['day0_total_line'])))
clean=[x for x in history if x['valid']]
assert len(clean)==1634
report['control_join_n']=len(clean)
clean=[x for x in clean if x['verified']]
assert len(clean)==1615
report['strict_workbook_n']=len(clean)
assert sum(x['line']==7 for x in clean)==27
report['training']={}
for group in sorted({x['group'] for x in history}):
    raw=[x for x in history if x['group']==group]
    integer=[x for x in clean if x['group']==group and x['line'].is_integer()]
    k=sum(x['push'] for x in raw)
    for fit in rates(group):
        assert (fit['training_quotes'],fit['training_resolved'])==(len(raw),len(raw)-k)
        assert abs(fit['push_rate']-k/len(raw))<1e-14
    observed=sum(x['push'] for x in integer)
    report['training'][group]=dict(frozen_n=len(raw),frozen_pushes=k,usable=sum(x['valid'] and x['verified'] for x in raw),frozen_rate=k/len(raw),
        integer_n=len(integer),dates=len({x['date'] for x in integer}),pushes=observed,
        integer_rate=observed/len(integer),nominal_wilson=wilson(observed,len(integer)))
report['strict_season_counts']={str(year):sum(x['season']==year for x in clean) for year in sorted({x['season'] for x in clean})}
report['coverage']=[min(x['date'] for x in clean),max(x['date'] for x in clean)]
# Matched season-forward push diagnostic, no backfill or dependence on future seasons.
test=[]
for x in clean:
    if not x['line'].is_integer():continue
    past=[y for y in clean if y['season']<x['season'] and y['group']==x['group']]
    ints=[y for y in past if y['line'].is_integer()]
    if not ints:continue
    p,q=[st.mean(y['push'] for y in data) for data in [past,ints]]
    test.append((x['date'],x['line'],x['season'],p,q,x['push'],(x['push']-p)**2,(x['push']-q)**2))
def compare(rows):
    dates=defaultdict(list)
    for d,l,yr,p,q,k,u,v in rows:
        dates[d].append(v-u)
    rng=random.Random(20261218)
    blocks=list(dates.values())
    draws=sorted(sum(map(sum,b))/sum(map(len,b)) for b in
                 (rng.choices(blocks,k=len(blocks)) for _ in range(10000)))
    return dict(n=len(rows),dates=len(dates),start=min(dates),end=max(dates),
                pushes=sum(r[5] for r in rows),means=[st.mean(r[i] for r in rows) for i in [3,4,6,7]],
                paired_delta=st.mean(r[7]-r[6] for r in rows),date_bootstrap=[draws[249],draws[9749]])
report['season_forward']={'all':compare(test)}
for line in sorted({x[1] for x in test}):
    report['season_forward'][str(line)]=compare([x for x in test if x[1]==line])

def expected(line,mu,sd,v15):
    if not line.is_integer():return [0.,0.,0.]
    normal=st.NormalDist(mu,sd)
    gaussian=(normal.cdf(line+.5)-normal.cdf(line-.5))/(1-normal.cdf(-.5))
    return [st.mean(p['push_rate'] for p in rates(bucket(line))),gaussian,
            math.exp(-v15)*v15**int(line)/math.factorial(int(line))]

def check(win,push,odds,ev):
    profit=odds/100 if odds>0 else 100/(-odds)
    loss=1-win-push
    assert min(win,push,loss)>=-1e-12
    assert abs(win*profit-loss-ev)<1e-10
    conditional=win/(1-push)
    assert abs((1-push)*(conditional*profit-(1-conditional))-ev)<1e-10

names=['Day-0 Champion','Week 8 Structural','V15 Conditional Count']
versions=['NHL-OU-DAY0-V1-2026-10-25','Legacy SegmentChampion (research)',prior['release']]
report['versions']=dict(zip(names,versions))
latest={}
errs=[];refunds=0;gs_count=0
for run in prior['runs']:
    with zipfile.ZipFile(run['file']) as z:
        root=run['date']+'/run/scored/'
        def rows(name):
            path=name+'.csv'
            data=z.read(root+path)
            h=sha(data)
            if 'run/scored/'+path in run['members']:
                assert run['members']['run/scored/'+path]==h
            report['members'][run['file']+'/'+root+path]=h
            return read(data)
        base=rows('base_forecasts')
        scores=rows('all_scored')
        v15={x['game_id']:float(x['expected_goals']) for x in rows('v15_all') if x['selection']=='Over'}
        assert len(v15)==len(base)==run['games']
        out={}
        for b in base:
            assert b['feature_cutoff_exclusive']==run['date']
            line=float(b['total_line'])
            game=b['away']+' @ '+b['home']
            probs=expected(line,float(b['total_forecast']),float(b['total_sd']),v15[b['game_id']])
            out[b['game_id']]=(line,probs)
            for name,version,push in zip(names,versions,probs):
                pair=[x for x in scores if x['game']==game and x['market']=='OU' and x['model']==name]
                assert len(pair)==2 and {x['selection'] for x in pair}=={'Over','Under'}
                assert abs(sum(float(x['p_win']) for x in pair)+push-1)<1e-10
                for x in pair:
                    assert x['forecast_version']==version and float(x['line'])==line
                    errs.append(abs(float(x['p_push'])-push))
                    check(float(x['p_win']),push,float(x['american_odds']),float(x['internal_ev']))
                    refunds+=1
        latest[run['date']]=out
        for x in scores:
            if x['market']=='GS Total':
                assert float(x['p_push'])==0 and not float(x['line']).is_integer()
                check(float(x['p_win']),0,float(x['american_odds']),float(x['internal_ev']))
                gs_count+=1
assert max(errs)<1e-10 and refunds==192 and gs_count==6
unique={k:v for d in latest.values() for k,v in d.items()}
assert len(unique)==21
report['arithmetic']=dict(sides=refunds,gs_sides=gs_count,max_push_error=max(errs))
report['latest']={}
for line in sorted({x[0] for x in unique.values()}):
    samples=[x[1] for x in unique.values() if x[0]==line]
    report['latest'][str(line)]=dict(n=len(samples),mean=list(map(st.mean,zip(*samples))))
print(json.dumps(report,sort_keys=True,indent=2))
