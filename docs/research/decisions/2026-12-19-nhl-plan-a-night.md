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

## December 20, 02:00 CST | December 19 night | A3 push calibration

**Decision.** Keep Plan A active. No change to the opening priorities or existing Week 8 selection. Two 7.0 contracts account for 98.65% of Week 8 and 94.70% of V15 push-status log-loss improvements over Day-0. Neither supports changing probabilities, tiers or sizing. This is a retrospective reliability diagnostic with no additional games.

**Hypothesis.** If the apparent totals gains generalize across integer lines, scores for predicting a push should also improve at 6.0, where 36 of 38 integer totals occur. Assess direction separately among decisions. Use the historical Day-0 baseline, the Week 8 Structural track and V15 for totals only. Retain the [existing authority decision and release hashes](2026-12-19-nhl-week8-champion.md).

**Panel recovered and verified.** Rebuilt 560 paired canonical probability vectors from 1,120 side rows for the [01:00 sample](../results/2026-12-20-nhl-plan-a-80.json) without using account fields, stores or external forecasts. Every pair has a consistent line, opposite side, common push mass and unit total probability within 1e-10. Seven market-model means for each of Brier and log loss agree within 3.34e-16. Paired identity is date, ordered teams and market contract. The SHA-256 of sorted normalized keys, lines, probability triples and outcomes is e286e801199c2029ac9dc101a3405eea091581bd3823721194224d9c6ed43758. The [output](../results/2026-12-20-nhl-plan-a-reliability.json) provides exact archive, outcome, member and release pins and per-date chronology. Only aggregate scores and fingerprints are published.

December 2–8, 11–13 and 19, 2026 CT have 3, 12, 4, 12, 6, 3, 10, 4, 13, 4 and 9 matched regular-season games respectively. All archived starts precede first recorded game. December 2–5 retain the locked addendum's native receipt checks. December 6–8 retain its missing-history and same-day tests. December 11–13 and 19 recheck game-day-exclusive features. Original bookmaker timestamps and independent issuance remain unverified. No price claims.

Sources are the four pinned JSON exports for Dec 2–5, the Dec 6–10 recovery archive, four later run archives, the pinned 79-game package with season.json and results.json, the market-calibration and expansion-input outcomes and the final in the 01:00 record. Use Dec 4 morning, Dec 5 updated, Dec 6 original, Dec 7 updated, Dec 8 with GS and Dec 12 updated. Initial population check stopped on 81 schedule outcomes. Reinstating the locked exclusion for Dec 7 COL at NYI (five missing prior results) leaves 80. Preserve BUF 3 SEA 5 on Dec 6 for evaluation only. Exclude prior duplicates, incomplete histories, unverified exports, unsupported V15 sides and the broader sensitivity population.

**Method.** One event per matched game and market. For integer totals, score push status on all such contracts. For decisions, score away ML, away PL or Over conditional on no push using p(win)/(1−p(push)). Expected counts sum probabilities. Binary Brier uses one squared event error, unlike the earlier summed three-state score. Log loss uses natural logarithms. Lower scores are better. Directional means are descriptive and do not establish calibration slopes.

