# Parlay research — 2027-01-01 03:00 CT
Night starting 2026-12-31; opening plan 36078e4f667c9afb0ee641be6b1ee0b4646fbd4e unchanged. Entry bafc063f218f904bc8c9d9c7e61f6295d264c05f read back; PR95 open draft (132 commits/134 files), PR31 closed unmerged. Entry Actions Research path guard and Verify repository contracts both success (53110607703,53110607757).

## E2/E1 — source gates
Re-listed complete daily and Phase7 review roots; no later December31 sealed run or outcome review. Latest daily run Dec30 23:14 CT, latest outcome review Dec30 19:09 CT. 22 strict, four provisional, one supplemental exception, seven pending; 27/34 overall unchanged. Historical derived validation folder listing returned HTTP404; parent and upstream archive listing succeeded (352 objects). No new upstream byte verification, 9/160 remain verified per earlier checkpoint. Direct git ls-remote exit128 DNS; consolidated execution blocked, 41/260 core, 30 prior fingerprints, 287 inventory incl27 self-tests unchanged. E5.3 outstanding.

## E3 — structural dependence diagnostic (independent fallback, not empirical certification)
Hypothesis: independence between same-game home moneyline win and home spread cover assigns mass to logically impossible states. Baseline P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1; challenger P7 NCAAFB_P7_JOINT_TILT_20261219_V1. Original cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, seal Dec20 04:48:29Z. Retrieved original lock.json (1494 bytes), forward.csv (180847), review.json (10802), grades.csv (123692), games.csv (2416); four pinned hashes passed; all 132 strict rows retain original forecast fields. 34 games/204 frozen sides. Use exactly one home ML and one home spread forecast per physical game, 34 distinct pairs (22 negative home lines, 12 positive); all 68 model-pair marginal order checks passed. Score 22 strictly settled games and separately 26 including four previously reported provisional outcomes; exclude start-time exception and seven pending. Spread push treated as non-win for binary event diagnostic only, not as a parlay loss or payout. No prices or refreshed forecasts used.

If A=home ML win, B=home spread win, negative/zero home line implies B subset A; positive home line implies A subset B. Thus q=P(A and B)=min(pA,pB), not pA*pB. Four-category vector (both,A-only,B-only,neither)=(q,pA-q,pB-q,1-pA-pB+q). Compare independence product versus structural nesting with each model's frozen marginals. Both vectors normalize and preserve marginals; no impossible observed states. Half categorical Brier and natural-log loss. This reconstructs only logically nested event intersections, NOT independently frozen general joint probabilities, actual SGP prices, or payout distributions.

| population | model | observed both | mean independence q | mean nested q | impossible mass independence | Brier independent | Brier nested | log loss independent | log loss nested |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|22 strict|P6|10/22|.276196682|.457750192|.181553510|.383951146|.290307538|1.427477789|.892821440|
|22 strict|P7|10/22|.280488425|.459318650|.178830225|.384547823|.291221586|1.431056262|.896276403|
|26 combined|P6|13/26|.279869103|.466147189|.186278086|.374208966|.292563785|1.390784598|.918163252|
|26 combined|P7|13/26|.284510803|.468154034|.183643231|.374040126|.292823538|1.391757861|.919533864|

Nested impossible mass zero in each population/model. Across all 34 frozen games independent mean impossible mass P6 .176115226, P7 .173066851. The structural result follows from settlement definitions; the descriptive accuracy differences use small, overlapping populations with retrospective feature sources. No inference of independent prospective performance or economic superiority; no new qualified empirical joint observations. This is a supplemental structural diagnostic, not a new independent cohort or certification of the full joint distribution. Baseline P6 slightly lower nested scores in both evaluation populations; no inferential claim.

