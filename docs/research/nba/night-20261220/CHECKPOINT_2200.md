# Opening checkpoint — night beginning December 20, 2026
Scheduled22:00 America/Chicago; checkpoint22:11 December20. Plan item N20-02 executed after plan commit0d7399dc5d674cf7b0034c55abe696cc158a8994 (GitHub timestamp2026-12-21T04:07:35Z =22:07:35 Central). PLAN.md's introductory22:10 is a transcription error: the commit timestamp is the authoritative plan-recording time, before analysis. NightID20261220 persists across midnight. Verified baselinee1e26cad03e97bcccf0f3d0c9d67dc2290df9314. Existing draftPR60, no merge.

## Objective and predeclared hypotheses
Continue chronological R3/R4 comparison after checkpoint1. Original admission evidence remains incomplete; opening priority N20-02 exercises early-season state absent from the retained cohort (minimum21 prior current-season games). Expected prior-season EWMA seeding difference decays with .9^n. Initial assumption that forecast date alone causes a season reset was rejected by the first synthetic replay. Expanded the case distinction to league-opening versus team-opening after another league result. This is a labelled refinement of the synthetic test, not an outcome-driven model or cohort change.

## Exact sources, population and methods
Frozen source files at baseline:
- legacy_models/nba_r3/scoring_core.py SHA256d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e
- legacy_models/nba_r4/scoring_core.py SHA256774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864

Source bytes verified before AST parsing. Compile only four inspected feature definitions and contiguous in-memory history-state block; no original imports, prediction, market, account or output code. Reproduction Python3.12.16, standard library only. All history dates must precede target; same-day/future histories are rejected by the research harness.

Explicitly synthetic H/A histories: three games April1,4,7,2026 labelled2025-26, home110/away105; current-season paired games fromOctober1 every3days, home102/away100, labelled2026-27. Evaluate n=0,1,5,10,20,25; forecast targets October1–December15, current history throughDecember12. Separate zero-team-game scenario adds an October1 C/D101–99 result and forecasts H/A October4, triggering league season reset without H/A current games. Empty-history cold-start case also tested. These are artificial schedules, not claims about real NBA dates.

29 unique synthetic history keys across nested fixtures;83 history-row occurrences across7 nonempty cases. Do not count them as independent evaluation observations. Six paired boundary scenarios plus two triggered-reset and two cold-start model scenarios =16model cases. Test27of28features, excluding independent analytical Elo certification;432comparisons at1e-10 tolerance. All scenarios retained, no result-driven exclusions. No quotes, fitted parameters, V3 mapping or model predictions used.

Independent expectations use known prior H-A margin10,current margin4, EWMA alpha.1, R3 initial seeds+/-5, R4zero. After reset and n current games, EWMA gap=10*.9^n. For n>=1, R3 EWMA difference=4+6*.9^n, R4=4*(1-.9^n). Rolling5/10 use available current games immediately, rather than blending prior games until the window fills. Tested constant margins do not certify varying-window ordering.

## New numerical findings
| Scenario | R3 cumulative margin difference | R4 cumulative margin difference | R3 EWMA difference | R4 EWMA difference | R3-R4 EWMA |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 team games, no new-season league result |10|10|2.710000|2.710000|0|
| 0 team games, another league result triggered reset |10|0|10.000000|0.000000|10.000000|
| 1 current game |4|4|9.400000|0.400000|9.000000|
| 5 current games |4|4|7.542940|1.638040|5.904900|
| 10 current games |4|4|6.092071|2.605286|3.486784|
| 20 current games |4|4|4.729460|3.513693|1.215767|
| 25 current games |4|4|4.430739|3.712841|0.717898|

The first rejected forecast-date reset assumption differed in11model-feature values:6R3,5R4. With no new-season history row, both retain season_stage3,league_avg_total215,previous_margin difference0 and rest7. After another league game triggers the reset, H/A season_stage0,league_avg_total200;R3 rest3 versusR4rest7, prior margin difference10 both. This follows frozen state behavior; no claim that an actual operational opening prediction was wrong.

432/432 feature comparisons pass,maximum absolute residual5.329070518200751e-15. Post-reset prior-seed retention34.8678%after10games,12.1577%after20,7.1790%after25. No hard20/25-game switch observed. This supports continuous EWMA carryover as a future research variable; it does not establish the best early-season forecasting method.

## Earlier real evidence, unchanged
Private modeldata snapshot SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d;source manifest ../night-20261219/CANDIDATE_ADMISSION_0000.json.59 paired captures become28 unique games after31 repeats removed,earliest timezone-aware input_cutoff_utc/run_id on pairedDate/Away/Home,without outcomes/prices. Six selected original runs;datesDec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5.28/28 official ESPNfinaljoins,zero outcome exclusions. Histories prior to game date;26direct pregame forecast/quote checks plus2December8 external receipt references. Recorded finished-time fixed-clock limitation remains explicit. Exact fitting/selection provenance and input availability corroboration remain unresolved. These facts are earlier verified evidence, not rerun or new samples tonight.

