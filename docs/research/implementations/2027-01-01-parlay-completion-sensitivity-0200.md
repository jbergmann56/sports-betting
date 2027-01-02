# Parlay research — 2027-01-01 02:00 CT
Night starting 2026-12-31; opening plan 36078e4f667c9afb0ee641be6b1ee0b4646fbd4e unchanged. Entry dfa37e842897a265b84d7c050946f84084f11435 read back; PR95 open draft, 131 commits/133 changed files; PR31 closed. Entry Research path guard and Verify repository contracts both success. No promotion, production changes, account records or wagering.

## E2 — missing-outcome and date-cluster sensitivity
Both archive roots rechecked, no later sealed scoring or settlement directory than Dec30 23:14 and 19:09 CT respectively. NCAA schedule confirms seven remaining original games Jan1–2 (three and four); https://www.ncaa.com/news/football/article/2026-12-30/2026-27-college-football-bowl-game-schedule-scores-tv-channels-times . No new strict or provisional outcomes. Advance independent robustness analysis: does remaining settlement uncertainty or date clustering change the descriptive model ranking? Baseline P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1, challenger P7 NCAAFB_P7_JOINT_TILT_20261219_V1. Declared feature cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, sealed Dec20 04:48:29Z. Five original private files retrieved (lock.json 1494, forward.csv 180847, review.json 10802, grades.csv 123692, games.csv 2416 bytes). Four pinned hashes independently checked; review used as prior verified receipt, not newly independently authenticated. Exact frozen-field equality across all 132 strict rows. Four prior public provisional results reused as identified at midnight, not new observations. 26 games/156 sides over nine CT dates; exclude start-time exception, seven pending (42 sides), no refreshed forecasts. Half categorical Brier, paired mean by physical game. Date-cluster bootstrap samples nine dates with replacement 20,000 times (seed 20270101), weighting games equally within each draw; descriptive only. Leave-one-game and leave-one-date ranges. For each market independently enumerate all complementary W/L assignments and P/P only for integer lines in spreads and totals, no moneyline tie. No price assumptions. Completion bounds on 33 games excluding exception; not joint cross-market bounds or probability intervals.

| Market | Mean P7-P6 | P7 lower BS games | Leave one game range | Leave one date range | Date bootstrap 95% interval | 33-game completion range | scenarios |
|---|---:|---:|---|---|---|---|---:|
| ML | -.001362135 | 18/26 | [-.002639964,-.001006266] | [-.002956242,-.000736503] | [-.003972950,.001995372] | [-.002184436,.002469759] | 128 |
| Spread | .001512810 | 15/26 | [.000437156,.001923132] | [-.000095934,.002425719] | [-.001405791,.005251507] | [-.000206220,.003156387] | 432 |
| Total | .000696148 | 12/26 | [-.000826402,.002133697] | [-.001963642,.003031191] | [-.007133538,.009949166] | [-.006107967,.004949378] | 192 |

All three date intervals and all completion ranges include zero. ML descriptive ranking robust to dropping one observed game/date but not missing outcomes; spread ranking robust to one game omission but not one date; total ranking sensitive to either. More spread games have lower P7 score but larger deteriorations outweigh improvements. Nine dates are not necessarily independent; provisional outcomes, retrospective feature availability and selective observation remain limitations. No independent joint calibration or economic advantage established. Exhaustive 752 total market-specific scenario checks match separable extrema; this is sensitivity, not simulated future outcomes or cash P&L.