### Executed reproduction (private input files only)
```python
import hashlib,json,sys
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
 if row.market=='Total':m=(a+h-row.line)*(1 if row.side=='Over' else -1)
 else:
  m=(h-a)*(1 if row.side=='Home' else -1)
  if row.market=='Spread':m+=row.line
 return 'WIN' if m>0 else 'LOSS' if m<0 else 'PUSH'
n['result']=n.apply(grade,axis=1)
def joint(a,b,nested):
 q=min(a,b) if nested else a*b
 return np.array([q,a-q,b-q,1-a-b+q])
assert np.allclose(joint(.6,.4,True),[.4,.2,0,.4]);assert np.allclose(joint(.6,.4,False),[.24,.36,.16,.24])
for label,d in [('strict',s),('combined',pd.concat([s,n],ignore_index=True))]:
 rows=[]
 for gid,x in d.groupby('espn_id'):
  a=x[(x.market=='Moneyline')&(x.side=='Home')].iloc[0];b=x[(x.market=='Spread')&(x.side=='Home')].iloc[0]
  assert a.result in ['WIN','LOSS']
  wa=int(a.result=='WIN');wb=int(b.result=='WIN'); k={(1,1):0,(1,0):1,(0,1):2,(0,0):3}[wa,wb]
  assert (not wb or wa) if b.line<=0 else (not wa or wb)
  for pref in ['raw','cal']:
   pa=float(a[pref+'_p_win']);pb=float(b[pref+'_p_win']);assert 0<=pa<=1 and 0<=pb<=1
   assert (pb<=pa+1e-9) if b.line<=0 else (pa<=pb+1e-9)
   y=np.eye(4)[k];ni=joint(pa,pb,False);ne=joint(pa,pb,True)
   for v in [ni,ne]:assert np.all(v>=-1e-9) and np.isclose(v.sum(),1) and np.isclose(v[0]+v[1],pa) and np.isclose(v[0]+v[2],pb)
   assert ne[k]>0 and ni[k]>0
   rows.append(dict(model=pref,win_both=int(k==0),push=int(b.result=='PUSH'),fav=int(b.line<=0),ind_impossible=ni[2 if b.line<=0 else 1],nested_impossible=ne[2 if b.line<=0 else 1],ind_q=ni[0],nested_q=ne[0],ind_bs=.5*((ni-y)**2).sum(),nested_bs=.5*((ne-y)**2).sum(),ind_ll=-np.log(ni[k]),nested_ll=-np.log(ne[k])))
 t=pd.DataFrame(rows)
 print(label,len(t)//2,'games; counts',t[t.model=='raw'][['win_both','push','fav']].sum().to_dict())
 print(t.groupby('model').mean().to_string(float_format=lambda x:f'{x:.9f}'))
a=f[(f.market=='Moneyline')&(f.side=='Home')].set_index('espn_id');b=f[(f.market=='Spread')&(f.side=='Home')].set_index('espn_id')
assert len(a)==len(b)==34 and set(a.index)==set(b.index);b=b.loc[a.index]
for pref in ['raw','cal']:
 u=a[pref+'_p_win'];v=b[pref+'_p_win']
 assert np.max(np.where(b.line<=0,v-u,u-v))<=1e-9
 print(pref,'independent impossible mean',np.mean(np.where(b.line<=0,(1-u)*v,u*(1-v))))
```

## E2 — public offers
Jan1 primary generic booster, dated Jan1 page and static specials overview all show three matching soccer promotions; static generic booster still shows Dec31 offerings. Six NFL and five CFB combinations match between dated Dec31 and static generic listings, but membership differs. Promotional listings only; no synchronized standard combined/leg capture or full settlement evidence; zero new qualifying offers. Sources https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials ; https://www.bovada.lv/sports/specials/parlay-booster/friday-january-1st-202701012300 ; https://www.bovada.lv/sports/specials/parlay-booster/thursday-december-31st-202612312305 .

## Checkpoint
Two local Python executions successful; four pinned hashes and 132 frozen rows verified; two synthetic joint-vector fixtures passed; 68 model-pair ordering checks across original frozen cohort; four-category normalization/marginal checks and observed nesting passed for 22 strict and 26 combined (overlapping, not additive). No permanent tests added. E2 partial, E5.1 blocked, E5.3 outstanding, E1 9/160 and point-in-time availability unresolved, E3 structural diagnostic advanced but qualifying empirical observations zero, E4 blocked authentic standard offers zero. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending. Next: later sealed receipts/disjoint prospective cohorts, independent frozen general joint distributions (spread-total, ML-total) with explicit push states; if unavailable continue upstream integrity or regression. No production changes, promotion, wagers, actual P&L, private source locators or private raw data published.