| Event | Model | Events / n | Dates | Expected | Mean probability | Binary Brier | Log loss |
|---|---|---:|---:|---:|---:|---:|---:|
| push_integer | Day-0 Champion | 6/38 | 11 | 3.968196 | 0.104426 | 0.139382 | 0.488031 |
| push_integer | Week 8 Structural | 6/38 | 11 | 6.422647 | 0.169017 | 0.133281 | 0.437304 |
| push_integer | V15 Conditional Count | 6/38 | 11 | 6.046118 | 0.159108 | 0.133536 | 0.438401 |
| push_6.0 | Day-0 Champion | 5/36 | 11 | 3.926267 | 0.109063 | 0.120488 | 0.407197 |
| push_6.0 | Week 8 Structural | 5/36 | 11 | 6.087640 | 0.169101 | 0.120543 | 0.406473 |
| push_6.0 | V15 Conditional Count | 5/36 | 11 | 5.759559 | 0.159988 | 0.119979 | 0.404420 |
| push_7.0 | Day-0 Champion | 1/2 | 2 | 0.041929 | 0.020964 | 0.479475 | 1.943059 |
| push_7.0 | Week 8 Structural | 1/2 | 2 | 0.335008 | 0.167504 | 0.362561 | 0.992260 |
| push_7.0 | V15 Conditional Count | 1/2 | 2 | 0.286559 | 0.143280 | 0.377558 | 1.050060 |
| ML_direction | Day-0 Champion | 39/80 | 11 | 37.264050 | 0.465801 | 0.211981 | 0.614027 |
| ML_direction | Week 8 Structural | 39/80 | 11 | 37.916989 | 0.473962 | 0.207808 | 0.604739 |
| PL_direction | Day-0 Champion | 46/80 | 11 | 41.737954 | 0.521724 | 0.241666 | 0.676167 |
| PL_direction | Week 8 Structural | 46/80 | 11 | 41.663768 | 0.520797 | 0.238255 | 0.669400 |
| OU_direction | Day-0 Champion | 40/74 | 11 | 38.170005 | 0.515811 | 0.247892 | 0.688936 |
| OU_direction | Week 8 Structural | 40/74 | 11 | 40.809639 | 0.551482 | 0.248465 | 0.690136 |
| OU_direction | V15 Conditional Count | 40/74 | 11 | 35.722666 | 0.482739 | 0.249748 | 0.692567 |
| direction_6.0 | Day-0 Champion | 19/31 | 11 | 16.524036 | 0.533033 | 0.245307 | 0.683762 |
| direction_6.0 | Week 8 Structural | 19/31 | 11 | 17.143373 | 0.553012 | 0.242501 | 0.678134 |
| direction_6.0 | V15 Conditional Count | 19/31 | 11 | 15.815150 | 0.510166 | 0.246246 | 0.685637 |
| direction_6.5 | Day-0 Champion | 18/35 | 11 | 17.441961 | 0.498342 | 0.250412 | 0.693980 |
| direction_6.5 | Week 8 Structural | 18/35 | 11 | 19.228030 | 0.549372 | 0.251389 | 0.696046 |
| direction_6.5 | V15 Conditional Count | 18/35 | 11 | 15.510183 | 0.443148 | 0.254340 | 0.701867 |

For Week 8 the mean push gain per game is .024095 and the directional contribution is −.001110, giving .022985 combined. V15 has .023574 and −.003359, giving .020216 before rounding. Divide the summed 7.0 push log-loss gain by the total integer-line gain to measure concentration. At 7.0 ANA at BUF finished Under while ANA at TOR pushed. With only two dates the result is unstable. At 6.0 Week 8 minus Day-0 Brier is +.000055 and log loss is −.000723. Lower log loss here survives only six of eleven date omissions.

Resample entire paired dates with replacement 10,000 times, seed 20261219, weighting games equally within the pooled draw. For groups with over two dates use ranks 250 and 9750. Week 8 minus Day-0 6.0 push log-loss nominal 95% range is [−.029243, +.037060]. Conditional OU direction log loss is +.001200 [−.015396, +.015694]. No independent holdout, season persistence, multiplicity-adjusted selection, price, return or cash inference. A1/A2 stay separate. A4 lacks the verified approved solver and reference portfolio. A5 lacks v0.1 and eligible prices.

**Verification.** [Analysis](../../../scripts/research/nhl_plan_a_reliability_20261220.py) SHA-256 4e626ea08c6f771d28b3a085336ef2fae477d173147d2b6bb5bf854143f2bcc5. [Tests](../../../scripts/research/test_nhl_plan_a_reliability_20261220.py) d6da2da4fd6480495de4f97875891ecc6649cb5fe415314549748fe0fa784e31. Output daaa517903f0a58a63d753f7df7d45810d4b21998349779a0376516e9c71fa50. Two runs matched byte for byte. Six synthetic reliability tests and five prior tests passed. Use Python 3.12 with PRIVATE pointing to the ten pinned private sources in a single directory and repository root as working directory.

```sh
PYTHONPATH=scripts/research python -c 'from nhl_plan_a_reliability_20261220 import analyze,json; import os; print(json.dumps(analyze(os.environ["PRIVATE"],"docs/research/results"),sort_keys=True,indent=2,allow_nan=False))'
PYTHONPATH=scripts/research python -m unittest -v test_nhl_plan_a_reliability_20261220 test_nhl_plan_a_80_20261220
```

**Next A3.** Keep the 80-game panel locked. Check for independent pregame Week 8+ slates and verified finals. If none, quantify how within-game forecast differences affect conditional side loss at 6.0 and 6.5 using date-blocked paired contrasts, including a predeclared separation of mean bias from discrimination. No tuning, betting-tier selection or recalibration.