### Executed Python reproduction (private inputs only)
```python
import hashlib,json,sys,itertools
from pathlib import Path
import numpy as np,pandas as pd
p=Path(sys.argv[1]); H=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest()
l=json.loads((p/'lock.json').read_bytes());r=json.loads((p/'review.json').read_bytes())
assert H('lock.json')==r['lock']=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b'
assert H('forward.csv')==l['hashes']['forward.csv']
for n in ['games.csv','grades.csv']:assert H(n)==r['hashes'][n]
f=pd.read_csv(p/'forward.csv');g=pd.read_csv(p/'games.csv');s=pd.read_csv(p/'grades.csv')
assert len(f)==204 and f.espn_id.nunique()==34 and f.quote_id.is_unique
assert len(s)==132 and s.espn_id.nunique()==22 and s.quote_id.is_unique
pd.testing.assert_frame_equal(s[f.columns].set_index('quote_id').sort_index(),f[f.quote_id.isin(s.quote_id)].set_index('quote_id').sort_index(),check_dtype=False)
assert set(s.espn_id)==set(g.loc[g.state=='FINAL','espn_id'])
assert (pd.Timestamp(l['sealed'])<pd.to_datetime(f.start_utc,utc=True)).all()
scores={401874429:(18,22),401874396:(0,30),401874430:(24,35),401874431:(28,31)}
assert set(scores)<=set(g.loc[g.state=='PENDING','espn_id'])
n=f[f.espn_id.isin(scores)].copy()
def grade(row):
 a,h=scores[row.espn_id]
 if row.market=='Total': m=(a+h-row.line)*(1 if row.side=='Over' else -1)
 else:
  m=(h-a)*(1 if row.side=='Home' else -1)
  if row.market=='Spread':m+=row.line
 return 'WIN' if m>0 else 'LOSS' if m<0 else 'PUSH'
n['result']=n.apply(grade,axis=1)
d=pd.concat([s,n],ignore_index=True)
assert len(d)==156 and d.espn_id.nunique()==26
assert all(len(x)==2 and (set(x.result)=={'WIN','LOSS'} or set(x.result)=={'PUSH'}) for _,x in d.groupby(['espn_id','market']))
for pref in ['raw','cal']:
 v=f[[pref+'_p_'+z for z in ['win','push','loss']]].to_numpy(); assert np.allclose(v.sum(1),1,atol=1e-9) and np.all(v>=0)
 y=np.eye(3)[d.result.map({'WIN':0,'PUSH':1,'LOSS':2}).to_numpy()];v=d[[pref+'_p_'+z for z in ['win','push','loss']]].to_numpy();d[pref+'_bs']=.5*((v-y)**2).sum(1)
d['delta']=d.cal_bs-d.raw_bs
d['day']=pd.to_datetime(d.start_utc,utc=True).dt.tz_convert('America/Chicago').dt.date.astype(str)
pending=f[~f.espn_id.isin(d.espn_id)&f.espn_id.isin(g.loc[g.state=='PENDING','espn_id'])]
assert len(pending)==42 and pending.espn_id.nunique()==7
print('pending dates',pd.to_datetime(pending.start_utc,utc=True).dt.tz_convert('America/Chicago').dt.date.value_counts().to_dict())
def score_delta(x,labels):
 y=np.eye(3)[labels];a=x[['raw_p_win','raw_p_push','raw_p_loss']].to_numpy();b=x[['cal_p_win','cal_p_push','cal_p_loss']].to_numpy();return float(.5*(((b-y)**2).sum(1)-((a-y)**2).sum(1)).mean())
for market,h in d.groupby('market'):
 v=h.groupby(['espn_id','day']).delta.mean().reset_index(); days=v.groupby('day').delta.agg(['sum','count']); loo=(v.delta.sum()-v.delta)/(len(v)-1); lod=(v.delta.sum()-days['sum'])/(len(v)-days['count']); bounds=[]; scenarios=[]
 for _,x in pending[pending.market==market].groupby('espn_id'):
  assert len(x)==2
  if market=='Spread':assert abs(x.line.sum())<1e-9
  if market=='Total':assert x.line.nunique()==1
  candidates=[score_delta(x,[0,2]),score_delta(x,[2,0])]
  if market!='Moneyline' and float(x.line.iloc[0]).is_integer():candidates.append(score_delta(x,[1,1]))
  bounds.append((min(candidates),max(candidates),len(candidates))); scenarios.append(candidates)
 low=(v.delta.sum()+sum(t[0] for t in bounds))/33;high=(v.delta.sum()+sum(t[1] for t in bounds))/33
 all_sums=np.array([sum(z) for z in itertools.product(*scenarios)]); assert np.isclose(low,(v.delta.sum()+all_sums.min())/33) and np.isclose(high,(v.delta.sum()+all_sums.max())/33); print(market,"scenario_count",len(all_sums))
 rng=np.random.default_rng(20270101);idx=rng.integers(0,len(days),size=(20000,len(days)));boot=days['sum'].to_numpy()[idx].sum(1)/days['count'].to_numpy()[idx].sum(1)
 print(market,dict(games=len(v),days=len(days),mean=v.delta.mean(),p7_better=int((v.delta<0).sum()),ties=int((v.delta==0).sum()),loo=[loo.min(),loo.max()],lod=[lod.min(),lod.max()],cluster_ci=np.quantile(boot,[.025,.975]).tolist(),completion=[low,high],push_eligible=sum(t[2]==3 for t in bounds)))
```

## E2 — public offer provenance
Jan1 public checks primary/static booster, dated Jan1 page, static specials and dated Dec31 page. Six NFL identities agree across primary/static; five CFB identities agree static/overview; four NBA late-game identities overlap with one price discrepancy; three Jan1 soccer identities agree primary/dated. All promotional listings, no synchronized original standard combined quote or leg capture. Zero new qualifying offers. Sources https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials ; https://www.bovada.lv/sports/specials/parlay-booster/friday-january-1st-202701012300 .

## Checkpoint
Local Python exit0 twice, four hash checks, 132 frozen rows verified, 156 graded sides normalized/complementary, 752 scenario enumeration checks (3 extrema comparisons), 20k date draws per market. Direct git ls-remote DNS exit128; no consolidated tests executed or added. E5.1 blocked 41/260 core, E5.3 independent receipt outstanding, prior 30 fingerprints and 287 permanent inventory unchanged. E1 9/160 byte-verified, 151 remain, no new integrity work. E2 22 strict/4 provisional/1 exception/7 pending, 27/34 overall unchanged, no disjoint new cohort. E3 pending qualified joint observations (0), E4 blocked authentic combined offers (0). Formal 7/16 unchanged: complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Next: check later sealed receipts and disjoint prospective cohorts; if unavailable, resume additional original upstream integrity testing or consolidated execution when available. No actual P&L, private source locators, raw private records or secrets published.