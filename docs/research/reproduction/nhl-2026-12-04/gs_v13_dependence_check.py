"""Run from this directory with the local Gambling outputs directory as argument."""
import csv
import sys
import re
from pathlib import Path
from io import StringIO

import gs_v13_dependence as audit
import nhl_club_clock
from datetime import datetime
import sqlite3
import numpy as np
from scipy.stats import t
from collections import defaultdict

def check_errors(ledger, daily, tests):
    by_day=defaultdict(list)
    train=[g for g in ledger if g['status']=='TRAIN']
    for g in ledger:
        if g['status']=='EVALUATION':by_day[g['date']].append(g)
    def raw(j):
        vals=np.clip([r['margin'] for r in train if j is None or r['bucket']==j], -12,12)
        return len(vals),np.array([np.mean(vals),np.mean(vals**2)])
    pool=raw(None)[1]
    def smoothed(j):
        n,m=raw(j)
        return (n*m+100*pool)/(n+100)
    for r in daily:
        for model in ['v13','pooled']:
            rows=by_day[r['date']]
            mom=np.array([smoothed(g['bucket']) if model=='v13' else pool for g in rows])
            mu=mom[:,0]
            err=np.array([g['home_goals']-g['away_goals'] for g in rows])-mu
            v=(mom[:,1]-mu*mu).sum()
            cross=np.outer(err,err)
            expected=(err.sum(),v,np.trace(cross)/v,2*np.tril(cross,-1).sum()/v,cross.sum()/v-1)
            np.testing.assert_allclose(expected,[r[model+'_'+key] for key in ('bias','variance','individual','cross','relative_error_minus_one')],rtol=0,atol=1e-10)
    weeks=np.array([r['week'] for r in daily])
    for rec in tests:
        x=np.array([r['v13_'+rec['metric']] for r in daily])
        mean=np.linalg.lstsq(np.ones((len(x),1)),x,rcond=None)[0][0]
        residuals=x-mean
        block=(weeks[:,None]==weeks[None,:]).astype(float)
        se=np.sqrt((residuals@block@residuals)*28/27)/len(x)
        loo=[x[weeks!=k].mean() for k in set(weeks)]
        assert abs(se-rec['se'])<1e-12 and abs(mean-rec['mean'])<1e-12
        assert abs(t.cdf(-abs(mean/se),27)*2-rec['p'])<1e-12
        assert abs(min(loo)-rec['omit_week_min'])<1e-12 and abs(max(loo)-rec['omit_week_max'])<1e-12
    a,b,c=sorted(tests,key=lambda r:r['p'])
    np.testing.assert_allclose([a['holm'],b['holm'],c['holm']],np.minimum(1,np.maximum.accumulate([3*a['p'],2*b['p'],c['p']])),rtol=0,atol=1e-12)
    print('independent moments, covariance, omissions and Holm passed')


def check_clocks(clockfiles):
    _, receipts, members = [list(csv.DictReader(StringIO(b))) for b in clockfiles.values()]
    db=sqlite3.connect(':memory:')
    for tab,file in [('schedule','historical_market_recovery_index'),('sides','alternate_bovada_sides'),('sources','alternate_bovada_sources')]:
        with open(file+'.csv',encoding='utf8') as f:
            items=csv.reader(f)
            fields=next(items)
            assert all(re.fullmatch(r'[a-z0-9_]+',k) for k in fields)
            db.execute('create table '+tab+' ('+','.join(fields)+')')
            db.executemany('insert into '+tab+' values ('+','.join(['?']*len(fields))+')',items)
    found=db.execute("""with starts as (select date,count(*) n,min(start_time_utc) first from schedule group by date)
    select s.league_date,s.capture_utc,s.response_sha256,count(*) from sides s join schedule h on h.game_id=s.game_id and h.date=s.league_date
    join starts a on a.date=h.date join sources r using(capture_utc,original_url,response_sha256,request_utc,retrieved_utc)
    where s.capture_utc<strftime('%Y%m%d%H%M%S',a.first)
    group by s.league_date,s.capture_utc,s.response_sha256,s.original_url
    having count(distinct s.game_id)=a.n and count(*)=a.n*6""").fetchall()
    assert set(found)=={(r['date'],r['capture_utc'],r['response_sha256'],int(r['scheduled'])*6) for r in receipts} and len(found)==40
    assert all(m['capture_utc']==max(r[1] for r in found if r[0]==m['date']) for m in members)
    assert len({m['game_id'] for m in members})==len(members)==168

    db.close()
    print("All 40 date and response combinations and 168 latest members verified")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    games, dates = audit.replay(Path.home()/"Downloads", root/"NHL_RESEARCH_20261205_RECOVERED")
    daily, _, tests = audit.evaluate(games, dates)
    check_errors(games, daily, tests)
    clockfiles = nhl_club_clock.render(root)
    check_clocks(clockfiles)
    for name, data in {**clockfiles, **audit.render(games, dates)}.items():
        assert Path(name).read_text(encoding="utf8") == data
    print("All six reports reproduced")