| Earlier retrospective metric | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |13.583007|13.631843|
| Margin RMSE |16.898746|16.891659|
| Total MAE |14.621056|14.621056|
| Structural ML Brier |0.272226|0.272618|
| Structural ML log loss |0.755830|0.754517|

R3 MAE advantage0.048836points;R4 slightly lower marginRMSE andMLlogloss. BothMLscores worse than fixed50/50 Brier.25/logloss.693147. Prior date sensitivity flipsMLranking. Only28games/fivedates,correlated observations and sparse probabilitybins; no significance or superiority claim. Synthetic results supply no new calibration/error/return estimate. Certified untouched OOSgames0. Prospective performance, EV/ROI, Kelly validation and reconciled actual cash P&L unavailable in this iteration.

## Tests, reproducibility and review
Function scripts/research/nba_early_season_boundary_check.py added atc2f15fb6fe5677546374f98268da725234af1084;aggregate EARLY_SEASON_2200.json at294131d46e0b8b0248ae681398e285cf53c9e886. ScriptSHA256f809617d9d35e1feab1ea2987d6c7887fdb01cd5637e192771f4ea1902f25753;aggregateSHA256fb2e7ac79a685f609c3fc4dda45cc871b5f1236bad1ccaf057ba0d1defdbfe9a.
Passed432feature checks,14individual deterministic repeats plus complete result repeat,2source-tamper rejections,2same-day/future history rejections,2missing/unknown model rejections,6scenario gap checks. A test-harness variable reuse affecting the second reset scenario was caught and corrected before final passing run; frozen evidence unchanged. Initial hypothesis mismatch is retained explicitly, not silently made a passing hypothesis.
Reproduce from a repo checkout with matching frozen sources and script:
```python
from pathlib import Path
import importlib.util, hashlib, json, platform
path = Path('scripts/research/nba_early_season_boundary_check.py')
spec = importlib.util.spec_from_file_location('boundary', path)
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
sources = {m: Path(f'legacy_models/nba_{m}/scoring_core.py').read_bytes() for m in b.PINS}
r = b.check(sources)
assert r == b.check(sources)
assert r['feature_checks'] == 432
assert r['initial_hypothesis_test']['mismatched_model_feature_values'] == 11
for bad in ({'r3': sources['r3']}, {**sources, 'other': sources['r3']}):
    try:
        b.check(bad)
    except ValueError:
        pass
    else:
        raise AssertionError('Model-key validation failed')
r['tests']['missing_or_unknown_model_rejections'] = 2
r['reproduction'] = dict(python_version=platform.python_version(),
    script_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), standard_library_only=True)
print(json.dumps(r, indent=2, sort_keys=True))
```
No database or account access needed for this test. Baseline CI Researchpathguard50622492698 andVerifyrepositorycontracts50622492747 passed; new-head CI must be checked separately. Public outputs only synthetic/aggregate evidence, no raw/private/account rows.

## Decision, blockers and full status
Decision: research only; record league-opening versus team-opening as distinct validation conditions. Do not mark FEAT-02 orFEAT-03 complete or alter frozen models. A representative real first-game/first-ten-game cohort is still required for predictive validation. Elo, variable-margin window ordering, alias handling and actual opening-season coverage not certified by this test.

| Night priority | Status at opening checkpoint | Next action |
| --- | --- | --- |
| N20-01 chronology provenance | Blocked on original evidence | Inspect remaining canonical build-engine text and adjacent export/fit records; seek exact fit/selection record tied to df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771, and33uncorroboratedbridgegames |
| N20-02 early-season boundary | Bounded synthetic check complete; real validation pending | Preserve discovered condition; no duplicate replay absent changes |
| N20-03 real cohort expansion | Pending | Inspect original early-season archive coverage/cutoffs; deterministic admission only |
| N20-04 follow-up | Pending | Highest eligible unfinished test after source inspection |
| N20-05 close | Pending06:00Dec21 | Reconcile verified hourly checkpoints for night20261220 |

Full PlanB:MOD-01inprogress;FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending.39formal tasks; this subordinate check does not complete a formal validation task. No user file-location action required now. Exact remaining admission blocker: original coefficient final-fit/selection evidence, remaining33of47Nov6–11bridgecorroborations,and recorded-clock/input-availability limitations; these do not invalidate descriptive arithmetic or prove leakage. Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122,PlanAoperational scoring,roles,tiers,sizing andauthorization unchanged. Canonical detailed reporting instructions already verified in docs/engineering-policy.md.
