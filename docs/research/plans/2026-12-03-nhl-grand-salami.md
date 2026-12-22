# NHL Grand Salami research plan

**Updated:** 2026-12-19 (America/Chicago)  
**Status:** research only; no release or wager authorization.  
**Source index:** [commit-pinned GitHub and private-source register](../nhl-grand-salami-source-index.json).  
**Existing detailed evidence:** [recovery and matched comparison](https://github.com/jbergmann56/sports-betting/blob/9816cdf27a35eca1cf698670b591b5062580d738/docs/sports/nhl-grand-salami-recovery.md).

## Purpose and authority

Continue Grand Salami probability research on reproducible, point-in-time evidence. The GitHub repository is the authoritative record for code, specifications, small fixtures and research decisions. Original frozen model artifacts and saved predictions remain the authority for their historical outputs. The existing private shared `gambling/modeldata` SQLite store is the intended research-data store; actual account P&L comes only from the separate reconciled account store. Do not copy private mixed archives, raw sportsbook/account data or runtime SQLite into public Git.

The source index pins Git blobs on `sport/nhl` (PR #23, merged there on December 3) and on the open shared-data PRs #21 and #22. None of those sources was merged to `main` at this review. A research-plan PR from `main` makes this roadmap discoverable; it does not integrate the feature code, certify live scoring or promote a model. Daily manual betsheet operation can continue on its own release path.

## Current evidence and limitations

- Original V14 daily residual formula has been reproduced numerically from a hash-verified package: 1,077 dates in source, including 850 regular-season slates and 6,112 games. The original October 10 S=85.5/G=87.5 checkpoint replays as Over .4648287726477631, Under .5137226355339212, equality .02144859181831569. That equality at a half-goal Grand Salami line cannot be a legal push; retain V14 as an audit reference.
- Integer-split and parity-matched integer-goal challengers eliminate impossible half-line pushes. The season-forward test has 728 slates (2022–25) and 2,912 model-date rows. It evaluates at the **sum of constituent game lines**, not a captured direct Grand Salami quote. The simple market-sum Poisson control has Brier .544280 and log loss .824207; integer split .544422/.825743, parity .546364/.829310, original V14 .547164/.861237. Integer split does not beat the control in the 2023, 2024 and 2025 season folds. The prior bootstrap is descriptive because history had already been inspected.
- The original V13 rollout CSV was recovered and hash-verified. Its 2,621 regular-season training games reproduce the frozen V11 moneyline PMF and aggregate winner checkpoint to machine precision. The independent original October 25 GS spread score checkpoint was recovered and byte-replayed. Its quote capture time is missing, so it remains outside the price-verified paired cohort.
- A recovered V15 **prior-season clone** is a retrospective PoissonRegressor refit with proxy inputs, not the exact historical V15 forecast ledger. On 536 complete matched slates (3,911 games; 373 observed-input game rows, 3,538 proxy rows), the market-sum Poisson control scores Brier .546512/log loss .834851 and the clone .548725/.837305. Only 49 slates have all observed constituent inputs, and those are not independently verified direct Grand Salami price snapshots. This does not establish a V15 edge, direct-price ROI or an actionable betting signal.
- The standalone November 28 reproduction package and report are hash-indexed in the source index. They are historical checkpoints and remain private because the package includes mixed research/account material. The newer repository scripts are the active reproducible code references.

## Work sequence

| Priority | Work | Output and acceptance gate |
|---|---|---|
| 0 | Verify Git and data synchronization | Confirm pinned file SHAs and PR state; locate the actual shared `modeldata` SQLite, inspect migrations and import receipts, register only reviewed research sources with exact archive/member digests and byte-identical readback. Record missing files and duplicates. Keep existing historical records immutable; no account import through research tables. Mark actual-store synchronization complete only after an operational-store receipt and independent readback exist. |
| 1 | Recover exact frozen comparisons | Seek the original historical V15 per-game forecasts and an independent original Grand Salami spread scoring checkpoint. Verify byte hashes, release IDs, time cutoffs, event joins and golden score parity. If inaccessible, keep each comparison explicitly blocked; never substitute the V15 clone or reconstructed spread probabilities as original outputs. |
| 2 | Freeze one paired cohort and protocol | Pre-register date range, regular-season eligibility, complete-slate IDs, source cutoffs, constituent and direct Grand Salami quote timestamps, sportsbook, line, side, price, market rule, missingness and exclusions. Evaluate all eligible slates and both sides, including negative EV and blocked rows. Split discovery and later holdout by season/date; preserve a genuinely prospective set. Never select slates after seeing finals or a favorable candidate. |
| 3 | Compare probability models | On the same chronological, price-matched cohort compare frozen V14 audit, integer split, parity matched, exact V15 if recovered, and market-sum Poisson control. Score three outcomes (Over, Under, Push) using legal integer-goal settlement; return stakes on ties where the actual quote rules specify a push. Report paired Brier/log loss, calibration, coverage, season and slate-size segments, effective sample size, missingness, and uncertainty clustered by date/season. Keep the 728 and 536 retrospective cohorts distinct. |
| 4 | Pre-specified sensitivity and prospective collection | Test recency weighting, shrinkage and bucket hierarchy using training seasons only; do not tune on the holdout. Collect user-pasted or certified source quotes prospectively with original individual retrieval times and direct Grand Salami price, then score before outcomes. Audit late/missing and mismatched sportsbook quotes rather than backfilling them. |
| 5 | Decide and hand off | Publish a decision record with dataset/manifests, script commit, seed, exact commands and outputs, paired comparisons, uncertainty, failure modes, and a reject/research-only/shadow recommendation. Promotion requires separate approved implementation, frozen golden parity, calibrated price-based EV, eligible tier rules, CI/review, and explicit release/authorization record. Do not treat this plan, STAGED imports or retrospective EV as promotion. |

## Measurement contract

- Primary probability outcomes are the legally settled Over/Under/Push categories for the actual line; a half-integer total has zero push probability. Discard no slate merely because a model or quote is missing; label its coverage reason and restrict paired metrics to explicitly listed common rows.
- Use the same as-of inputs for all comparators and report paired differences with a method fixed before evaluating the new holdout. State whether intervals are descriptive historical uncertainty or genuinely prospective evidence. Retain date and season as grouping units. Publish counts for complete slates, games, prices, proxy inputs and excluded dates.
- Direct-price EV requires contemporaneous quoted decimal/US odds, rule and time for both the candidate and the control. Proxy lines and modeled probabilities alone cannot establish market ROI. Actual cash P&L is never inferred from hypothetical quote settlements; it requires reconciled user wagers, settlement and account transactions.
- Full Kelly and Adjusted Kelly remain unavailable where the verifiable frozen release/posterior and exposure-dependent solver are missing. The V10/V12 joint posterior-aware adjustment must be recovered and validated before a new number is shown. No arbitrary shrink factor or stake recommendation.
- Refit challengers under new research IDs. Preserve V11 operational scoring, frozen original tiers, recorded authorization, original V14 formula and all prior predictions.

## Reproduction and synchronization checklist

1. Resolve the source-index branch heads against GitHub; a moved branch does not alter pinned commit URLs. Update the index only with a new reviewed commit and state what changed. Keep the research record on a PR and merge after documentation/CI review.
2. Hash private input archives and members before any read; record file inventory, row/date counts, release/source cutoffs and import plan. Run the existing `gambling/modeldata` staged import on a safe copy first, then an authorized operational store, and verify byte-identical readback, deduplication, ledger row counts and receipt. Record a blocked state if the actual store cannot be accessed. No inferred import from a successful isolated test.
3. Re-run the V14 checkpoint, 728-slate walk-forward, and 536-slate matched comparison with the exact private inputs and repository commit when available. Compare outputs to the published hashes and numeric summaries; capture command, Python/dependency version, seed and result hashes. A missing private archive leaves that gate unverified, not passed.
4. For each new research experiment, commit code/tests/small fixtures and a decision or implementation report in the same GitHub PR; update this plan/index and `ROADMAP.md` as needed. Confirm remote branch SHA and CI result. Daily betsheet development and production release decisions remain separate.

**Next actionable gate:** obtain an actual shared `modeldata` SQLite receipt and independent readback when private access is available; continue seeking the exact original issued historical V15 ledger; capture a complete, timestamped prospective paired direct-GS/constituent slate under the registered protocol. The original spread scoring checkpoint is recovered within its stated limits.


## Run status — 2026-12-04 synchronization check

**Priority 0 result: BLOCKED, not passed.** GitHub source pins and PR state were rechecked. PR #21 remains an open draft and explicitly lists actual operational SQLite import, private artifact location, full current-store integration and clean-checkout parity as remaining work. PR #22 remains an open draft; its evidence covers isolated temporary source-table tests, while actual current synchronization is explicitly unverified. The current Work Mode workspace contains no project clone or operational SQLite, so no operational-store receipt or independent readback can be produced in this run. No import, account write, model promotion or scoring change was performed.

The next required input for this gate is access to the existing private shared gambling/modeldata SQLite and the exact private source archive through the approved local path. Once available, run the existing staged sync/readback procedure and publish the reconciliation receipt; until then, keep operational_shared_modeldata_import_readback_verified=false.


## Run status — 2026-12-04 frozen-comparison search

**Priority 1 result: BLOCKED, not passed.** The private Library search located related evidence: a frozen V15 prospective-control workbook with 24 totals and 24 ML/PL rows, and an October 27 11-game pregame report containing a Grand Salami 69.5 diagnostic. These artifacts do not provide the exact historical V15 per-game forecast ledger requested by the gate. The prospective-control workbook marks Grand Salami as blocked because the posted quote was missing. The October report explicitly labels its Grand Salami calculation unvalidated, notes that the quoted date/title was inconsistent with the fixtures, and says no historically verified same-slate Grand Salami residual calibration exists. Therefore neither artifact is substituted for the missing original V15 ledger or independent original spread checkpoint. No model, price, P&L, tier or authorization claim changed.

The search is evidence that related private research artifacts exist; it is not evidence that the exact frozen ledger or original spread checkpoint has been recovered. Keep `exact_frozen_historical_v15_forecast_ledger_available=false` and `independent_original_gs_spread_checkpoint_available=false` until byte hashes, as-of inputs, event joins and replay parity are independently verified.


## Run status — 2026-12-04 fallback artifact search

**Priority 1 search result: still BLOCKED, not passed.** The persistent research-file search recovered related artifacts, but none satisfies the exact-frozen-comparison acceptance gate.

### Objective and hypothesis

The objective was to determine whether the saved artifacts contain either (a) the exact frozen historical V15 per-game forecast ledger needed for a paired historical comparison or (b) an independent original Grand Salami spread scoring checkpoint. The working hypothesis was that the October 24 frozen V15 snapshot or the direct-line audit might provide one of those artifacts. Both were rejected as insufficient after source and content review.

### Sources, population and inclusion rules

- `NHL_V15_PROSPECTIVE_CONTROL_2026_10_24.xlsx` (22,253 bytes): included because it is labeled `NHL-V15-2026-10-24-FROZEN-01`, frozen at 2026-10-24 13:53:48 UTC, and contains the V15 totals output and provenance tabs. It covers 12 games, 24 totals rows, and 24 ML/PL rows. It records Grand Salami as blocked because no posted GS quote was present.
- `NHL_NOV2026_RECOVERY_REPORT.md` (7,799 bytes): included because it audits the archived November recovery population. It reports 37 physical matchups, 558 model-side records, 360 quote-side records and 60 event-capture records; only 3 November 6 games have frozen V15 totals probabilities, while 92 other V15 totals rows are explicitly unscored for missing validated features.
- `NHL_GRAND_SALAMI_DIRECT_LINE_AUDIT_V1.csv` (1,213 bytes): included because it contains direct Grand Salami lines and outcomes. It has 10 rows from 2022-02-16 through 2026-10-10, but no model forecast, spread score, quote timestamp or independent original release identifier.
- `NHL_OCT27_REVISED_11_GAME_PREGAME_SCORE_REPORT.md` (6,452 bytes): included because it contains an 11-game research-only aggregate diagnostic. It reports a 69.5 GS total at -103/-117, sum of individual book totals 67.5, V15 expected-goal sum 68.35, and nominal independent-game probabilities of Under 56.5% / Over 43.5%. The report itself says the pasted title says October 17 while the fixtures say October 27, and that no historically verified same-slate GS residual calibration exists.

No account data, runtime SQLite, wager, model score, frozen V11 behavior or production record was read or changed.

### Model/version and cutoff

The Oct. 24 workbook identifies `V15 Conditional Count V6` under `NHL-MODEL-AUTHORITY-V15-2026-10-22`, with a first puck drop before the slate and features based on 167 pre-Oct. 24 results. The Oct. 27 report uses the frozen V15 conditional-count model with three official Oct. 26 finals added to a fresh pregame feature-history copy. These are frozen research artifacts, not a new release and not a substitute for the missing historical ledger.

### Method and comparison baseline

The method was artifact-level provenance and coverage validation against the Priority 1 acceptance requirements: byte/hash identity, release ID, as-of cutoff, event joins, model-side forecasts and replay parity. The only available baseline evidence is descriptive: the Oct. 24 workbook reports published 2023–25 walk-forward Brier 0.248447 versus market 0.249160 and log loss 0.690039 versus 0.691477 on 3,898 games; the November recovery report reports Day-0 versus NHL ML V3 on 34 games, with Brier 0.41907 versus 0.42794 and log loss 0.60767 versus 0.61765 across five distinct dates. Neither comparison evaluates an exact historical Grand Salami model, and neither is prospective GS evidence.

### Quantitative result and uncertainty

| Artifact | Coverage | Gate result |
|---|---:|---|
| Oct. 24 V15 frozen snapshot | 12 games; 24 totals; 24 ML/PL rows | Single-slate snapshot; no direct GS quote; not the historical V15 ledger |
| November recovery audit | 37 matchups; 558 model rows; only 3 frozen V15 totals rows; 92 V15 totals rows unscored | Insufficient ledger continuity and feature coverage |
| Direct GS line audit | 10 direct-line rows; 8 Over / 2 Under outcomes; no model scores | Descriptive market/outcome evidence only; no spread checkpoint |
| Oct. 27 GS diagnostic | 11-game slate; 69.5 line; Under 56.5% nominal model probability | Unvalidated; date/title mismatch; no verified same-slate calibration |

The 10-row line audit has no model-vs-outcome sampling uncertainty to estimate because it contains no model predictions. The published Brier/log-loss figures above are historical/descriptive or exploratory as labeled by their source artifacts; they are not independent out-of-sample evidence for Grand Salami promotion.

### Decision impact and explicit non-support

Priority 1 remains blocked. The evidence does not support marking `exact_frozen_historical_v15_forecast_ledger_available=true`, `independent_original_gs_spread_checkpoint_available=true`, or any operational modeldata synchronization claim. It does not support a Grand Salami EV, ROI, tier, Kelly, wager or release decision. No frozen V11 operational scoring behavior changes.

### Next step

The next safe action is still to obtain the approved private archive/local database path and the actual shared `gambling/modeldata` SQLite for staged import and independent readback. If those become available, verify the exact historical V15 ledger and original spread checkpoint against hashes, release IDs, cutoffs, joins and golden outputs before freezing the paired cohort.

## Run status — 2026-12-04 paired-cohort pre-registration

**Priority 2 protocol subgate: registered; data gate remains pending.** The [paired-cohort protocol](2026-12-04-nhl-grand-salami-paired-cohort.md) was committed before any qualifying 2026-12-05-or-later slate outcomes. It fixes the population, same-book five-minute quote window, pregame cutoff, legal three-outcome settlement, market-sum Poisson baseline, paired scoring and date-clustered uncertainty method. The existing Grand Salami capture adapter was read to align the protocol with its exact dated official-time event and full-slate checks. This registration contains no new quotes, scores or model results: 0 eligible prospective slates and 0 paired direct-price comparisons at registration. The full Priority 2 gate remains open until a complete, timestamped prospective capture and immutable pre-outcome score manifest are recorded. Priority 0 actual-store readback and Priority 1 exact frozen comparison recovery remain blocked. No frozen V11 behavior or authorization changed.

## Run status — 2026-12-04 prospective capture readiness audit

**Priority 2 capture acceptance: PENDING.** This is a code-and-protocol audit, not a captured slate or model validation.

### Objective and hypothesis

Determine whether the pinned NHL capture adapter by itself can establish every field required for the pre-registered same-book, five-minute Grand Salami cohort. The hypothesis was that a successful saved-input capture receipt might suffice. Source review shows that it supplies several necessary fields but does not, by itself, certify all paired-cohort requirements.

### Exact sources, population, inclusion and coverage

Read the commit-pinned `capture_grand_salami.py` (blob `ad707e156bc43aa0f91c9d68419603e4d22a0f69`), `capture_intake.py` (blob `3dabe92b6c900a6a4ce0a69ccae56918afe320af`) and `pasted_board.py` (blob `d72af64739ecd458b0f79d6910bd811ad7122bda`) at `sport/nhl` commit `9816cdf27a35eca1cf698670b591b5062580d738`, alongside the [registered paired-cohort protocol](2026-12-04-nhl-grand-salami-paired-cohort.md). This audit covers code paths and evidence fields, not observed quotes: 0 captured prospective slates, 0 eligible paired slates and 0 outcome observations. Include future dates in the coverage ledger even when a quote is missing or blocked. Only complete regular-season Central Time slates with pregame, same-book, timestamped direct and constituent totals within five minutes may enter paired scoring.

### Model/version, method and baseline

No model was run. The code is a saved-input research adapter over the shared Bovada capture; it does not certify a V11/V14/V15 forecast. The comparison baseline remains the pre-registered market-sum Poisson control, pinned with each future slate's inputs before results. The audit compared emitted receipt/evidence fields to each protocol acceptance item, without using finals or selecting dates.

| Required evidence | Pinned adapter behavior | Cohort disposition |
|---|---|---|
| Direct GS identity, open pairs and official-time rule | Exact dated aggregate title, open pregame event, three paired markets; records aggregate event, market/outcome/price IDs, body hash, URL and capture times | Necessary direct-quote evidence if raw attempt is retained |
| Constituent totals and original times | `prepare` records accepted game quotes, event IDs, attempt IDs, source URLs, snapshot and received times | Verify every official slate game and its paired total sides in the external cohort check |
| Full slate | Caller supplies `full_slate_attested`; `prepare` records missing games and can return accepted games with missing games; `parse_event` trusts the caller's attestation | Compare official game-ID set, accepted physical games and aggregate rule independently; missing games block paired metrics |
| Same book and five-minute window | Direct and physical rows originate from the shared Bovada run, but the functions do not compute a cross-row five-minute spread or issue a cohort eligibility decision | Check original per-attempt times and bookmaker identity across every direct and constituent quote |
| Rule, score cutoff and immutable result | Exact aggregate official-time title is checked; no independent market-rule receipt, pre-outcome model manifest or final-score settlement is produced here | Preserve raw bytes and rule evidence, freeze model/input hashes before puck drop, then settle from official finals |
| User-pasted fallback | `pasted_board.py` labels quotes `USER_PASTED_UNAUTHENTICATED` and leaves quote-modification time unknown | Retain as presentation/coverage evidence; no primary cohort admission without independent time/book/rule verification |

### Quantitative result, uncertainty and decision

The inspected adapter has three Grand Salami market pairs and expects six physical-game quote slots per accepted game, but there are **zero new capture records** in this audit. No Brier, log loss, calibration, paired interval, EV, ROI or sizing result is estimable. This is a deterministic implementation-coverage diagnostic, not out-of-sample or prospective model evidence. A successful `COMPLETE_SAVED_INPUT_RESEARCH` receipt alone does not establish primary-cohort eligibility, operational SQLite synchronization, frozen-model parity or wagering authorization. Keep all related source-index availability flags unchanged.

### Next step

At the next eligible pregame slate, retain the original shared capture manifest/attempt bytes and official schedule; independently verify the official versus accepted game-ID sets, all direct and constituent quote IDs, same book, maximum five-minute capture-time spread, individual freshness, and explicit market rule. Freeze a per-slate model/input/quote manifest before first puck drop, including blocked reasons and both quote sides. Only after official finals should legal settlement and the pre-specified paired metrics be computed.

## Run status — 2026-12-04 original spread checkpoint recovery

**Priority 1 original spread checkpoint subgate: RECOVERED AND BYTE-REPLAYED.** The exact historical V15 forecast-ledger subgate remains blocked. This does not certify a live quote, a betting tier or a model promotion.

### Objective and hypothesis

Test whether the separately saved October 25 Grand Salami Spread Day-0 research package is the independent original spread scoring checkpoint described in the plan, and whether its frozen result can be reproduced from the original V13 training input. The candidate passed package/member hash and byte-identical replay checks. It is a **spread** checkpoint, separate from the V14 Grand Salami **totals** residual replay.

### Sources, population, inclusion/exclusion and cutoff

- Private `NHL_GS_SPREAD_DAY0_2026_10_25.zip` SHA-256 `7aa985c4b3fdf9387978665529b6cc46469ac0452ad15c22e3aa680768898541`. Members: original `run.py` SHA-256 `e11b8a1e686f2e319197048cf2c587e491c4dbfbde9e03c1825bdff9401fd9ab`, `RESULTS.json` `608972dfc29b41611038dc070d116d0b6bb236b2fe9b4e4a338e6570314344b8`, five-game input CSV `f93a2e05a54e604257766cbd636d4ee8ce24c9d8bd3240926c6f1557df95a97e`, 2025 outcome-only validation CSV `c6c955d29b531076e9b5fcec23f6e8ae7e19b932fabe764b45204dfc0379d13c`.
- The accompanying October 25 authority note identifies `NHL-GS-SPREAD-DAY0-V1-PRODUCTION-2026-10-25` and explicitly preserves the source tag `GS_SPREAD_DAY0_V1_RESEARCH`; designation does not authorize wagers or validate the historical market.
- Original `NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip` SHA-256 `956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91`; contained `NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv` SHA-256 `ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12`.
- The original script includes 2,621 valid paired-ML regular-season training games on 360 dates from seasons ending 2023–24; it excludes rows without paired ML inputs. Its 2024–25 outcome-only audit has 1,312 games on 178 dates. The October 25 checkpoint covers five manually supplied matchup moneyline pairs and a GS spread of Away −2.5 / Home +2.5 at −110. Original quote-capture timestamp and market-side quote IDs are not present, so the five-game quote is **not** admitted to a price-verified cohort. The source documentation says the 2025 outcome set had been examined previously.

### Model, method, baseline and quantitative result

The source model bins no-vig away moneyline probability at [0,.35,.45,.55,.65,1], estimates empirical away-minus-home integer margin PMFs, shrinks each bin toward the pooled PMF by N/(N+100), and convolves matchup distributions. The source's 2025 comparison baseline is an empirical slate-size cover rate under a hypothetical uniform Away −2.5 threshold, **not actual historical GS spread quotes**. The original code was executed from a safe temporary copy with only its hard-coded input/output paths redirected to the byte-verified package; neither model logic nor frozen source was changed. `RESULTS.json`, the five-game input CSV and all 178 validation-date rows were byte-identical to archived outputs.

| Measure | Replayed original result | Coverage |
|---|---:|---:|
| Oct 25 Home +2.5 probability | 0.5817543778571932 | 5 games, one checkpoint |
| Oct 25 Away −2.5 probability | 0.4182456221428068 | 5 games, one checkpoint |
| Expected away-minus-home margin | +1.2359535675515616 goals | 5 games |
| 2024–25 outcome-only model Brier | 0.1776285265358136 | 178 dates, 1,312 games |
| 2024–25 slate-size baseline Brier | 0.18796965565826185 | Same 178 dates |

The source's 350-resample training-date bootstrap gives Away −2.5 probability bounds [0.3787314827128108, 0.45563190658297936] for the checkpoint. This interval omits quote uncertainty, model misspecification and season transfer. The 2025 Brier comparison is exploratory outcome-only evidence with a previously examined season, not a validated out-of-sample price test. The historical threshold was hypothetical; no spread EV, ROI, calibration or sizing inference follows from it. The archived October 25 EV/Full Kelly fields are mathematical diagnostics only and are not newly certified by this replay.

### Decision impact and next action

Mark only `independent_original_gs_spread_checkpoint_available=true`, with this precise scope: original package recovered and byte-identical score replayed. Keep the exact frozen historical V15 ledger, price-verified paired cohort and operational SQLite readback flags false. Next seek V15 original historical per-game predictions or capture a qualifying prospective full slate under the registered protocol. No V11 scoring, frozen source, account data, tier, stake or wager changed.

## Run status — 2026-12-04 V15 historical-ledger candidate classification

**Priority 1 exact historical V15 ledger: still BLOCKED.** Two saved all-game CSVs and the October 24 executed-upgrade package were recovered and audited. They strengthen provenance for retrospective V15 research, but do not supply the original per-game as-of forecast ledger.

### Objective and hypothesis

Test whether the November 2 V15 all-game validation exports or October 24 executed-upgrade package contain the exact frozen historical V15 predictions needed for a matched Grand Salami comparison. The candidate hypothesis failed: the all-game probabilities are explicitly retrospective final-model replays, while the October 24 package contains a single current-season scoring snapshot and a short October 13–23 retrospective replay. Neither establishes historical point-in-time model releases and pregame feature/quote cutoffs for each 2022–25 game.

### Sources, population, version and cutoff

- Private `NHL_V15_UNDER65_ALL_6551_HISTORICAL_SCORES_20261102.csv`, SHA-256 `6e3542e28b2e576520816a6c6a28c84a69109541e12e29d40fe6025cb5ef08dd`.
- Private `NHL_V15_C5_C6_ALL_6551_GAME_VALIDATION_20261102.csv`, SHA-256 `3557da3a10136cbe8e55b49eb7b38a620b5ead28326b93be89042de8a1df0bab`, in `NHL_V15_C5_C6_CHRONOLOGICAL_VALIDATION_PACKAGE_20261102.zip`, SHA-256 `e08cc5b1a17090a91dfd255f88d0eda6e56e2a7bba64527e629f136655a54e87`. Its source report states that final frozen V15 historical predictions are **retrospective**, while C0/C4/C5/C6 use earlier-year training.
- Private `NHL_V15_EXECUTED_UPGRADE_2026_10_24.zip`, SHA-256 `8329a9efeb0eb5eeb705e416f3e688a56d9ac6236d01b877c48b355acede1fb2`. It embeds the V15 authority `NHL-MODEL-AUTHORITY-V15-2026-10-22`, Conditional Count V6 PoissonRegressor(alpha=10), trained through 2025; its README says the 2023–25 model-selection walk-forward was **not** rerun by that package. Its October 24 score uses results through October 23 (167 current-season finals) and a 12-game user-pasted board; it lacks a direct GS quote. Its 58-game October 13–23 replay is marked `RETROSPECTIVE_NEW_MODEL_NOT_ORIGINAL_PREBET_AUTHORITY` for pre-authority dates.
- Both November 2 CSVs have exactly 6,551 unique game IDs: 952 season-end 2021, 1,401 2022, 1,400 2023, 1,400 2024 and 1,398 2025. They preserve observed/hybrid/inferred market classifications, but their `V15_frozen_retro_mu` and `V15_frozen_retro_p_under65` fields do not contain per-game original forecast issue times, frozen historical release IDs, or original feature/quote capture cutoffs. The `chronological_mu` field is populated on 5,599 rows and represents a separate refit family. No retrospective row is admitted as an exact historical pregame V15 forecast solely from these exports.

### Method, comparison and quantitative result

Joined the two all-game CSVs one-to-one by game ID and compared the three common numeric prediction fields as saved strings. This is a provenance/identity audit, not a probability-performance comparison. The planned Grand Salami comparison baseline remains the market-sum Poisson control on future complete direct-price slates.

| Audit item | Result |
|---|---:|
| Unique IDs in each file and intersection | 6,551 / 6,551 / 6,551 |
| Exact matching retrospective V15 means | 6,551 / 6,551 |
| Exact matching retrospective V15 Under-6.5 probabilities | 6,551 / 6,551 |
| Exact matching chronological means | 6,551 / 6,551 (including blank pairs) |
| Rows with original per-game V15 issue time and feature/quote cutoff in these CSVs | 0 verified |
| Newly qualified exact historical V15 GS comparison slates | 0 |

The October 24 package's V15 authority reports a historical 3,898-game 2023–25 validation summary and an October 24 12-game score. Those aggregates and single-slate scores are **not** an original continuous historical forecast ledger. The archived November 2 C5 report's 1,576 comparable Under-6.5 quote rows have mixed observed/hybrid/inferred provenance and concern individual totals, not direct Grand Salami prices.

### Uncertainty, calibration, limitation and decision

Exact identity across duplicated columns supports file consistency, not historical as-of validity. No new calibration estimate or paired uncertainty interval was computed, because the purpose was artifact classification and no eligible GS forecast/quote cohort was recovered. Historical V15 performance figures in the source packages are retrospective or chronologically refitted individual-total analyses with different populations; they cannot be interpreted as prospective Grand Salami evidence. Keep `exact_frozen_historical_v15_forecast_ledger_available=false`, `prospective_timestamped_paired_gs_quotes_collected=false`, and operational-store readback false. No model, tier, stake, wager, account import or frozen V11 behavior changed.

### Next step

Search the original V15 scoring snapshots or release manifest for immutable per-game prediction records with model version, issuance time, feature cutoff, quote identity and golden replay. If unavailable, leave exact V15 out of the primary matched comparison and collect the first qualifying prospective full-slate capture under the registered protocol.

## Run status — 2026-12-04 V15 executed-upgrade member audit

**Priority 1 exact historical V15 ledger: BLOCKED.** The October 24 upgrade's embedded 2025 score file is a reconstructed holdout under an earlier fit, not original V15 predictions; its current-slate V15 files and October 13–23 replay have narrower scope.

### Objective, hypothesis and exact sources

Determine whether a member of the hash-pinned `NHL_V15_EXECUTED_UPGRADE_2026_10_24.zip` (SHA-256 `8329a9efeb0eb5eeb705e416f3e688a56d9ac6236d01b877c48b355acede1fb2`) closes the missing original historical V15 per-game ledger gate. Inspected its `CHECKSUMS_SHA256.txt`, README, acceptance JSON, and four candidate CSVs. The hypothesis that `Reproduction_Sources/NHL_2025_MODEL_SCORED.csv` held original V15 as-of predictions is rejected by its own status and fitting fields. This is a source classification audit; no model was executed.

### Population, inclusion/exclusion, version and cutoff

The embedded 2025 CSV SHA-256 is `33600abf5ee1ad387eb34e5d2fdb766f2057491c38eaf78d833fd822cfc12181`: 1,398 distinct season-end-2025 games. All 1,398 rows say `RECONSTRUCTED_HOLDOUT_2025`, `NONE: reconstructed research predictions`, fitted through 2023 and calibrated in 2024. Its result/feature columns do not turn it into V15 Conditional Count V6 issued-game predictions. Market status is 1,339 results-only, 47 partial and 12 complete; do not use this file for direct-quote GS evaluation.

The October 24 V15 Conditional Count V6 score file SHA-256 `8b216b8ac3528900c6d4d30b7d951bddf7935e7035ad6b1f9f57721933f6b967` has 24 side rows for 12 games, authority `NHL-MODEL-AUTHORITY-V15-2026-10-22`, and uses 167 current-season finals through October 23. Its paired feature audit SHA-256 `b34642569f7942c6dba37d74adb924e15d0db5d3499f8702242c8b05a00f49b0` has 12 game rows. The source explicitly says no October 24 direct GS line was supplied; user-pasted quote timestamps are not independently native captured. Thus this is a single-slate individual-total checkpoint only.

The October 13–23 replay SHA-256 `41968a3e421851dcf0453a262a3aeb5b245b3ed5fd27e4857e1d22efe1ec3600` has 116 side rows/58 games. Its pre-effective-date records are classified `RETROSPECTIVE_NEW_MODEL_NOT_ORIGINAL_PREBET_AUTHORITY`; none is substituted for the original issued historical ledger. The upgrade acceptance JSON itself marks 2023–25 walk-forward full rerun false and fully prospective 2026 calibration false.

### Method, quantitative result, uncertainty and decision

Compared member hashes to the archive manifest, inspected schemas and every status/fit field, and counted rows by status. This did not compare probabilities to outcomes; the eventual paired GS baseline remains market-sum Poisson with contemporaneous direct GS and constituent quotes.

| Candidate | Population | Original historical V15 gate |
|---|---:|---|
| Embedded 2025 reconstructed score file | 1,398 games; 1,398 reconstructed holdout statuses | **No**: prior fit/calibration and no V15 issued ledger |
| October 24 V15 side scores | 24 sides / 12 games | **No**: one current slate, no direct GS quote |
| October 13–23 V15 replay | 116 sides / 58 games | **No**: marked retrospective new-authority replay |

No confidence interval, calibration statistic, market ROI or EV edge is estimable from this identity audit. The 2025 file's as-of feature columns are useful reconstruction evidence but not proof of a frozen historical V15 score issued before each game. Keep the exact-V15 ledger and operational SQLite readback flags false. No frozen V11 scoring, model promotion, account data, stake or wager changed.

### Next step

Continue exact-name/member searches for a true historical V15 prediction issuance manifest or score archive with per-game issue time, release ID, feature cutoff, quote identity and replay parity. Independently capture the first qualifying prospective paired GS slate under the registered protocol.

## Run status — 2026-12-05 fixed recency sensitivity registration

**Priority 4 protocol subgate: REGISTERED; implementation and evaluation PENDING.** The [fixed prospective recency protocol](2026-12-05-nhl-grand-salami-recency-sensitivity.md) specifies one 730-day half-life integer-split challenger, original V14 850-regular-slate source cutoff 2025-04-17, unchanged integer-split and market-sum controls, same future paired direct-quote cohort, legal push settlement, date bootstrap and multiplicity-aware reporting. This is an assumption fixed before prospective outcomes, not an empirical result or preferred model. At registration: 0 prospective candidate scores, 0 paired Brier differences and 0 calibration rows. Existing historical tests have already been inspected and remain descriptive. The code is not implemented and no model, tier, Kelly, account data, wager or frozen V11 scoring changed. Exact historical V15 ledger and actual operational SQLite readback remain blocked. Next review a separate research-only implementation and obtain a qualifying pre-outcome paired slate.

## Run status — 2026-12-05 isolated recency candidate implementation

**Priority 4 implementation subgate: implemented and locally verified for source loading and probability invariants; prospective evaluation PENDING.** Added research-only `docs/research/reproduction/nhl_gs_recency_r1.py` and four synthetic tests, with remote byte-identical file readback. The module hash-checks the private original V14 daily-history CSV and fails closed on changed bytes, duplicate/future history, invalid lines or probability mass. It has no network, sportsbook, stake, production scorer or database path.

### Objective, sources, population and cutoff

Implement the pre-registered `GS_INTEGER_SPLIT_RECENCY_730D_R1` exactly enough to verify its legal integer-goal probability construction before any future outcome is used. The only real input read was `NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv`, whose SHA-256 matched `bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e`. Loader result: 850 eligible regular-season slates, January 13, 2021–April 17, 2025, and 227 excluded postseason dates. No 2026–27 date, bookmaker quote or account record was ingested. The frozen V14 source and V11 scoring were untouched.

### Method, baseline, quantitative verification and limits

The implementation uses the protocol's 730-day historical half-life, confidence weighting, integer split and N/(N+50)-style local mixture with recency-adjusted local date mass. Its comparison baselines remain unchanged integer split and market-sum Poisson on the future same-date paired cohort. Four synthetic unit tests passed: integer PMF/half-line zero push, recent-row weighting, whole-line push with temporal/duplicate rejection, and invalid-line rejection. The actual 850-row source produced normalized PMFs and normalized three-outcome probabilities on three **synthetic** target slate sizes (1, 7 and 14 games). These are construction checks, **not** forecast accuracy, calibration, price EV, uncertainty or prospective evidence. Prospective scored slates: 0; paired Brier comparisons: 0. No performance interval is available.

### Decision and next step

Mark code/source-invariant verification only. Do not mark the candidate validated or change an authority, tier, Kelly, stake or wager. Next obtain a qualifying pre-outcome paired direct-price slate, pin the candidate and controls to the slate manifest, then evaluate after official settlement under the registered protocol. Actual operational SQLite readback and exact historical V15 issued ledger remain blocked.

## Run status — 2026-12-05 October 27 frozen V15 snapshot recovery

**Priority 1 V15 evidence: ONE ORIGINAL PRE-GAME SNAPSHOT RECOVERED; continuous exact historical ledger still BLOCKED.** This package is an individual-game model-only snapshot, not a complete Grand Salami slate or direct-price cohort.

### Objective and hypothesis

Test whether the separate October 27 prospective freeze referenced by the settlement engine contains original, pregame V15 forecasts and whether it closes the broader historical V15 per-game ledger gate. The first hypothesis is supported for one date; the broader gate remains false.

### Sources, population, inclusion/exclusion and cutoff

- Private `NHL_PROSPECTIVE_FREEZE_2026_10_27_DAY0_V15_JOINT.zip` SHA-256 `1556d79fe14d9b2ab685f20d7265c3cd1ddddea736baaac35dafdc6939b8acda`.
- `freeze/FREEZE_MANIFEST.json` SHA-256 `d73129a56ba6670dd0437c9e171482b9cf6046bccc8957a8f92b6012b1f99805` records scoring at 2026-10-27 14:53:15 UTC, freezing at 16:18:20 UTC and earliest start at 23:00 UTC. The original V15 model SHA-256 is `88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff`; source quotes SHA-256 `c0a0d7c08d5b03fac1da41091fe0c4e3cd4cb664e8bb042380d4d0be5317d9c6`. The manifest explicitly calls original book and quote time **UNVERIFIED**.
- `freeze/FROZEN_140_MODEL_ONLY_CONTRACTS.json` SHA-256 `21a5f6e2b8068d6efbb7d845a3ac509ab3a45d7bd7ed532c6152c8f74b20be64` has 140 sides for 10 distinct official game IDs: 60 Day-0, 20 frozen V15 individual-total challenger, 60 V15 joint-score research. All rows have tier Pass and zero authorized stake. The 11th official game, BUF@SJS, was excluded because no contemporaneous quoted line was frozen. This is a deliberate partial quoted slate, not a full-league GS slate.
- `sources/ORIGINAL_SCORING_MANIFEST.json` SHA-256 `d99eeb94d43000def2f1e97745a5aa429e440dc3cd34e12fa3c147763792c5d2` records 10 games, 20 V15 scored sides, history digest `2ef4a58ab58a039f861ca48e754a8523fef08c04dbddf9385d8eb24510dd4136`, and no verified original book or quote time. The separate October 27 settlement-engine archive SHA-256 `1fac3c2814b6cd5604546bf05666b6d69ee27a04aee24616f9dfbda5e7780035` identifies this exact freeze as its required input and states that there were zero final games at packaging.

### Model, method, baseline and quantitative result

The frozen V15 rows are `NHL V15 Conditional Count`, model SHA above, for individual-game totals. This run verified archive/member hashes, manifest chronology, unique game IDs, model/market counts, and all-row tier/stake status. No scorer was rerun, and the issue-time evidence is the package's saved manifest rather than an independently observed external timestamp. The eventual GS probability baseline remains market-sum Poisson on a complete, verified direct-price slate; no GS price is present here.

| Evidence | Count or status |
|---|---:|
| Frozen quoted games / official slate games | 10 / 11 |
| Original frozen V15 OU sides | 20 |
| Other Day-0 / joint research sides | 60 / 60 |
| Authorized stakes / eligible complete GS slates | 0 / 0 |
| Verified original bookmaker capture times | 0 |

### Uncertainty, calibration, decision and next step

This is a source/chronology diagnostic, not a validated V15 Grand Salami proper-score or calibration test. Ten games on one partial date cannot establish historical distribution, between-date uncertainty, prospective GS performance, direct-price EV or ROI. The manifest's pregame timestamps support a **single saved V15 forecast checkpoint**, but its unverified quote time and missing 11th game bar paired GS cohort admission. Keep `exact_frozen_historical_v15_forecast_ledger_available=false` and `prospective_timestamped_paired_gs_quotes_collected=false`; do not infer actual-store synchronization. Next seek additional original pregame V15 snapshots with complete date/feature/quote evidence, and separately collect a fully paired future GS slate. No frozen V11 scoring, model, tier, Kelly, account data or wager changed.

## Run status — 2026-12-05 October 25 V15 candidate and private-store title check

**Priority 1 exact historical V15 ledger: BLOCKED. Priority 0 operational-store readback: BLOCKED.** This run classified a separately saved October 25 market export and checked saved-file titles for an NHL modeldata store; neither gate was marked complete.

### Objective and hypothesis

Test whether `NHL_V15_2026_10_25_ALL_30_MARKETS.csv` provides the missing issued V15 forecast rows for a second current-season date, and whether an accessible saved-file title identifies the actual shared NHL `gambling/modeldata` SQLite. The CSV does not contain V15 probabilities, and the title search did not identify that operational store. This is a scoped discovery result, not proof that the store or estimator does not exist elsewhere.

### Sources, population, version and cutoff

The October 25 CSV SHA-256 is `a073657de7633f750a621d4cc6fc3fe19f7b914ce903f071f9686a8dc369750a`. It has 30 market-side rows for five games: 10 moneyline, 10 puck-line and 10 individual-total sides. The totals model label is `NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22`; all ten totals rows have blank Model P, Model EV, Full Kelly and Adjusted Kelly and status `V15_FITTED_POISSON_ESTIMATOR_NOT_RECOVERED`. All 30 rows have zero authorized stake. Source provenance says `USER_SUPPLIED_QUOTES_OCT25_UNTIMESTAMPED`; no original bookmaker capture time, feature cutoff or GS direct price is present.

A current title-only saved-file search for `modeldata` returned one NCAABB transfer ZIP, not the actual shared NHL SQLite. This search does not inspect the user's local private path or prove operational absence. No import or independent readback was attempted. The October 27 single-date V15 freeze remains the separately verified, incomplete quoted-slate checkpoint.

### Method, comparison, quantitative result and limits

Parsed all CSV rows and counted markets, model/status fields and populated probability fields. A source-title search tested accessible saved-file metadata. No probability model was executed; the eventual direct GS comparison baseline remains market-sum Poisson on a complete paired cohort.

| Candidate evidence | Count | Gate result |
|---|---:|---|
| October 25 total sides labeled V15 authority | 10 | 0 populated Model P; no issued forecast recovered |
| October 25 complete market-side rows | 30 | Quote time unverified; no GS direct quote |
| NHL operational modeldata SQLite title hits | 0 | No receipt or independent readback |
| Newly eligible GS paired slates | 0 | No change |

No calibration, Brier difference, uncertainty interval, EV, ROI or sizing inference is available from blank model fields. The title-only store search is limited to accessible saved-file names. Keep exact historical V15 ledger, prospective paired quotes and operational-store synchronization flags false.

### Next step and boundaries

Find an actual issued V15 score archive with model and input digests, issue time, feature cutoff, event joins and replay parity; locate the approved private operational SQLite path and produce an actual staged-import receipt plus independent readback before changing that gate. Continue the separate prospective full-slate capture protocol. No frozen V11 scoring, model authority, tier, account data, stake or wager changed.

## Run status — 2026-12-05 V15 Under-6.5 package ledger audit

**Priority 1 exact historical issued V15 ledger: still BLOCKED.** The November 2 validation package contains extensive model-health and wager-attribution diagnostics, but its historical V15 rows are explicitly postfit retrospective replay.

### Objective and hypothesis

Determine whether `NHL_V15_UNDER65_VALIDATION_PACKAGE_20261102.zip` includes an original row-level V15 issuance ledger rather than only the known retrospective all-game scores. The package manifest rejects that hypothesis: it identifies frozen historical replay as **not out of sample** and chronological Poisson challengers as separately refitted on prior seasons.

### Exact sources, population, inclusion/exclusion and cutoff

The private package SHA-256 is `bc4babb246a29715424307e430f56b2d672748582cd507aa289e8b667b013f08`. Its all-game CSV has 6,551 rows and the same `V15_frozen_retro_mu` and `V15_frozen_retro_p_under65` fields already classified in the prior audit; no per-game original issue timestamp, release ID and quote/feature cutoff is supplied. The package has a 1,981-row historical tier replay of Under 6.5 candidates, but those rows retain the same retro fields and mixed market provenance. It also has 45 actual wager rows; those are account evidence and were inventoried by schema/count only, not imported, analyzed for cash P&L or treated as original forecasts. The candidate validation population is individual-game Under 6.5, not complete Grand Salami slates. The frozen V15 family is Conditional Count V6; separate C0/C4 chronological Poisson fits have prior-season cutoffs, while retrospective final-model V15 scores do not acquire original issuance time from the refit design.

### Method, comparison and quantitative result

Read archive member names, counts and headers plus the validation manifest and decision description. No scorer or wagering analysis was run. The planned GS comparison baseline remains market-sum Poisson on identical complete direct-price slates.

| Package member class | Rows | Exact issued historical V15 ledger? |
|---|---:|---|
| All-game historical score export | 6,551 | No; frozen-model retrospective replay |
| Under-6.5 historical tier replay | 1,981 | No; uses retrospective V15 fields |
| Chronological challenger summary | 28 aggregate rows | No per-game original V15 issuance |
| Actual-wager candidate file | 45 | Account rows, excluded from modeldata/GS cohort |

### Uncertainty, decision and next step

This is an evidence-classification audit, not a fresh proper-score, calibration, EV, ROI or portfolio comparison. The package's date-bootstrap and historical tier figures belong to an earlier individual-total study with inspected outcomes and mixed observed/inferred prices; they do not provide new prospective GS uncertainty. Keep the exact historical V15 issuance and actual operational SQLite readback gates false. Next seek immutable original V15 score manifests outside these postfit validation packages; collect a complete, timestamped prospective direct-GS/constituent slate under the registered protocol. No frozen V11 scoring, source model, tier, account data, stake or wager changed.


## Run status — 2026-12-05 rolling archive V15 issuance audit

**Priority 1 exact issued historical V15 ledger: still BLOCKED.** A private rolling-scoring archive contains three indexed November 6 frozen-morning V15 Under 6.5 probabilities, but not the referenced original source file, scorer execution timestamps, or the original feature-vector record needed for an exact historical issuance ledger.

### Objective and hypothesis

Test whether the archived rolling quote/score export supplies original V15 per-game issuances with independently verifiable provenance. The limited hypothesis that three saved probabilities exist is supported; the full ledger and original issuance/parity hypothesis is not.

### Sources, population, model and cutoff

Private `GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` SHA-256 `d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf` contains 2,111 members, including `exports/model_scores.csv` and quote/batch exports. Only NHL model-score rows were inspected; account/wager and other-sport rows were not imported or analyzed. Of 558 NHL model-score rows, three `NHL_V15_FROZEN_MORNING` Under 6.5 rows have probabilities and 92 rows labeled `NHL V15 Conditional Count` have blank probabilities. The three saved probabilities are 0.5820, 0.5934 and 0.5545, with `model_probability_asof_utc=2026-11-06T13:38:00Z` and quote capture `2026-11-06T21:57:04.862622Z`. Their `scored_at_utc` is empty and provenance says `NOT_RECORDED`. The indexed source file is `outputs/five_sport_20261106/NHL_V15_DAY0_RESEARCH_20261106.csv` with a declared SHA-256 `c19d520f18c6db5cd3950a4130c69871c92ed493c1e6353408714edfb068b05f`, but that member is absent, so its digest was not independently read back. The source label does not supply a precise frozen release ID or original feature vector. These are individual totals, not complete Grand Salami slates.

A separate November 19 V15 research package SHA-256 `2ef0676a730092d2841752040a63581fce8cab1f49139b6b54b8ec5cc7f85e2b` explicitly labels its 12-game/24-side November 19 scores as **replay** of the October 22 Conditional Count V6 artifact. Its three-game November 6 parity comparison differs from the saved V15 Under probabilities by 0.20–0.94 percentage points. It reports a reconstructed 346-game current-season history, of which 144 later results were manually transcribed and not independently game-by-game certified. No replay row is substituted for a historical issuance.

### Method, baseline and result

Hash and inventory the archives; filter the rolling export by NHL and model label; inspect probability, as-of, score-time and source fields; compare provenance with the November 19 package manifest and parity table. This is source classification, not a fresh model score or market comparison. The future GS model baseline remains market-sum Poisson on eligible paired slates.

| Evidence class | Rows | Nonblank V15 probability | Exact issuance status |
|---|---:|---:|---|
| Nov 6 frozen-morning indexed rows | 3 | 3 | Original source bytes and score time absent |
| Other rolling rows labeled V15 | 92 | 0 | Unscored placeholders |
| Nov 19 frozen-artifact replay | 24 sides / 12 games | 24 | Reconstructed research replay; Nov 6 parity failed |

### Uncertainty, decision impact and next step

The three rows do not estimate calibration, season transfer or GS performance. The November 19 comparison is descriptive and uses a pasted, unverified price snapshot; its parity failure prevents certifying reconstructed score-time features. Keep `exact_frozen_historical_v15_forecast_ledger_available=false`, prospective paired GS coverage at zero and operational modeldata readback false. Seek the byte-verifiable original November 6 source CSV and feature/cutoff manifest, then reconcile the three archived probabilities before expanding the historical ledger. No frozen V11 scoring, model authority, account data, tier, stake or wager changed.


## Run status — 2026-12-05 original V15 source and direct-quote follow-up

**Priorities 1–2: still BLOCKED.** A targeted follow-up tested whether the rolling archive's declared November 6 V15 source CSV or a direct Grand Salami quote could close either gate. Neither was found in the inspected sources.

### Objective, sources, population and cutoff

Search for `NHL_V15_DAY0_RESEARCH_20261106.csv` and a direct GS quote. The SHA-256-verified rolling archive is `d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf`. Inspect its 2,111 member names, the NHL-only rows of `exports/market_quotes.csv`, Library title/content search for the source name and batch ID, and GitHub default-branch code search for the exact source filename. The Library content search returned unrelated broad matches; it is not proof that no private copy exists. No account rows or wager records were imported or analyzed. The V15 source is the November 6 frozen-morning individual-total scorer with a claimed 13:38 UTC probability as-of; the original scoring execution time, exact feature vector and immutable source bytes remain unavailable. The quote export spans saved archival NHL batches, not a newly certified prospective GS collection window.

### Method, baseline and quantitative result

Filter `exports/market_quotes.csv` to `sport=NHL`, then count market labels and search their market/side text for Grand Salami terms. The same-book direct-GS/constituent comparison remains the registered baseline and requires a complete, independently timestamped eligible slate. This follow-up did not score models or settle bets.

| Archive check | Count | Gate impact |
|---|---:|---|
| NHL market-quote rows | 360 | 120 moneyline, 120 spread, 120 individual game total |
| Direct Grand Salami market rows | 0 | No paired direct-GS cohort from this export |
| Exact declared Nov 6 source CSV members | 0 | Three indexed V15 values still lack source-byte readback |

Of the 360 NHL quote rows, 354 have `OFFERED_PREGAME` and six `SPECIAL_NON_GAME` statuses. Those labels are archive metadata, not independent quote-timestamp certification. No new calibration, Brier/log loss, EV, ROI or uncertainty estimate follows from this inventory. Keep exact issued historical V15 ledger, qualifying paired GS slate and operational SQLite readback gates false. Next obtain the original November 6 score CSV and feature manifest from an approved private source, or a complete same-book prospective direct-GS/constituent slate. The Oct 25 original spread scoring checkpoint remains recovered within its prior quote-time limits. No model, V11 scoring, account data, tier, stake or wager changed.

## December 18, 2026 CT | P2 workbook schedule audit

[Opening plan and dated checkpoints](2026-12-18-nhl-gs-night.md). Reproduced 78 descriptive dates. Of 29 repeated dates, 23 have exactly one matching block but only seven of those agree across all stored totals. Keep duplicates excluded. No verified direct-price additions, operational readback or new V15 ledger. See the source index for hashes.

## December 18, 23:00 CT | P2.4–P2.7

[Workbook and chronology checkpoint](2026-12-18-nhl-gs-night.md). Seven dates covering 51 games survive stricter duplicate checks for sensitivity only. Keep the 78-date baseline and all pricing gates unchanged. Eighty-five dates yield a descriptive manual minus sum MAE difference of −0.018 with a nominal weekly interval spanning zero.

## December 19, 00:00 CT | December 18 night

[Midnight checkpoint](2026-12-18-nhl-gs-night.md). Thirty-two V15 game snapshots (21 distinct games) and six GS total sides reproduced. No new verified prospective pairs. On ten integer totals the mean Day-0 push probability was 9.14% vs 16.95% Week 8 and 15.65% V15. Audit the push calculation before interpreting calibration. October 29 posterior shadow source and outputs are linked to the frozen research ledger, but approval, optimizer identity and independent validation remain unresolved.

## December 19, 01:00 CT | December 18 night, A3.7 / P3

[Push mechanism and threshold audit](2026-12-18-nhl-gs-night.md). Day-0 fits mixed-line segment rates for 5 and 7 then applies them only to integers. Six of 144 season-forward integer forecasts differed, insufficient to authorize a replacement. All 198 archived totals-side refund arithmetic checks passed. The V15 aggregate uses summed means. Replacing the recorded aggregate threshold with a constituent sum changes whether a tie is possible on 30/78 dates. Preserve the primary cohort and all release gates. Next assess partial pooling for sparse integer lines on separate chronological evidence.

## December 19, 03:00 CT | December 18 night, P3 and P4

[Hourly evidence](2026-12-18-nhl-gs-night.md) and [paired scores](../reproduction/nhl-gs-2026-12-18/fixed_threshold.json). The 02:00 comparison found nine settlement changes on 78 dates when the proxy replaced the recorded line. At 03:00 we held the recorded line fixed after ten warmup dates. Applying the A2 adjustment to the Poisson mean raised Brier by 0.002519 and log loss by 0.002476 on 68 dates. Both week intervals cross zero. Keep the control and require verified direct quotes. All 1,205 subsequent V13 regular games fail observed-line eligibility. Audit extension workbook row provenance separately. P0 and P1 remain open. No prospective additions, price inference or release change.

## December 19, 05:00 CST | December 18 night, P2–P5

[Workbook and sensitivity checkpoint](2026-12-18-nhl-gs-night.md) and [results](../reproduction/nhl-gs-2026-12-18/extension_blocks.json). Three of 55 complete extension dates have conflicting schedule-valid sums. Using the alternate November 20 sum or excluding that date leaves both adjusted-minus-control loss differences positive with intervals spanning zero. No new eligible dates. Retain research only. P0/P1 remain blocked. Next assess season influence on locked predictions if original evidence remains absent.


## Run status — December 19, 2026 at 23:00 CST

**Priority 2 archived-capture audit: complete for December 11–13; primary cohort remains empty.** Four saved run versions were hash-verified. Latest per date covers 3 dates and 21 games with 6 direct GS-total sides and 42 constituent-total sides. All runs began pregame and use strictly prior history, but 0 direct and 0 constituent original quote timestamps are present, official coverage is uncertified, stable official IDs are absent, direct quotes are unauthenticated and the settlement rule is not recorded. Zero dates satisfy the same-book five-minute primary protocol. The inclusive 300-second boundary passed four unit tests and rejects missing, stale and at-puck captures. No outcome metric or model comparison was computed.

The operational SQLite gate and exact original issued V15 ledger remain blocked. The original spread checkpoint retains its documented quote-timing limitation. Next use the registered descriptive fallback to reconcile the three archived GS lines against pinned official results, latest version per date only. Preserve zero prospective admissions and all frozen authorities.

## Run status — December 20, 2026 at 03:00 CST

**P2 corrected; P3/P4 descriptive fallback complete; no gate passed.** The five-minute readiness flag now controls eligibility and malformed, naive, missing, stale, or at-puck times fail closed. The archive inventory expands to four latest dates and 30 games but remains 0/4 eligible with zero prospective additions.

On the registered Dec 11–13 fallback (3 dates, 21 games), V15-minus-market-sum is -0.004382 Brier and -0.004223 log loss; paired date-bootstrap intervals are [-0.063327,+0.039253] and [-0.063579,+0.039872]. V15 is lower on 1/3 dates and the Brier sign reverses when Dec 13 is omitted. Adding Dec 19 (4 dates, 30 games) changes the differences to -0.016083 and -0.016673, but both intervals still include zero. This is retrospective descriptive evidence only.

The Oct 25 spread checkpoint's exact artifact/ledger provenance is recovered, but its pregame price timing and settlement coverage remain unverified and the ledger is still PENDING. P0 operational receipt/readback and the exact issued V15 ledger remain blocked. Preserve all releases, V11 scoring, accounts, tiers, sizing, wagering and operational behavior. Next priority: a complete eligible same-book capture; then independent Oct 25 verification and P0/P1 evidence recovery.

## December 20, 05:00 CST | December 19 night | P1

[October 25 spread chronology and official outcome reconciliation](2026-12-19-nhl-gs-night.md) matches all five frozen games (14 away, 17 home). Source and tracker saved before scheduled play. Zero of five book coverage flags verified. Keep settlement PENDING and quote timing open. No new prospective rows. P0 and exact V15 blocked. Next require original book receipt or test P2 manifest completeness independently.


## Standing user-facing reporting standard

Apply this standard across Sports-Betting modeling, evaluation, attribution, calibration, validation, segment, portfolio and sizing reports. For every blocked or failed step specify the attempt, precise failure, missing evidence, what would unblock it and what remains unchanged. Separate new results from prior work and report remote readback and CI independently. Preserve job-specific ownership and carry-forward.

At every run, including blocked, failed and unchanged runs, present the substantive analysis in the run report. Include the objective and hypothesis; exact sources, hashes, date range, population, sample sizes, coverage and inclusion/exclusion; model/release identity, feature cutoff, quote timing and provenance; method, assumptions and baseline; quantitative findings and useful comparisons; uncertainty, calibration, limitations and missing evidence; evidence class and decision impact; changes, tests and commit/PR links; and the full current plan, blockers and next task. Mark unavailable metrics explicitly. Distinguish descriptive, retrospective, synthetic, out-of-sample, prospective and actual cash evidence. Never invent a result or expose private wagering/account data.


## December 20, 22:00 CST | December 20 night | P2

[Opening plan and checkpoint](2026-12-20-nhl-gs-night.md). The December 20 artifact was preserved 14,674 seconds before its first represented start and contains 8 games, 144 model-side rows and 112 supported probability rows. It fails the prospective paired protocol because the official schedule has 9 games, the export has 0 direct GS sides, 0 original quote timestamps, 0 stable numeric official IDs and no direct-GS settlement contract. Zero dates were admitted and no outcome metric was computed. Two synthetic audit tests pass. Account and row-level private fields were excluded. P0, P1, P3, P4 and every release boundary remain unchanged.

## December 21, 04:00 CST | December 20 night | P1

[October 25 sensitivity](2026-12-20-nhl-gs-night.md) found zero reversals in five single omissions at fixed Home +2.5. Three of 31 nonempty subsets reverse the full-slate classification. No book rules or eligible prices inferred. Settlement remains PENDING. [Result and input hashes](../results/2026-12-21-nhl-gs-coverage.json).

## December 21, 05:00 CST | December 20 night | P2

[Prospective manifest gate](../decisions/2026-12-21-nhl-gs-protocol-manifest-gate.md): one complete three-game synthetic control passed; 12/12 corrupted manifests failed closed and retained every expected identity, coverage, book, rule, chronology or feature-cutoff blocker. Zero real prices, outcomes or prospective dates were added. The real cohort remains empty, P0/P1 stay blocked, and no model, V11 scoring, tier, Kelly, wager, account or operational behavior changed. Next require an authenticated complete paired capture or new original P1 evidence.

## December 21, 06:00 CST | December 20 night | P2/P5 close

[Overnight close](../decisions/2026-12-21-nhl-gs-overnight-close.md): the latest archived run on each of four dates covers 30 games. Structural controls are present on 4/4 dates, but each of eight registered primary provenance/chronology gates passes 0/4 dates. The prospective cohort remains empty. Four tests pass; no scoring or price metric was computed. P0 blocked; P1 partial and blocked on exact ledger/original receipt; P2 controls advanced but real evidence absent; P3 descriptive only; P4 unstable; P5 ineligible. Preserve all frozen releases and operational behavior. Next require a complete authenticated paired capture or immutable new P1 evidence.

## December 21 manual slate review

[Five-game audit](../decisions/2026-12-21-nhl-gs-slate-audit.md) records complete membership and the supplied rule. Primary evaluation remains empty because the paired original quote evidence is missing. Keep this sample separate from game-level analysis. The next aggregate work belongs on PR #94.

## December 21, 23:00 CST | A1/A2 • P2/P5

[December 21 night](2026-12-21-nhl-gs-night.md) and [schedule sensitivity](../decisions/2026-12-21-nhl-gs-slate-boundary.md). Requiring the independent official schedule removed all incomplete synthetic passes. Preserve the scheduled cutoff and the December 21 exclusion. No new paired dates or P1 receipts.

### 23:00 CST same-slot addendum • P2/P5

[Start-time sensitivity](../decisions/2026-12-21-nhl-gs-start-offset.md) and [result](../results/2026-12-21-nhl-gs-start-offset.json). With all five IDs held fixed, substituting the reported start minute for the scheduled start admitted 480 late synthetic timestamps in each order. The scheduled cutoff remains exclusive. Zero new eligible dates. Review new authenticated slate receipts, original October 25 terms or the exact V15 issue ledger. If none arrive, test pair-level timestamps against distinct side times for stale and late quotes.

The standing user-facing reporting standard above also applies to every overnight iteration, including segment and tier validation and portfolio and Kelly research. Give the analysis directly in the report, distinguish evidence classes and include the job key, verified head and exact next task on blocked runs.