## December 20, 04:00 CST | December 19 night | A3 conditional totals

Continue the 22:00 plan from 22720951e181dbfd6953a57abe45a1223ba2af3f. No separate 03:00 Plan A checkpoint verified. No independent additional pregame slate paired with verified finals identified in the saved evidence. Keep the 80 games fixed. Test whether Week 8 or V15 improves conditional Over predictions against historical Day-0 through a better mean or better game separation. Additional diagnostic after observing matching moments checks changes of order including ties. No refit.

[Results and all input hashes](../results/2026-12-20-nhl-plan-a-direction.json) reproduce panel e286e801199c2029ac9dc101a3405eea091581bd3823721194224d9c6ed43758. Dec 2–8, 11–13 and 19, 2026. Prior exclusions including COL at NYI Dec 7 stand. Exclude six pushes and eight other decided lines. Retain matched Over and Under from the locked pregame runs. Original quote times unavailable. Dec 2–5 rely on recovered receipts, Dec 6–8 on prior history checks, Dec 11–13 and 19 on explicit slate-exclusive history. Preserve historical NHL-OU-DAY0-V1-2026-10-25, Legacy SegmentChampion (research), NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22.

Binary Over probability conditional on no push equals Over probability divided by one minus push probability. Decompose challenger minus Day-0 Brier as change in squared mean error plus change in forecast variance minus twice the change in forecast/outcome covariance. Outcome variance cancels. Use population moments, equal games and paired whole-date draws (10,000, seed 20261219, ranks 250 and 9750). Treat differences below 1e-12 in magnitude as numerical ties.

| Line and model | Overs / games | Delta squared bias | Delta variance | Delta −2 covariance | Delta Brier [nominal 95%] | Delta log | Changed order or tie |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 Week 8 | 19/31 | −.002792 | +.000002 | −.000016 | −.002807 [−.008650,+.002690] | −.005628 | 11/465 |
| 6 V15 | 19/31 | +.004176 | −.000108 | −.003130 | +.000939 [−.007361,+.010792] | +.001875 | 194/465 |
| 6.5 Week 8 | 18/35 | +.000977 | 0 | 0 | +.000977 [−.010678,+.014187] | +.002066 | 0/595 |
| 6.5 V15 | 18/35 | +.004806 | −.000212 | −.000666 | +.003928 [−.012607,+.017291] | +.007887 | 186/595 |

Week 8 raises every 6.5 probability by 5.10305 percentage points. The entire Brier difference there comes from mean bias. At 6.0 the squared bias reduction accounts for 99.49% of its gain and both losses improve under all 11 date omissions. V15's centered advantage at 6.0 survives 11 omissions but its mean error more than offsets it. All total loss intervals include zero. Pair counts are dependent. Retrospective only, no independent validation, multiplicity adjustment, pricing, sizing, cash or promotion inference.

Five synthetic tests passed, 12 prior scores reconciled, four Brier and bias contrasts independently checked by difference of squares, two JSON runs identical. Reproduce with the 02:00 input layout and PYTHONPATH=scripts/research, calling nhl_plan_a_direction_20261220.analyze(private, results). SHA-256 below.

```
493ff0edd429ddb3b314c8c4a86febc84b60369cfe4ecc3a205bad91accb0f64  scripts/research/nhl_plan_a_direction_20261220.py
2875403b748ce5795c9a96af3f4a0750ecdc59fe028bcf8538a4f3bcce67d698  scripts/research/test_nhl_plan_a_direction_20261220.py
71351a48280ad3ec322b6a37188e2a869fb152918fb21a958637c208e70290c0  docs/research/results/2026-12-20-nhl-plan-a-direction.json
```

A1/A2 still require verified new matched GS chronology. A4 needs approved solver and non-null portfolio. A5 needs frozen v0.1 and eligible historical prices. Next A3 seek independent verified dates. If absent test whether the Week 8 shifts persist across earlier vs later locked forecast vintages on identical contracts, separating 6.0 push normalization from raw Over changes. No tuning or new sample claim.

## December 20, 05:00 CST | December 19 night | A3 matched forecast revisions

