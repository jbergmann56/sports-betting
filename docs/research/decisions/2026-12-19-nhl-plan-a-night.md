# NHL Plan A | December 19, 2026 night CT

## 22:00 opening plan through December 20 at 06:00

Resume [active plan](2026-11-29-nhl-plan-a.md) at 082e504f3d4a48732b8983cbb73f2327add77ef6, continuing #30 with draft #99. Last verified Plan A checkpoint is [05:00](2026-12-19-nhl-plan-a-revision.md) of the previous night. No 06:00 Plan A result verified. Keep IDs across midnight.

1. A3 test pooled forecast revision sensitivity. Hypothesis is that each market's challenger vs Day-0 keeps its direction on both three-state Brier and log loss when early probabilities replace only identical Dec 12 contracts. Keep 21 games on Dec 11–13 fixed. Reconcile all late overlap means against the scored observations, replace contributions from the pinned revision means and independently check by pooled subtraction. Report marginal probabilities and observed frequencies. Require both metrics lower under both versions for directional support only. Secondary diagnostic added at opening checks the same sensitivity without the single Dec 13 totals push. No tuning or price inference.
2. A3 continue chronological calibration and current vs prior strength and recency work with new verified dates. Require matched pregame forecasts and official outcomes for external comparisons. No validation from three dates.
3. A1/A2 keep manual chronology and robustness complete. Advance GS dependence only with matched constituent forecasts, verified chronology and outcomes. Separate proxy history and direct contracts.
4. A4 recover the approved joint posterior Kelly solver, exact source, approval and non-null reference portfolio. Require dependence and out-of-sample growth/drawdown validation before certification.
5. A5 require unchanged v0.1 registry replay and eligible historical prices before segment discovery, tier or return analysis. Protect holdout and apply clustered uncertainty and multiplicity controls.
6. Publish script, hashes, numerical checkpoint and decision in research paths only. Keep all releases, authorizations, operations and roadmap unchanged. Apply the detailed reporting standard every run.

## December 19, 22:00 CST checkpoint | A3, A1/A2, A4, A5

**A3 completed diagnostic.** [Script](../../../scripts/research/nhl_plan_a_pooled_vintage.py) and [scores](../results/2026-12-19-nhl-plan-a-pooled-vintage.json). Run `python3 scripts/research/nhl_plan_a_pooled_vintage.py` from checkout. Two runs matched exactly. Input SHA-256 and release labels are in the scores. [Calibration](../results/2026-12-19-nhl-plan-a-market-calibration.json) and [revision](../results/2026-12-19-nhl-plan-a-revision.json) pin archive members and NHL game summaries. Recomputed 147 latest three-state scores and reconciled seven late group means, 71 paired rows and both pooling methods within 1e-12. Early contributions use previously verified aggregates. No new private early replay.

```
bab977c421a7f84d2413b3441eeb78c270010047ee514e613c9a5e5aae987ce2  scripts/research/nhl_plan_a_pooled_vintage.py
5ec160de8bfabb95d40c6f9726b4f782d2535d003e0f9add605aafe3be3e8bdb  docs/research/results/2026-12-19-nhl-plan-a-pooled-vintage.json
```

Dec 11–13, 2026 (4/13/4 games). Away ML and PL, Over totals, push retained. Feature cutoffs exclude game day. Dec 12 runs began Dec 11 19:30:57 and Dec 12 17:42:23 UTC. History through Dec 10 and 11. Replace 11 ML, 11 PL, nine OU unchanged contracts only. Retain later FLA @ DET, VAN @ LAK and changed totals EDM @ OTT and PIT @ TBL. Saved Bovada inputs have unverified observation times. Differences below are challenger minus Day-0, Brier / log loss.

| Market | Latest | Earlier mix |
|---|---|---|
| Week 8 ML | −.009621 / −.010258 | −.004903 / −.005149 |
| Week 8 PL | +.000927 / +.001832 | +.002654 / +.003574 |
| Week 8 OU | +.011808 / −.044779 | +.012003 / −.044742 |
| V15 OU | −.026381 / −.085239 | −.026780 / −.085774 |
| Week 8 OU excluding ANA @ TOR push, n=20 | +.032174 / +.056289 | +.032378 / +.056328 |
| V15 OU excluding same push | −.012587 / +.006490 | −.013006 / +.005928 |

V15 log advantage depends on the push across both versions. Three dates, one revised, no independent validation or multiplicity claim. Only Week 8 ML and V15 totals pass the full-sample directional screen. No promotion, price, sizing or cash inference.

**A1/A2 and A3 new coverage.** NHL_Run_Evidence_2026-12-19.zip SHA-256 c7f09b1c7a3645f9574e08ce1266ae2371556c23813838d3c2a9c56fe13d4c98. Nine distinct events across pregame, V15 and GS sets. Run began 15:47:44 UTC with Dec 19 exclusive cutoff. 126 numeric individual sides, 36 blank V15 ML/PL sides excluded. PuckCast 18 ML rows labeled 07:17 UTC, no external comparison. No certified schedule, observed quote time, verified freeze or matched official finals here. Zero prospective admissions. V15-INDEPENDENT-POISSON versus sum at 53.5, no push. Reproduce from private archive directory with Python using the following read-only calculation. No dependence inference.

