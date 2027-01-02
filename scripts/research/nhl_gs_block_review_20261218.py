"""Run next to the opening audit script from the private five-input directory."""
import contextlib
import io
import json
import random
from collections import Counter, defaultdict
from datetime import date
from statistics import mean
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

with contextlib.redirect_stdout(io.StringIO()):
    import nhl_gs_duplicate_audit_20261218 as a

def read_sheet(name, cached):
    book = load_workbook(name, read_only=True, data_only=cached)
    it = book.worksheets[0].values
    header = next(it)
    t, k = header.index('Away'), header.index('Over Under')
    table = {i: (str(r[2])[:10], r[t:t+2], r[k], r[k+1]) for i, r in enumerate(it,2)}
    book.close()
    return table, get_column_letter(k+1)

def block(sheet, n):
    raw, cache, col = sheet
    d, _, total, aux = raw[n]
    first = raw[n+1][0]
    end = n
    while end+1 in raw and raw[end+1][0] == first and raw[end+1][1] != ('Away Goals','Home Goals'):
        end += 1
    b = [raw[i] for i in range(n+1,end+1)]
    games = a.schedule.get(first, [])
    matches = bool(games) and Counter(x[1] for x in b) == Counter(g[:2] for g in games)
    literal = all(type(x[2]) in (float,int) and 2 <= x[2] <= 12 for x in b)
    s = sum(x[2] for x in b) if literal else None
    has_formula = str(aux).startswith('=')
    formula = has_formula and aux == f'=SUM({col}{n+1}:{col}{end})' and cache[n][3] == s
    regular = bool(games) and all(x[2]=='R' for x in games)
    ok = (matches and regular and literal and type(total) in (int,float)
          and total >= 10 and (not has_formula or formula))
    key = (d, total, first, tuple((x[1],x[2]) for x in b),has_formula,formula)
    return dict(first=first, count=len(b), matches=matches, regular=regular,
                ok=ok, total=total, s=s, formula=formula, has_formula=has_formula, key=key)

sheets = []
for filename in list(a.pins)[:2]:
    raw, col = read_sheet(filename, False)
    sheets.append((raw, read_sheet(filename,True)[0],col))

review = defaultdict(list)
for r in a.manual:
    d, n = r['date'], int(r['row'])
    if d not in a.dup:
        continue
    b = block(sheets[0 if r['source']=='original' else 1], n)
    b['copy'] = (b['key'] == block(sheets[1],n)['key']) if r['source']=='original' else None
    b['valid'] = (b['ok'] and d==b['first'] and b['copy'] is not False
                  and r['block_check']=='match')
    review[d].append(b)

sets = {'agree':sorted(a.consistent), 'double':[], 'conflict':[], 'none':[]}
for d,v in a.dup.items():
    if d not in a.consistent:
        sets[{0:'none',1:'conflict',2:'double'}[sum(x[1] for x in v)]].append(d)
assert list(map(len,sets.values())) == [7,1,16,5]
result = {}
added = {}
for name, days in sets.items():
    items = [b for d in days for b in review[d]]
    chosen = [b for b in items if b['valid']]
    other = [b for d in days for b in review[d] if b['first'] != d]
    result[name] = dict(dates=len(days), headers=len(items), verified_rows=len(chosen),
        verified_dates=sum(any(b['valid'] for b in review[d]) for d in days),
        original=sum(b['copy'] is not None for b in items),
        replicated=sum(b['copy'] is True for b in items),
        valid_formulas=sum(b['formula'] for b in chosen),
        different_date=len(other), later=sum(b['first']>d for d in days for b in review[d]),
        different_schedule_exact=sum(b['matches'] for b in other),
        different_schedule_clean=sum(b['ok'] for b in other),
        other_sums_verified=sum(b['formula'] for b in other),
        same_date_failures=sum(b['first']==d and not b['valid'] for d in days for b in review[d]))
    if name not in ('agree','double'):
        continue
    for d in days:
        v = review[d]
        q = [b for b in v if b['valid']]
        if not q or len({b['total'] for b in v}) != 1:
            continue
        if name=='double' and (len(q)!=2 or q[0]['key']!=q[1]['key']):
            continue
        if name=='agree' and (len(q)!=1 or any(b['first']==d and not b['valid'] for b in v)):
            continue
        added[d] = q[0]