Continue the opening plan from d7d348aa6c477180d463c6d29ea857304b7eccb1. No new independent run archive paired with finals found. Test whether Week 8's conditional Over gap relative to archived Day-0 persists across two Dec 12 forecasts. Same line and game required, unchanged within 1e-12 for numerical equality. V15 is a second comparison. Added sensitivity includes all 6.0 forecasts regardless of eventual push to check outcome selection, with no directional grades on pushes.

[Output, hashes and chronology](../results/2026-12-20-nhl-plan-a-vintage.json). Locked panel e286e801199c2029ac9dc101a3405eea091581bd3823721194224d9c6ed43758. Frozen NHL-OU-DAY0-V1-2026-10-25, Legacy SegmentChampion (research), NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. Early Dec 11 19:30:57 UTC and updated Dec 12 17:42:23 UTC, first recorded game Dec 12 18:00 UTC. Both feature cutoffs exclude Dec 12 with history through Dec 10 and 11 respectively. No authenticated per-quote timing. Of 13 later games, exclude FLA at DET and VAN at LAK added, PIT at TBL and EDM at OTT changed lines, ANA at BUF and STL at DAL outside 6.0/6.5. Seven matching totals, two at 6.0 (both Over), five at 6.5 (two Over). These are a subset of the existing panel.

Challenger minus Day-0, percentage points. Conditional Over equals raw Over divided by one minus push. Adjustment is the difference in each model's conditional minus raw Over probability.

| Line, model | Early raw | Early adjustment | Early conditional | Later raw | Later adjustment | Later conditional | Max absolute change in conditional gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 Week 8 | −1.5354 | +3.5957 | +2.0604 | −1.5916 | +3.6520 | +2.0604 | 0 |
| 6 V15 | −5.3328 | +2.2416 | −3.0912 | −5.9131 | +2.1818 | −3.7313 | 1.9926 |
| 6.5 Week 8 | +5.1031 | 0 | +5.1031 | +5.1031 | 0 | +5.1031 | 0 |
| 6.5 V15 | −4.5301 | 0 | −4.5301 | −4.1675 | 0 | −4.1675 | 1.0642 |

Across Dec 2–8, 11–13 and 19, 31 decided 6.0 games show Week 8 raw −1.5413 plus adjustment +3.5391 giving +1.9979. V15 −4.6329 plus +2.3462 gives −2.2867. Week 8 reverses sign on 31/31, V15 on 3/31. Including the five push games for forecast comparison gives Week 8 reversal on 36/36 (−1.5358 raw, +1.9958 conditional). All 35 at 6.5 have zero push probability. Mean gaps are +5.1031 and −5.5194. Preserve conditional direction and three-way settlement as separate estimands.

One date of paired revisions cannot support date-block uncertainty or validation. No additional games, external comparison, pricing inference, changes to scoring, roles, tiers, Kelly, cash, application or roadmap. A1/A2, A4 and A5 retain their prior gates. Next A3 quantify how much of each model's raw 6.0 difference is attributable to its push probability versus direction by a symmetric two-factor decomposition, preserving original forecasts and date clustering. Prioritize verified independent observations if available.

16 tests passed (five new), all 39 late model-game tuples matched, Over divided by Over plus Under independently reproduced eight revision and four inclusive means. Two outputs identical. With the 02:00 source layout and PYTHONPATH=scripts/research, call nhl_plan_a_vintage_20261220.analyze(private, results), JSON sorted with indent 2 and final newline.

```
b12203666bd4446a9f706824b6a5d449f05fbc1533419fe124efe1abf7f330c7  scripts/research/nhl_plan_a_vintage_20261220.py
de5c8bb9b7e99a426f03a1669ad49ca26703e31ffee452eceec009d873e58647  scripts/research/test_nhl_plan_a_vintage_20261220.py
e39891247dd6b68f185ea882bd0bdffce11e32f4951af38e6c19bb4dd2434bc5  docs/research/results/2026-12-20-nhl-plan-a-vintage.json
```

## December 20, 06:00 CST | December 19 night | A3 close

Continue the 22:00 plan from e78a8adc13f400dc1b44cd63920d14d5fe711f36. No new independent archive with verified finals identified. [Analysis](../../../scripts/research/nhl_plan_a_close_20261220.py), [tests](../../../scripts/research/test_nhl_plan_a_close_20261220.py), [results with input hashes, releases and chronology](../results/2026-12-20-nhl-plan-a-close.json).

