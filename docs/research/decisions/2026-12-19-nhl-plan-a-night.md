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

## December 20, 01:00 CST | December 19 night | A3 and A1/A2

Continue the 22:00 plan unchanged. The [eight-final expansion](2026-12-19-nhl-plan-a-expansion.md) and [prior Week 8 decision](2026-12-19-nhl-week8-champion.md) are verified at [db1e120](https://github.com/jbergmann56/sports-betting/commit/db1e120b04586bd340448b2277dde3134de32a07). Separate 23:00 and 00:00 Plan A run labels were not verified. The 79-game addendum already includes the first 29. Count one newly finalized game, seven model scores and no new date.

**Question.** Do the Week 8 improvements over the historical Day-0 baseline persist after resolving the outstanding game, including on conditional totals direction? Compare each market independently. V15 applies only to totals. Keep the prospective Week 8+ selection separate from retrospective labels. No new promotion or production change.

**Evidence.** [Official NHL Gamecenter](https://www.nhl.com/gamecenter/sjs-vs-van/2026/12/19/2026020575) showed SJS 2, VAN 1 FINAL. The [result and pins](../results/2026-12-20-nhl-plan-a-80.json) hash the transcribed outcome, not the NHL page. The nine-game December 19 run began at 15:47:44 UTC, before 17:00 UTC first scheduled start. History stops December 18. Quote observation time is missing. The seven previously ungraded probability triples match the pinned archive (away ML win, away −1.5 loss, Over 6.5 loss). Both sides are represented by one probability vector per model and market.

Use the prior 79-game primary aggregate and leave-date-out statistics, without re-estimating prior forecasts. Each original reference and release digest is in the pinned addendum results and the prior decision. Use December 2–8, 11–13 and 19 in CT with counts 3, 12, 4, 12, 6, 3, 10, 4, 13, 4, 9. Retain December 4 morning, December 6 original, December 7 updated and December 12 updated. Exclude contaminated same-day or incomplete histories, duplicate versions, partial or untimed exports, live results and the broader 121-game sensitivity. Preserve BUF 3 SEA 5 for evaluation only. Prior blocks inherit their existing receipt checks. This checkpoint verifies the archive and aggregate hashes and reads December 19 forecasts directly.

Day-0 uses NHL-{ML,PL,OU}-DAY0-V1-2026-10-25. Structural uses the Legacy SegmentChampion (research) track of NHL_V11_BETSHEET_AUTHORITY_20261128. V15 uses NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. Mean summed three-state Brier and natural log loss are weighted equally by game. Lower is better.

| Model | Brier | Log loss | Δ Brier [95%] | Δ log loss [95%] |
|---|---:|---:|---|---|
| ML Day-0 Champion | 0.423962 | 0.614027 | baseline | baseline |
| ML Week 8 Structural | 0.415617 | 0.604739 | -0.008345 [-0.018204, 0.004073] | -0.009288 [-0.020097, 0.004299] |
| OU Day-0 Champion | 0.558334 | 0.869081 | baseline | baseline |
| OU V15 Conditional Count | 0.558469 | 0.848865 | 0.000136 [-0.016804, 0.017516] | -0.020216 [-0.083742, 0.014329] |
| OU Week 8 Structural | 0.555394 | 0.846096 | -0.002939 [-0.021100, 0.015124] | -0.022985 [-0.088380, 0.020702] |
| PL Day-0 Champion | 0.483333 | 0.676167 | baseline | baseline |
| PL Week 8 Structural | 0.476511 | 0.669400 | -0.006822 [-0.014101, 0.001557] | -0.006766 [-0.014619, 0.002293] |

Date sums equal 79 times the prior delta minus the omitted-date mean times the remaining count. Check reaggregation, then add the new difference only to December 19. All eight deltas reconcile to prior endpoint scenarios within 1e-11. Resample 11 paired dates with replacement 10,000 times, seed 20261219, weighting by sampled game counts. Nominal percentile ranges all span zero. No multiplicity-adjusted selection, independent holdout or season persistence claim. Leaving any one date out preserves Week 8 ML and PL directions. Omitting December 8 reverses Week 8 OU Brier to +.003188. Omitting December 13 reverses V15 OU log difference to +.002303.

**Totals attribution.** Combined log loss equals push-status loss plus 74/80 times conditional side loss. The new half-line has zero push mass. Week 8 conditional loss moved from .686919 to .690136 while Day-0 moved from .687361 to .688936. The Week 8 advantage is concentrated in push prediction. Removing both 7.0 contracts is an exploratory sensitivity, without changing the full sample.

| Model | Push status, 80 | Side, 74 | Brier without 7, 78 | Log loss without 7, 78 |
|---|---:|---:|---:|---:|
| OU Day-0 Champion | 0.231815 | 0.688936 | 0.548556 | 0.833467 |
| OU V15 Conditional Count | 0.208240 | 0.692567 | 0.554276 | 0.838202 |
| OU Week 8 Structural | 0.207720 | 0.690136 | 0.548897 | 0.833005 |

Push counts at 5.5, 6, 6.5 and 7 are 0/7, 5/36, 0/35 and 1/2. Full reliability curves and slope require original row-level predictions. No new external comparison without a separate matched issuance check.

**A1/A2.** The nine December 19 finals sum to 57. On the archived GS 53.5 line, V15-INDEPENDENT-POISSON vs summed lines has means 56.1524 vs 55.5, P(Over) .630936 vs .597755 and Brier/log .272416/.460550 vs .323602/.514574. One retrospective date, already in the separate GS record. Same-book times and complete pre-outcome certification remain absent. No pricing or dependence claim.

**A4/A5 and decision.** Keep open. Require original approved joint posterior solver, approval and non-null portfolio plus dependence and growth/drawdown validation. Require frozen v0.1 and eligible historical prices before replay and tier discovery. No calibrated EV, ROI, cash P&L, Kelly, tier or authorization inference. Next A3 recover the full frozen row-level panel to compare push reliability at 6 and 7 and conditional direction across dates. Preserve future independent slates, pregame cutoffs and the protected holdout.

**Reproduction.** Place the two input ZIPs named in the result in a private directory. With PRIVATE pointing there, from repository root use Python 3.12.16.

```sh
PYTHONPATH=scripts/research python -c 'from nhl_plan_a_80_20261220 import analyze,json; import os; print(json.dumps(analyze(os.environ["PRIVATE"],"docs/research/results"),indent=2,sort_keys=True,allow_nan=False))'
PYTHONPATH=scripts/research python -m unittest test_nhl_plan_a_80_20261220 -v
```

Five synthetic tests passed. Two outputs matched byte for byte on staged identical JSON inputs. SHA-256 pins follow.

- [Analysis](../../../scripts/research/nhl_plan_a_80_20261220.py) e52900fbd068a3531174560405ff4689a165e96bd72fa2c179be06f1a378a494
- [Tests](../../../scripts/research/test_nhl_plan_a_80_20261220.py) 26d4f9cf0402f8ea9da32996f3edd21a67898722d0421e9f03e11bc83dac928b
- [Output](../results/2026-12-20-nhl-plan-a-80.json) ae2fc84ea2a33f1994ca043c80b8702de2b970e4bf92c92f5bbceaf728db4c8c
