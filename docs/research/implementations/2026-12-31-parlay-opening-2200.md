# Dec 31 opening checkpoint — research night 2026-12-31 CT
Entry ca8d4ba77fbb5e79585c0e63463eddeea0c517b0, PR95 open draft 126 commits/128 files, PR31 closed. Entry CI both successful. Plan recorded first in 36078e4f667c9afb0ee641be6b1ee0b4646fbd4e. E2 highest priority.
Targeted Drive search modified after Dec31 12Z: two unrelated health.md results for NCAAFB, zero parlay results; direct traversal of known NCAAFB archive found Dec30 dated folder with two sealed runs, including latest 20261231T051418Z_693bd369. Previously missing latest archive recovered. 40 direct children (including two subfolders; count not asserted); seal enumerates 63 files. Downloaded nine relevant originals only; no account file retrieved or published. Seven archive file size and SHA256 checks passed; daily CSV matches daily receipt, parent receipt matches daily and primary, daily receipt matches primary, normalized board and source manifest match parent, bowls provider payload matches both source manifest and parent, frozen lock matches original pinned SHA256 and forward CSV matches lock. These are selected integrity checks, not entire archive verification.
E2: full scoring export 264 rows, retain 132 P6/P7 rows (66 each), 11 physical games, all overlap original 34. Unique quote-model identities, all research-only, normalized probabilities and chronology passed 132/132. Quote Dec30 23:06:51 CT, score 23:14:39, archive seal 23:14:42, minimum scheduled lead 11.7549h. Source bowls observed 23:14:24 Dec30 CT, 366.933h after declared Dec15 16:18:26 cutoff. No independent new cohort; raw bookmaker transport response not verified. Do not count these as additional forecast observations beyond previous 04:00 convenience audit.
New outcome audit: latest hash-verified ESPN bowls payload has 47 events, 23 final overlaps with frozen 34. All final home/away team IDs exact, all final observations after scheduled event start and original commitment. 22 exact start matches, one 10-minute start change (excluded, existing supplemental exception), 11 nonfinal/not admitted. The 22 exact matches include 10 previously strict and 12 previously provisional by carried population counts. New archive-backed evidence covers both Dec30 provisional games. Do not formally relabel prior classifications without checking full strict settlement contract and individual prior membership; 22 are source-backed candidates, not new independent games. Recomputed half categorical Brier and clipped log loss directly using frozen original 132 sides, no updated forecasts used. Moneyline P6 .218333 P7 .217400 delta -.0009323460230411964, log loss .624460/.622199. Spread .300733/.303158 delta +.0024257186402952737, LL .830490/.837838. Total .234265/.237296 delta +.003031191210792152, LL .672558/.678606. 66 wins, 66 losses, no pushes. Two Dec30 game means match opening published values to six decimals. This is retrospective outcome diagnostic, not strict independent prospective validation, not joint calibration or economic P&L.
Reproduce core diagnostic from authorized local originals; no private rows printed:
```python
import pandas as pd, json, pathlib, hashlib, numpy as np
p=pathlib.Path("PRIVATE_INPUTS")
read=lambda n:json.loads((p/n).read_bytes())
h=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest()
l,r,parent,src,z,primary=map(read,["lock.json","receipt.json","run_receipt.json","sources.json","run_archive.json","primary_receipt.json"])
assert h("lock.json")=="c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b"
assert h("forward.csv")==l["hashes"]["forward.csv"]
assert h("all.csv")==r["files"]["all.csv"]
assert h("run_receipt.json")==r["parent_sha256"]==primary["parent_sha256"]
assert h("receipt.json")==primary["daily_sha256"]
assert h("board_input.json")==parent["files"]["board_input.json"]
assert h("sources.json")==parent["files"]["sources.json"]
assert h("espn_bowls.json")==src["espn_bowls.json"]["sha256"]==parent["files"]["espn_bowls.json"]
for n,k in [("all.csv","daily_betsheet/all.csv"),("receipt.json","daily_betsheet/receipt.json"),("run_receipt.json","run_receipt.json"),("primary_receipt.json","primary_receipt.json"),("board_input.json","board_input.json"),("sources.json","sources.json"),("espn_bowls.json","espn_bowls.json")]:
    x=next(x for x in z["files"] if x["path"]==k)
    assert h(n)==x["sha256"] and (p/n).stat().st_size==x["bytes"]
f=pd.read_csv(p/"forward.csv")
a=pd.read_csv(p/"all.csv")
a=a[a.model_version.isin(["NCAAFB_JOINT_ANALOG_P6_20261219_V1","NCAAFB_P7_JOINT_TILT_20261219_V1"])].copy()
assert len(a)==132 and not a[["quote_id","model_version"]].duplicated().any() and a.production.eq("NO").all()
for col in ["quote_as_of_utc","received_utc","score_utc","start_utc"]:
    a[col]=pd.to_datetime(a[col],utc=True,format="mixed")
sealed=pd.Timestamp(z["sealed_utc"])
assert (a.quote_as_of_utc<=a.received_utc).all() and (a.received_utc<=a.score_utc).all() and (a.score_utc<=sealed).all() and (sealed<a.start_utc).all()
assert np.allclose(a[["p_win","p_push","p_loss"]].sum(axis=1),1,atol=1e-12)
assert set(a.espn_id)<=set(f.espn_id)
events=read("espn_bowls.json")["events"]
assert len({e["id"] for e in events})==len(events)
byid={int(e["id"]):e for e in events}
out=[]; exceptions=[]
for gid,g in f.groupby("espn_id"):
    e=byid.get(gid)
    if not e or not e["status"]["type"]["completed"]: continue
    team={x["homeAway"]:x for x in e["competitions"][0]["competitors"]}
    assert int(team["home"]["team"]["id"])==g.home_id.iloc[0] and int(team["away"]["team"]["id"])==g.away_id.iloc[0]
    start=pd.Timestamp(g.start_utc.iloc[0]); actual=pd.Timestamp(e["date"])
    assert pd.Timestamp(l["sealed"])<actual<pd.Timestamp(src["espn_bowls.json"]["observed"])
    assert len(g)==6
    if start!=actual: exceptions.append((gid,(actual-start).total_seconds()/60)); continue
    home=int(team["home"]["score"]); away=int(team["away"]["score"])
    for x in g.itertuples():
        if x.market=="Total": m=(home+away-x.line)*(1 if x.side=="Over" else -1)
        else: m=(home-away)*(1 if x.side=="Home" else -1)+(x.line if x.market=="Spread" else 0)
        k=0 if m>0 else 1 if m==0 else 2
        y=np.eye(3)[k]; row={"game":gid,"market":x.market,"settlement":k}
        for model,prefix in [("p6","raw"),("p7","cal")]:
            prob=np.array([getattr(x,prefix+"_p_"+s) for s in ["win","push","loss"]])
            assert np.isclose(prob.sum(),1) and (prob>=0).all()
            row[model]=.5*((prob-y)**2).sum()
            row[model+"ll"]=-np.log(max(prob[k],1e-15))
        out.append(row)
d=pd.DataFrame(out)
print(d.game.nunique(),len(d),len(exceptions),d.groupby("market")[["p6","p7","p6ll","p7ll"]].mean())
print(d.assign(delta=d.p7-d.p6).groupby("market").delta.mean())
```
Local audit executed exit 0; equivalent report wrapper not separately run. E5 git ls-remote failed DNS again, no complete workspace receipt, last 41/260 unchanged, no permanent tests added. Public Dec31 primary and static booster now both display matching header timestamp and 12 football promotional identities/prices, but cross-sport and NHL each show at least one advertised price discrepancy, and reference times differ; primary and static differ in visible categories. Sources https://www.bovada.lv/sports/specials/parlay-booster and https://static.bovada.lv/sports/specials/parlay-booster . No authenticated standard combined offers, no empirical joint observations. E1 availability unresolved, E2 advanced source custody, E3 pending, E4 blocked, E5.1/E5.3 blocked. Formal 7/16 unchanged (complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10). Original 34: strict 10, supplemental 1, provisional 12, pending 11 until classification reconciled. One separate sealed diagnostic unchanged. Next: reconcile exact prior settlement membership and strict source gate, then seek later independent provider receipts for remaining 11 and disjoint cohorts; if blocked, verify remaining upstream pairs. No production/scoring/sizing/wager/promotion changes or private data publication.
