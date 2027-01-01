# Parlay research — 2027-01-01 00:00 CT
Night starting 2026-12-31; opening plan 36078e4f667c9afb0ee641be6b1ee0b4646fbd4e unchanged. Entry 2ccbf1c33321a35be09ddda46535dc5bfe213000, PR95 open draft (129 commits, 131 files), PR31 closed. Both entry CI workflows (Research path guard and Verify repository contracts) succeeded. Direct git ls-remote failed DNS exit 128; no consolidated suite execution.

## E2 — later outcomes
Hypothesis: new final public outcomes expand the provisional diagnostic without altering the frozen forecasts. Traversed NCAAFB archive root and Phase 7 review root; most recent sealed daily scoring directory remains Dec30 23:14 CT and latest original Phase7 settlement review remains Dec30 19:09 CT; no later sealed provider receipt located there. Recovered five original files (lock 1494, forward 180847, review 10802, games 2416, grades 123692 bytes). Lock matches pinned hash and review; forward/games/grades match original manifests; all 132 prior grade rows preserve frozen fields exactly. No private account records retrieved.

New public final outcomes on Dec31 (away, home):
- ESPN ID 401874429 Florida 18 Nebraska 22: https://huskers.com/news/2026/12/31/huskers-rally-for-22-18-win-over-no-18-florida ; https://floridagators.com/game-center/28496
- 401874396 SMU 0 UCLA 30: https://uclabruins.com/news/2026/12/31/no-15-ucla-sets-program-record-with-sun-bowl-romp ; https://smumustangs.com/sports/football/stats/2026/ucla/boxscore/14896
- 401874430 USC 24 Ole Miss 35: https://olemisssports.com/game-center/16652 ; https://usctrojans.com/game-center/35796
- 401874431 Baylor 28 Missouri 31: https://baylorbears.com/sports/football/stats/2026/missouri/boxscore/30242 ; https://www.nbcsports.com/college-football/news/matt-zollers-throws-3-td-passes-as-missouri-beats-baylor-31-28-in-fight-filled-texas-bowl
All four map to unique formerly PENDING IDs by matchup/date, with original pregame seal before scheduled start; public sources do not certify original provider ID/start timestamp or raw bookmaker provenance. Admit as provisional only, no strict upgrades. Seven remaining games scheduled Jan1–2 per NCAA https://www.ncaa.com/news/football/article/2026-12-30/2026-27-college-football-bowl-game-schedule-scores-tv-channels-times . Original 34 cohort now 22 strict settlement, 4 provisional, 1 separate start exception, 7 pending (27/34 evidence coverage vs 23/34). Four games/24 sides newly evaluated, 11 WIN, 11 LOSS, 2 PUSH (both complementary spreads in Baylor–Missouri); no new physical cohort membership.

P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 baseline; P7 NCAAFB_P7_JOINT_TILT_20261219_V1 challenger. Original feature cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, seal Dec20 04:48:29Z. No refit, no refreshed lines. Half categorical Brier and clipped log loss, mean over complementary sides, physical-game bootstrap (20,000 draws, seed 20261231) descriptive only.
| Population | Market | P6 BS | P7 BS | P6 LL | P7 LL | P7-P6 BS |
|---|---|---:|---:|---:|---:|---:|
| Strict 22 | ML | .218332565 | .217400219 | .624460285 | .622198773 | -.000932346 |
| Strict 22 | Spread | .300732562 | .303158280 | .830489517 | .837838133 | .002425719 |
| Strict 22 | Total | .234265019 | .237296210 | .672557781 | .678605586 | .003031191 |
| New provisional 4 | ML | .194377217 | .190651246 | .578929151 | .570688107 | -.003725971 |
| New provisional 4 | Spread | .322037610 | .318529425 | 1.173583589 | 1.160138541 | -.003508185 |
| New provisional 4 | Total | .232263800 | .220117210 | .669800963 | .645569503 | -.012146590 |
| Combined diagnostic 26 | ML | .214647127 | .213284992 | .617455496 | .614274055 | -.001362135 |
| Combined diagnostic 26 | Spread | .304010262 | .305523072 | .883273220 | .887422812 | .001512810 |
| Combined diagnostic 26 | Total | .233957139 | .234653287 | .672133655 | .673523112 | .000696148 |
Combined descriptive paired bootstrap 95% intervals: ML [-.00404446,.00200749], spread [-.00167282,.00517654], total [-.00830752,.00955428]. All cross zero. Game resampling ignores shared slate effects and selective outcome availability; not confirmatory prospective inference. Strict scores unchanged. No joint calibration, economic comparison or actual cash P&L.

