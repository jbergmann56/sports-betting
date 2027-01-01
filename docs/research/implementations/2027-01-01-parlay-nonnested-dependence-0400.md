# Parlay research — 2027-01-01 04:00 CT
Night starting 2026-12-31. Opening plan 36078e4f667c9afb0ee641be6b1ee0b4646fbd4e unchanged. Read previous checkpoint bda338122ce18eff20a081fafee5b6f829d89059; PR95 open draft, 133 commits / 135 changed files at entry. Both entry workflows successful (53116428792, 53116428845). 

## E2/E1/E5 gates
Complete direct listing of daily scoring and P7 review roots still shows no later sealed December31 scoring/outcome review. 22 strict, four provisional, one supplemental, seven pending. 27/34 outcome coverage; no new independent games. Listed P6 original and verified directories (seven files each), P7 commitment (nine files), P7 source folder (two files); no explicitly frozen per-game non-nested joint matrix among these inventories. Recovered model, receipt, calibration, forward, research, lock, review, grades and games (nine files; eight fingerprinted against lock/receipts, review is parent metadata). Reconstructed joint distributions from frozen support and parameters, not a newly discovered independently frozen matrix. Direct git ls-remote failed exit128 DNS. Prior E1 9/160 upstream pairs, E5 41/260 core, 30 fingerprints, 287 inventory incl 27 self-tests unchanged.

## E3 — non-nested, push-aware reconstructed joint diagnostic
Baseline P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1; challenger P7 NCAAFB_P7_JOINT_TILT_20261219_V1. Independence control uses outer product of each model's exact marginal W/P/L distributions. Hypothesis: joint analog support improves non-nested outcome scoring compared with its own marginal independence control. Original cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, seal Dec20 04:48:29Z. 2851 physical support rows (2015–22), reflected for symmetry, 2026 tilt parameter vintage trained on declared 2023–25 data. Original 204 sides/34 physical games, six suspended sides excluded. One home ML or home spread and one over total per game. Score separately 22 strict and 26 combined including four prior provisional outcomes; exclude start-time exception and seven pending. Reconstruct 3x3 W/P/L joint probabilities using common weighted margin/total support. 136 matrices across 34 games × 2 pairs × 2 versions, 816 scalar marginal checks, max deviation 1.77636e-15; 132 strict rows exactly preserve original frozen fields. Mean P6-P7 joint total variation across 34 games ML-total .025379, spread-total .024964.

| population | pair | model | observed both | joint both | independent both | joint Brier | ind Brier | joint log loss | ind log loss |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
|22 strict|ML-total|P6|5/22|.305742001|.303910436|.349736010|.349329667|1.300321702|1.297018066|
|22 strict|ML-total|P7|5/22|.295308271|.293265016|.350536421|.350072831|1.304850372|1.300804360|
|22 strict|spread-total|P6|4/22|.269679157|.265876755|.394449449|.391601075|1.517117155|1.503047297|
|22 strict|spread-total|P7|4/22|.259465655|.255630698|.397077397|.394071853|1.532857675|1.516443720|
|26 combined|ML-total|P6|6/26|.306392550|.304472817|.347091194|.346765508|1.291469504|1.289589150|
|26 combined|ML-total|P7|6/26|.296059602|.293945745|.346355243|.345977181|1.290320763|1.287797167|
|26 combined|spread-total|P6|4/26|.271514126|.268070429|.398006525|.395616208|1.564167971|1.555406875|
|26 combined|spread-total|P7|4/26|.261405617|.257940337|.398426016|.395930101|1.571357241|1.560945924|

Half categorical Brier, natural log loss. One observed spread push retained in combined population; no other observed pushes. Independence is descriptively better for both metrics in all eight comparisons; very small differences in joint win probability. 20,000 paired physical-game bootstrap draws per contrast; all intervals include zero. Combined joint-minus-ind Brier 95% intervals: ML P6 [-.00101701,.00172847], P7 [-.00106291,.00182620]; spread P6 [-.00070737,.00685312], P7 [-.00064314,.00712808]. Combined P7-minus-P6 joint Brier ML -.000735951 [-.006355,.0047883], spread +.000419491 [-.00446355,.00526326]. Strict contrasts likewise include zero. Small overlapping samples, retrospective historical data availability, no independently frozen joint outputs, no price/settlement validation for actual parlays. No certification of general joint calibration, no P&L and no promotion.