```python
import zipfile,hashlib,json,csv,io,collections
from pathlib import Path
p=Path("NHL_Run_Evidence_2026-12-19.zip")
z=zipfile.ZipFile(p)
assert hashlib.sha256(p.read_bytes()).hexdigest()=="c7f09b1c7a3645f9574e08ce1266ae2371556c23813838d3c2a9c56fe13d4c98"
def read(f):return z.read("2026-12-19/daily/"+f)
def j(f):return json.loads(read(f))
def rows(f):return list(csv.DictReader(io.StringIO(read("run/scored/"+f+".csv").decode("utf-8-sig"))))
import math
from datetime import datetime
assert __debug__
files=['daily_receipt.json','intake/receipt.json','run/asof/state_receipt.json']+['run/scored/'+x for x in ['all_scored.csv','pregame_features.csv','external_benchmarks.csv','gs_spec.json','gs_audit.json','v15_all.csv','audit.json']]
pins={f:hashlib.sha256(read(f)).hexdigest() for f in files}
r=rows('all_scored')
pre=rows('pregame_features')
v=[o for o in rows('v15_all') if o['selection']=='Over']
gs=j('run/scored/gs_audit.json')
assert gs['spec_sha256']==pins['run/scored/gs_spec.json']
assert len(v)==len(pre)==9
assert {o['game_id'] for o in v}=={o['event_id'] for o in pre}==set(gs['game_ids'])==set(j('run/scored/gs_spec.json')['game_ids'])
hist=max(o[t+'_history_through'] for o in pre for t in ('away','home'))
assert hist<'2026-12-19' and all(o['feature_cutoff_exclusive']=='2026-12-19' for o in pre)
mu=sum(float(o['expected_goals']) for o in v)
assert abs(mu-gs['expected_goals'])<1e-12
control=sum(float(o['line']) for o in v)
def over(m):
    return 1-math.fsum(math.exp(-m)*m**k/math.factorial(k) for k in range(54))
g,=[o for o in r if o['market']=='GS Total' and o['selection']=='Over']
assert float(g['line'])==53.5 and abs(over(mu)-float(g['p_win']))<1e-12
start=min(o['start_utc'] for o in r if o['market'] in ('ML','PL','OU'))
print(json.dumps(dict(pins=pins,history=hist,start=start,mu=mu,control=control,over=over(mu),baseline=over(control)),indent=2))
```

```json
{
  "pins": {
    "daily_receipt.json": "16acb51c36648971571f8482bb622b5659a384aada5cefdcfe5cc54519f77732",
    "intake/receipt.json": "5c3e23ed719aa0890e0422cbb4a7a326b3f1e2591810611cfea1f8821488505b",
    "run/asof/state_receipt.json": "9f7bfce461db0a4e9be570294c8003011d76983679972f8ace57a8a5dd853b9b",
    "run/scored/all_scored.csv": "7352d04b5c78f46068518bad8ce183929e4de13cd4b98690bd3be9faaa1dcec7",
    "run/scored/pregame_features.csv": "05dd2a55e7a4b5d64aadd1b75c7b69ff8680c5b3589b7f5586b0350b6e9ca152",
    "run/scored/external_benchmarks.csv": "981ab2f8be47b3eed361a46af7312671323f8c20484205c20215b2fa2e54432c",
    "run/scored/gs_spec.json": "1de7d224c69962dfb2e9cd6fa5aba4246a66f3bd25289d948e81807e906cd456",
    "run/scored/gs_audit.json": "40d9ed836d40b2ece08a639ccef0e181812b5ab54e0f711c62f5e7613cbff576",
    "run/scored/v15_all.csv": "444d3dceefac08ba931b679c7fa8752559fab83b9c9550da7e22bca0a2d585e8",
    "run/scored/audit.json": "6be8efbe7cd8051d007035f162a9d00fceb9502bcdd70d18ccaf386597afd3dd"
  },
  "history": "2026-12-18",
  "start": "2026-12-19T17:08:00Z",
  "mu": 56.152407105488834,
  "control": 55.5,
  "over": 0.6309363492318212,
  "baseline": 0.5977553044094014
}
```

**Remaining.** A3 next verify Dec 19 official game IDs and final status, archived forecast identity and external issuance before scoring. A1/A2 prior chronology and robustness complete, dependence pending. A4/A5 saved title checks for portfolio_kelly.py, NHL_KELLY and NHL_V0.1 yielded no matches. Embedded files remain possible. Original solver, approval, reference solution, registry and eligible prices remain open. Plan active. No operational changes.