### Reproduction (executed locally on authorized originals; no private files committed)
```python
import hashlib,json
from pathlib import Path
import numpy as np,pandas as pd
p=Path("PRIVATE_INPUTS")
H=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest()
l=json.loads((p/"lock.json").read_bytes()); r=json.loads((p/"review.json").read_bytes())
assert H("lock.json")==r["lock"]=="c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b"
assert H("forward.csv")==l["hashes"]["forward.csv"]
for name in ["games.csv","grades.csv"]: assert H(name)==r["hashes"][name]
f=pd.read_csv(p/"forward.csv"); old=pd.read_csv(p/"grades.csv"); games=pd.read_csv(p/"games.csv")
assert len(f)==204 and f.espn_id.nunique()==34 and f.quote_id.is_unique
assert len(old)==132 and old.quote_id.is_unique and old.espn_id.nunique()==22
pd.testing.assert_frame_equal(old[f.columns].set_index("quote_id").sort_index(),f[f.quote_id.isin(old.quote_id)].set_index("quote_id").sort_index(),check_dtype=False)
scores={401874429:(18,22),401874396:(0,30),401874430:(24,35),401874431:(28,31)}
assert set(scores)<=set(games.loc[games.state.eq("PENDING"),"espn_id"])
n=f[f.espn_id.isin(scores)].copy(); assert len(n)==24 and n.espn_id.nunique()==4
assert (pd.Timestamp(l["sealed"])<pd.to_datetime(n.start_utc,utc=True)).all()
def outcome(row):
    a,h=scores[row.espn_id]
    if row.market=="Total": m=(a+h-row.line)*(1 if row.side=="Over" else -1)
    else:
        m=(h-a)*(1 if row.side=="Home" else -1)
        if row.market=="Spread":m+=row.line
    return "WIN" if m>0 else "LOSS" if m<0 else "PUSH"
n["result"]=n.apply(outcome,axis=1)
assert all(len(x)==2 and (set(x.result)=={"WIN","LOSS"} or set(x.result)=={"PUSH"}) for _,x in n.groupby(["espn_id","market"]))
for label,d in [("strict",old),("new provisional",n),("combined diagnostic",pd.concat([old,n]))]:
    d=d.copy(); y=np.eye(3)[d.result.map({"WIN":0,"PUSH":1,"LOSS":2}).to_numpy()]
    for prefix in ["raw","cal"]:
        v=d[[prefix+"_p_"+z for z in ["win","push","loss"]]].to_numpy()
        assert np.allclose(v.sum(axis=1),1,atol=1e-9)
        d[prefix+"_bs"]=.5*((v-y)**2).sum(axis=1)
        d[prefix+"_ll"]=-np.log(np.clip((v*y).sum(axis=1),1e-15,1))
    d["delta"]=d.cal_bs-d.raw_bs
    print(label,d.groupby("market")[["raw_bs","cal_bs","raw_ll","cal_ll","delta"]].mean())
    if label!="strict":
        for market,g in d.groupby("market"):
            v=g.groupby("espn_id").delta.mean().to_numpy()
            rng=np.random.default_rng(20261231)
            sims=v[rng.integers(0,len(v),size=(20000,len(v)))].mean(1)
            print(market,np.quantile(sims,[.025,.975]))
```

## E2 offer refresh
Primary and static Bovada booster and static specials overview checked on Dec31. Six visible NFL identities and prices agree across listings; CFB visibility differs, including five overlapping primary/overview combinations; NBA visible membership also differs. Displayed timestamp Jan1 04:05, and advertised original reference times earlier; promotional snapshots only, no authenticated standard combined-offer transport/settlement. Zero qualifying offers. Sources https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials .

## Checkpoint
E2 advanced four provisional outcomes, strict unchanged. E5.1 blocked, E5.3 outstanding; last consolidated 41/260 core, prior 30 fingerprints, 287 permanent inventory unchanged. E1 numerical reproduction complete, historical availability unresolved; 157 upstream pairs remain. E3 pending qualifying joint observations; E4 blocked. Formal 7/16 complete unchanged (V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10). Next: seek sealed Dec31 provider receipts for four provisional outcomes; before next scheduled games settle, prioritize disjoint independently frozen inputs or historical integrity audit. No production, roles, scoring, sizing, workflow, wagers or promotion changes, no personal account data or private source locators published.