### Reproducible core (executed local Python, private inputs only)
```python
import hashlib,json,sys
from pathlib import Path
import numpy as np,pandas as pd
p=Path(sys.argv[1]); H=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest(); J=lambda n:json.loads((p/n).read_bytes()); C=lambda n:pd.read_csv(p/n)
l,r,m,c,v=map(J,['lock.json','receipt.json','model.json','calibration.json','review.json'])
assert H('lock.json')==v['lock']=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b'
assert H('receipt.json')==l['phase6_receipt']; assert H('model.json')==l['phase6_sha256']==r['outputs']['model.json'];assert H('research.csv')==r['outputs']['research.csv']
for n in ['forward.csv','calibration.json']:assert H(n)==l['hashes'][n]
for n in ['grades.csv','games.csv']:assert H(n)==v['hashes'][n]
f,b,g,s=map(C,['forward.csv','research.csv','games.csv','grades.csv']);b=b[b.status=='SCORED_EV'].set_index('quote_id');assert len(f)==len(b)==204 and f.espn_id.nunique()==34 and f.quote_id.is_unique and set(f.quote_id)==set(b.index)
assert len(s)==132 and s.espn_id.nunique()==22 and s.quote_id.is_unique
pd.testing.assert_frame_equal(s[f.columns].set_index('quote_id').sort_index(),f[f.quote_id.isin(s.quote_id)].set_index('quote_id').sort_index(),check_dtype=False)
assert set(s.espn_id)==set(g.loc[g.state=='FINAL','espn_id']);assert (pd.Timestamp(l['sealed'])<pd.to_datetime(f.start_utc,utc=True)).all()
scores={401874429:(18,22),401874396:(0,30),401874430:(24,35),401874431:(28,31)};assert set(scores)<=set(g.loc[g.state=='PENDING','espn_id'])
settled={(x.espn_id,x.market,x.side):x.result for x in s.itertuples()}; state={'WIN':0,'PUSH':1,'LOSS':2}
a=np.array([x[3:] for x in m['support']],float); strength,points,margin,total=np.vstack([a,a*[-1,1,-1,1]]).T
feat=np.stack([margin/20,(total-55)/20,(total-55)/20,(margin/20)**2,((total-55)/20)**2],axis=-1); beta=np.array(c['2026']['beta']);out=[]; deviations=[]; tv=[]; count=0
for gid,x in f.groupby('espn_id'):
 q=b.loc[x.quote_id]; assert q.strength_diff.nunique()==q.expected_points_input.nunique()==1
 st,pt=q.iloc[0][['strength_diff','expected_points_input']];d=((strength-st)/m['bandwidth'][0])**2+((points-pt)/m['bandwidth'][1])**2
 for scale in m['scales']:
  w=np.exp(-.5*d/scale**2);w/=w.sum()
  if 1/np.square(w.reshape(2,-1).sum(axis=0)).sum()>=m['min_games']:break
 else:raise AssertionError('ESS')
 u=w*np.exp(feat@(np.array([st/15,(pt-55)/10,1,1,1])*beta));u/=u.sum();assert 1/np.square(u.reshape(2,-1).sum(axis=0)).sum()>=10
 for name,market in [('ML-total','Moneyline'),('Spread-total','Spread')]:
  A=x[(x.market==market)&(x.side=='Home')].iloc[0];B=x[(x.market=='Total')&(x.side=='Over')].iloc[0];ea=-margin+(A.line if market=='Spread' else 0);eb=total-B.line
  ia=np.where(ea>0,0,np.where(ea==0,1,2));ib=np.where(eb>0,0,np.where(eb==0,1,2)); mats=[]
  for pref,weight in [('raw',w),('cal',u)]:
   mat=np.bincount(3*ia+ib,weights=weight,minlength=9).reshape(3,3); ma=mat.sum(1);mb=mat.sum(0);ind=np.outer(ma,mb);assert np.isclose(mat.sum(),1) and (mat>=0).all()
   for z,probs in [(A,ma),(B,mb)]:
    target=z[[pref+'_p_win',pref+'_p_push',pref+'_p_loss']].astype(float).to_numpy();deviations.extend(abs(target-probs));assert np.max(abs(target-probs))<1e-10
   mats.append(mat);count+=1
   if gid in scores:
    ap,hp=scores[gid]; aa=hp-ap+(A.line if market=='Spread' else 0);bb=ap+hp-B.line; k=(0 if aa>0 else 1 if aa==0 else 2,0 if bb>0 else 1 if bb==0 else 2);pop='provisional'
   elif (gid,market,'Home') in settled:
    k=(state[settled[gid,market,'Home']],state[settled[gid,'Total','Over']]);pop='strict'
   else:continue
   y=np.zeros((3,3));y[k]=1;assert min(mat[k],ind[k])>0
   out.append(dict(gid=gid,pop=pop,pair=name,model=pref,obs=int(k==(0,0)),joint=mat[0,0],ind=ind[0,0],cov=mat[0,0]-ind[0,0],bs_joint=.5*np.square(mat-y).sum(),bs_ind=.5*np.square(ind-y).sum(),ll_joint=-np.log(mat[k]),ll_ind=-np.log(ind[k]),push=int(1 in k)))
  tv.append((name,.5*np.abs(mats[0]-mats[1]).sum()))
assert count==136 and max(deviations)<1e-10
print('hashes 8 verified; rows',len(f),'joint matrices',count,'marginal comparisons',len(deviations),'max error',max(deviations));print('support',len(a),'years',min(x[0] for x in m['support']),max(x[0] for x in m['support']));print('TV',pd.DataFrame(tv,columns=['pair','tv']).groupby('pair').mean())
t=pd.DataFrame(out);rng=np.random.default_rng(20270101)
for pop,z in [('strict',t[t['pop']=='strict']),('combined',t)]:
 print(pop, 'n',z.gid.nunique());print(z.groupby(['pair','model']).mean(numeric_only=True).drop(columns='gid').to_string(float_format=lambda x:f'{x:.9f}'))
 for pair,zz in z.groupby('pair'):
  for mod,zzz in zz.groupby('model'):
   delta=(zzz.bs_joint-zzz.bs_ind).to_numpy(); ii=rng.integers(0,len(delta),(20000,len(delta))); print(pair,mod,'joint-ind Brier CI',np.quantile(delta[ii].mean(axis=1),[.025,.975]))
  piv=zz.pivot(index='gid',columns='model',values='bs_joint');delta=(piv.cal-piv.raw).to_numpy();ii=rng.integers(0,len(delta),(20000,len(delta)));print(pair,'P7-P6 joint Brier',delta.mean(),np.quantile(delta[ii].mean(axis=1),[.025,.975]))
```

## Public offer check
Jan1 primary generic and static specials overview display the same three soccer promotions; static generic still Dec31. Primary and static main boards agree on four listed college games, other indexed primary/football snapshots differ for Iowa–Notre Dame and BYU–Georgia totals and Oklahoma–Wisconsin spread. No synchronized standard combined and leg quotes, no authenticated combined offer admitted. Sources https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials ; https://static.bovada.lv/sports ; https://static.bovada.lv/sports/football .

## Checkpoint
Executed local Python exit0; eight fingerprint checks, 132 exact frozen rows, 136 normalized joint matrices, 816 marginal checks; 240,000 bootstrap draws across 12 contrasts (overlapping populations, not independent). No permanent regression tests added. E3 advanced reconstructed non-nested diagnostic, zero qualifying independent empirical joint observations; E2 partial; E1 9/160; E5.1 blocked; E5.3 outstanding; E4 blocked zero authenticated standard offers. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending. Next later sealed receipts/disjoint cohorts, then historical source fingerprints or consolidated regression. No production, champion, sizing, account data, actual cash P&L or wagering changes. No private source paths or raw files committed.