assert not set(added) & a.single
assert len(added)==7 and sum(b['count'] for b in added.values())==51
assert sum(b['formula'] for b in added.values())==5
assert len(review['2021-05-05'][0]['key'][3]) > 9
assert sum(x['headers'] for x in result.values())==67
# Outcomes enter only after classification.
goals = Counter()
for g in a.records(list(a.pins)[2]):
    if g['game_type']=='R':
        goals[g['date']] += int(float(g['total_goals']))
base = {}
for d,r in a.baseline.items():
    assert goals[d]==float(r['actual_goals']) and r['price_eligibility']=='BLOCKED'
    base[d] = (float(r['stored_total']),float(r['game_line_sum']),int(r['games']))
extra = {d:(b['total'],b['s'],b['count']) for d,b in added.items()}

def intervals(values, reps):
    weeks = defaultdict(list)
    for d,pair in values.items():
        weeks[date.fromisoformat(d).isocalendar()[:2]].append(pair)
    blocks = list(weeks.values())
    rng = random.Random(20261218)
    samples = [[],[]]
    for _ in range(reps):
        draw = [p for b in rng.choices(blocks,k=len(blocks)) for p in b]
        for j in (0,1):
            samples[j].append(sum(p[j] for p in draw)/len(draw))
    for s in samples:
        s.sort()
    return dict(weeks=len(blocks),ci=[[s[reps//40-1],s[-reps//40-1]] for s in samples])

def summary(data):
    pairs = {d:(x-y,abs(x-goals[d])-abs(y-goals[d])) for d,(x,y,n) in data.items()}
    return dict(n=len(data), games=sum(v[2] for v in data.values()),
                premium=mean(z[0] for z in pairs.values()), above=sum(z[0]>0 for z in pairs.values()),
                manual=mean(abs(v[0]-goals[d]) for d,v in data.items()),
                raw=mean(abs(v[1]-goals[d]) for d,v in data.items()),
                delta=mean(z[1] for z in pairs.values()), **intervals(pairs,10000))

result['descriptive'] = {k:summary(v) for k,v in {
    'base':base,'expanded':base|extra,'additional':extra,
    'formula_additions':{d:v for d,v in extra.items() if added[d]['formula']}}.items()}
assert abs(result['descriptive']['base']['delta']+3/78)<1e-10

def forecasts(data, warm, rounded):
    history = []
    rows = {}
    for d in sorted(data):
        x,y,n = data[d]
        if len(history)>=warm:
            shift = mean(history)
            if rounded:
                shift = ((shift * 2 + 0.5) // 1) / 2
            rows[d] = (y,y+shift)
        history.append(x-y)
    return rows

def evaluate(rows, bootstrap=False):
    entry = {}
    pairs = {}
    for key,target in [('line',{d:b[0] for d,b in base.items()}),('goal',goals)]:
        raw = [abs(x-target[d]) for d,(x,y) in rows.items()]
        pred = [abs(y-target[d]) for d,(x,y) in rows.items()]
        entry[key] = [mean(raw),mean(pred),mean(pred)-mean(raw)]
        for d,x,y in zip(rows,raw,pred):
            pairs.setdefault(d,[]).append(y-x)
    return dict(n=len(rows),start=min(rows),end=max(rows),**entry,
                **(intervals(pairs,20000) if bootstrap else {}))

grid = {}
for warm in [5,10,20]:
    for rounded in [True,False]:
        rows = forecasts(base,warm,rounded)
        grid[str(warm)+('_half' if rounded else '_continuous')] = evaluate(rows,True)
primary = forecasts(base,10,True)
assert len(primary)==68 and all(y-x==1 for x,y in primary.values())
assert abs(grid['10_half']['line'][2]+36/68)<1e-10
assert abs(grid['10_half']['goal'][2]-2/68)<1e-10
assert len({gid for r in a.baseline.values() for gid in r['game_ids'].split('|')})==581
for d in primary:
    future = {k:v for k,v in base.items() if k<d}
    future[d]=(999,base[d][1],base[d][2])
    assert forecasts(future,10,True)[d]==primary[d]
for tag,func in [('source',lambda d:a.baseline[d]['source']),
                 ('size',lambda d:['1-3','4-6','7-9','10-12','13+'][min(4,(base[d][2]-1)//3)]),
                 ('season',lambda d:int(d[:4])+int(int(d[5:7])>=7))]:
    parts=defaultdict(dict)
    for d,v in primary.items():
        parts[str(func(d))][d]=v
    assert sum(map(len,parts.values()))==68
    grid[tag]={k:evaluate(v,tag=='source' and k=='original') for k,v in parts.items()}
result['A2']=grid
print(json.dumps(result,indent=2,sort_keys=True))