Hypothesis: Week 8's extra push mass more than offsets its higher conditional Over forecast relative to historical Day-0. Use all 36 regular-season 6.0 games on 11 dates (19 Over, 5 push, 12 Under), excluding 44 other lines from the locked 80. Keep the 02:00 exclusions, game-day-exclusive histories and forecast versions. December 2–8, 11–13 and 19 CT. No certified quote times. Panel e286e801199c2029ac9dc101a3405eea091581bd3823721194224d9c6ed43758. Frozen NHL-OU-DAY0-V1-2026-10-25, Legacy SegmentChampion (research) and NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. No model fit.

For push probability u and conditional Over q, the forecast vector is ((1−u)q, u, (1−u)(1−q)). Average the two orders of changing u and q from baseline to challenger for each game. Apply to raw Over, summed three-state Brier and natural log loss. Mixed vectors serve only to allocate the difference. Equal game weights, paired whole date resampling (10,000, seed 20261219, ranks 250 and 9750). The additional error attribution extends the planned probability calculation.

| Challenger and quantity | Push contribution | Direction contribution | Total difference [nominal 95%] |
|---|---:|---:|---:|
| Week 8 Over, pp | −3.254 | +1.718 | −1.536 [−1.574,−1.508] |
| V15 Over, pp | −2.650 | −1.995 | −4.646 [−5.006,−4.285] |
| Week 8 Brier | +.000514 | −.004222 | −.003708 [−.016323,+.011991] |
| Week 8 log loss | −.000723 | −.004846 | −.005569 [−.036143,+.033638] |
| V15 Brier | −.000457 | +.001467 | +.001011 [−.015600,+.022012] |
| V15 log loss | −.002777 | +.001615 | −.001162 [−.031924,+.039841] |

Day-0, Week 8 and V15 Brier/log respectively .604036/.995992, .600328/.990422, .605046/.994830. Week 8 direction improved mean Brier while the push contribution slightly worsened it. Week 8 total Brier delta ranges −.005758 to +.000878 on single-date omission. All four total loss intervals cross zero. Forecast differences alone carry no validation or pricing conclusion. No independent holdout, multiplicity correction or prospective claim.

22 tests passed (6 new and 16 prior). Two outputs matched byte for byte. Independently verified each direct loss using the original probability triples and both push log contributions via binary push loss. Use the 02:00 private source layout with PYTHONPATH=scripts/research and nhl_plan_a_close_20261220.analyze(private, "docs/research/results"), sorted JSON, indent 2, final newline.

```
ebb79432f43c99c87fbe28b8341b58f8e42cf9ed96827e71a34e47e2baf4d904  scripts/research/nhl_plan_a_close_20261220.py
65a50e379b1a4bd9b354d97aaadc3debc588378aa00c9f19e3f8cc37d439100d  scripts/research/test_nhl_plan_a_close_20261220.py
f8d4bf1ccb06463ebf992507d7c7b2c692aaabe32e30955f959cb785146fe689  docs/research/results/2026-12-20-nhl-plan-a-close.json
```

## Overnight summary

1. A3 pooled sensitivity complete. On 21 games switching 71 matched December 12 forecasts kept all four comparisons' directions. Week 8 ML and V15 OU cleared the descriptive dual-loss screen, but removing the sole push reversed the V15 log advantage.
2. A3 calibration advanced. The 21 games are inside the 29, 79 and final 80-game panel. Only SJS at VAN added to 79 at 01:00. All eight overall loss intervals span zero. Two 7.0 games dominated Week 8 push log improvement. At 6.5 Week 8 moved all 35 forecasts by +5.103 pp. At 6.0 the close isolates the raw reversal. Independent dates, external matching and train-only recency evaluation remain open.
3. A1/A2 manual chronology and robustness remain complete. One Dec 19 aggregate already counted elsewhere adds no prospective or dependence evidence.
4. A4 blocked on exact approved joint solver, approval and a non-null reference solution, then dependence and out-of-sample growth and drawdown validation.
5. A5 blocked on frozen v0.1 replay and eligible historical prices. Preserve holdout. No tier, return, sizing, cash or authorization inference.
6. Research documentation and evidence updated. Verified Plan A slots 22:00, 01:00, 02:00, 04:00, 05:00 and 06:00. The 23:18 CST decision exists. Separate 23:00, 00:00 and 03:00 Plan A checkpoints remain unverified. No duplicate credit. No change to releases, application, operations or roadmap. Plan A stays active. Next lock a disjoint pregame cohort and measure push and direction by line against official finals before tuning or changing any role.
