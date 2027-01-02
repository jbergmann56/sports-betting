# Plan B — NCAAFB Statistical Model Research and Calibration

Recorded: November 29, 2026 (America/Chicago). Source: user-supplied standalone Plan B.

This is a separate, non-blocking research workstream. Daily betsheet development remains the operational priority. These statuses record the user's supplied baseline, not a claim that pending experiments have been executed or a model has been approved.

## Scope and authority

GitHub versions the research plan, decisions, code and safe fixtures. Continue using the existing `gambling/modeldata` store for model inputs and research evidence as that workstream is integrated; do not create a separate NCAAFB database or competing release registry. Its development branch is `feature/core-model-data-sqlite`; presence on that branch does not imply a merge to `main`.

The working SQLite database stays on local disk, with consistent backups to OneDrive. Never run it from a synced folder. Every import reports files found, new objects, duplicates skipped, conflicts, missing dependencies and checksum results. Account transactions, wagers and realized cash P&L belong in the separate accounts SQLite. Importing research evidence never promotes a model.

Keep frozen champion releases, original tiers and pre-bet authorizations unchanged. Research results do not automatically modify the daily betsheet's authoritative models.

## B1. Seasonal and postseason segmentation

Determine whether these game populations require independent models, adjustments or shared parameters.

| Priority | Research task | Status |
|---:|---|---|
| 1 | Conference championship model evaluation | Partial |
| 2 | Bowl game segmentation | Partial — archived workbook coverage checked; postseason week-code meaning, quote timing and complete outcomes remain unresolved |
| 3 | College Football Playoff segmentation | Partial — 10 candidate playoff games located in archived rows across three seasons; only 2 have archived scores, and probability-release/quote timestamps are unverified |
| 4 | Neutral-site performance effects | Partial — archive schema has no venue/neutral field; official locations classify only small known cohorts, so population-level estimation remains blocked |
| 5 | Early-season versus established-season performance | Partial |
| 6 | FBS versus FCS segmentation review | Partial |

The [bowl source audit](BOWL_SEGMENTATION_SOURCE_AUDIT_20261204.md) found archived season/team/line/outcome fields for 2018, 2020–2022, 2024 and partial 2025. Special week codes 90–92 are not defined in the workbook, quote capture times are not reliable, and 2024–2025 results are incomplete; no postseason calibration or performance claim is supported yet.

The [CFP source audit](CFP_SEGMENTATION_SOURCE_AUDIT_20261204.md) cross-matched official CFP schedules to the archived workbook: all 3 games in 2021–22, all 3 in 2022–23, and 4 of 11 games (first round only) in 2024–25. Only 2/10 candidate rows have archived scores; the remaining finals can be independently verified, but stored probabilities lack a frozen release identity and the workbook's game date/time does not establish quote capture time. No CFP calibration or season adjustment is claimed.

The [neutral-site source audit](NEUTRAL_SITE_SOURCE_AUDIT_20261204.md) shows the broad historical workbook has 52 columns but no venue, stadium, location or neutral indicator. The supplied 2023 championship snapshot labels six of ten candidates neutral, and official CFP pages provide locations for known playoff games, but these are selected cohorts without timestamped quotes or full model-release provenance. No neutral-site adjustment was estimated or promoted.

The [early-season source audit](EARLY_SEASON_ESTABLISHED_SOURCE_AUDIT_20261204.md) finds 841 archived games in weeks 1–4 and 2,245 in weeks 5–12, but no complete slope pair in the early group (0/841). SRS is present for 838/841 early games, while the derived estimate-percent field is present for 600/841. The archive therefore supports a coverage warning and possible separate feature policy, not a calibrated early-season adjustment.

The [FBS/FCS source audit](FBS_FCS_SOURCE_AUDIT_20261204.md) finds 3,229 archived game tuples and 238 raw team labels, including many recognizable FCS opponents, but no division field, stable team ID or canonical name mapping. A defensible FBS/FCS comparison therefore remains blocked until an as-of classification map is attached to exact game IDs.

## B2. Spread model research

| Research task | Status |
|---|---|
| Champion vs. Challenger vs. Shadow V3 comparison | Partial |
| Continuous probability calibration | Partial |
| Partial-pooling optimization | Partial |
| Key-number probability modeling | Partial |
| SRS slope feature evaluation | Partial |
| Spread-dependent performance segmentation | Partial — fixed61 diagnostics and 111-game two-week paired review completed; independent multiweek validation remains open |
| Model-specific tier optimization | Pending |

The [Nov. 17 Week 12 paired spread check](WEEK12_PAIRED_SPREAD_CHECK_20261203.md) exactly reproduces its saved Champion/Challenger snapshot and scores two pregame-stamped qualifying spreads. A separate Nov. 26–30 replay supplies Shadow V3 probabilities for 63/67 spreads and permits an exploratory Challenger 1 equation extension; quote timestamps are unknown, and neither analysis is a verified prospective evaluation. The model comparisons remain Partial.

## B3. Moneyline model research

| Research task | Status |
|---|---|
| Existing Week 8+ model evaluation | Partial |
| SRS-implied win probability calibration | Partial |
| Favorite versus underdog segmentation | Partial — fixed61 role/price support and descriptive band reliability/losses audited; independent subgroup validation remains open |
| Odds-range optimization | Pending |
| Spread and moneyline probability coherence | Pending |
| Model-specific tier optimization | Pending |

## B4. Totals model research

| Research task | Status |
|---|---|
| Existing PFPA model evaluation | Partial |
| Offensive and defensive feature evaluation | Partial — fixed prior PF/PA formula,component-storage gaps and release domain audited;independent feature effects remain open |
| Over versus under segmentation | Pending |
| Projected total calibration | Pending |
| Totals-line range segmentation | Pending |
| Model-specific tier optimization | Pending |

## B5. Statistical validation

| Research task | Status |
|---|---|
| Historical backtesting | Partial |
| Walk-forward validation | Partial |
| Out-of-sample probability calibration | Partial |
| Brier score and log-loss evaluation | Partial |
| Calibration slope and intercept | Partial — original26-game diagnostic offset/slope fits, nominal likelihood intervals and deletion sensitivities complete; broader independent validation/uncertainty remain open |
| Sample-size and uncertainty analysis | Partial — paired game-bootstrap intervals added for 111 Shadow games across Weeks 12 and 13; all 61 finals now primary-source verified; historical chronology and multiweek uncertainty remain open, and multiweek dependence/parameter uncertainty remain open |
| Segment stability across seasons | Partial — original41 Moderate/Strong season cells, nominal binomial uncertainty and deletion sensitivities audited; broader independent stability remains open |
| Prospective paper performance | Partial |
| SP+ benchmark comparison | Partial — fixed61 margin and rounded ML diagnostics complete; paired loss intervals include zero and independent chronology remains unverified |
| Historical ROI and P&L evaluation | Partial |

The [Week 12 paired spread check](WEEK12_PAIRED_SPREAD_CHECK_20261203.md) adds two prospectively timestamped spread outcomes, with no actual cash P&L inferred. It is a small incremental sample, not completion of B5.

The [Week 12 moneyline uplift check](WEEK12_ML_UPLIFT_CHECK_20261203.md) scores seven selected underdog probabilities against the no-vig anchor. The uplift is slightly worse on both scores in this one-week selected cohort; the finding is descriptive, and B3/B5 calibration work remains partial.

## B6. Portfolio and sizing research

This covers new methodology rather than recovery of the original optimizer.

| Research task | Status |
|---|---|
| Adjusted Kelly methodology evaluation | Pending |
| Joint portfolio optimization | Pending |
| Correlated contract exposure | Pending |
| Probability uncertainty adjustments | Pending |
| Sizing sensitivity and drawdown analysis | Pending |

## B7. Model promotion and release

Any new model must undergo independent validation, comparison against the frozen Champion, prospective evaluation, documented promotion criteria and explicit approval before becoming operational authority.

Follow [the research-to-development protocol](../../handoff/RESEARCH_TO_DEVELOPMENT.md). A merged engineering change and a model-authorization decision remain separate acts.


## B8. Comprehensive probability models and separate betting eligibility

The user-added research workstream prioritizes broad probability estimates separately from selective bet eligibility. This outranks betsheet-column additions and routine software regression work. Its initial read-only assessment is in the [probability/eligibility audit](PROBABILITY_ELIGIBILITY_AUDIT_20261203.md). The [model release/source mapping audit](MODEL_RELEASE_SOURCE_MAPPING_20261204.md) now identifies Champion V2, provisionally maps Challenger 1 to `FROZEN-CONTINUOUS-v1-20261023`, confirms no distinct Challenger 2 release ID, and identifies Shadow V3's recovery manifest. The [artifact recovery and replay](SHADOW_V3_ARTIFACT_RECOVERY_20261204.md) subsequently recovered all four referenced files with matching hashes and reproduced all 61 frozen game probabilities exactly; historical chronology and outcome validation remain open. The Week 12 cohort had 66 games and 198 market summary rows, but probability estimates appeared for only 2 spreads, 7 moneylines, and 2 totals. Existing model estimates are gated by selective strategy rules, so missing probabilities are unsupported/unscored, not losing bets or 0.5 estimates. No model was modified.

| Priority | Research task | Status |
|---:|---|---|
| 1 | Separate probability estimation from betting eligibility | Partial — fixed Week12 spread and shared ML/totals projections implemented and tested; broader historical backfill and unconditional model coverage remain open |
| 2 | Evaluate extending Challenger 1 across the full spread population | Partial — in the 67-game replay, only 1 game meets the frozen higher-slope-underdog/|Z| gate; 62 games are outside the gate; 61 are decisive and the extension scores worse than a 50% baseline, exploratory only |
| 3 | Evaluate extending Challenger 2 across the full spread population | Partial — no distinct Challenger 2 release ID is identified in the checked-in authority/scorer; Champion V2 remains the Champion and is not relabeled |
| 4 | Evaluate Shadow V3 as a comprehensive spread model | Partial — all four original Week 12 artifacts recovered and hash-verified; exact numerical replay passed for 61/61 games (122 spread sides); the [outcome comparison](SHADOW_V3_OUTCOME_COMPARISON_20261204.md) adds provisional 61-game metrics and game-bootstrap intervals (both include zero gain); all 61 finals primary-verified; zero source-score conflicts; all 10 positive selections verified. Feature chronology and broader validation remain open |
| 5 | Recover or develop comprehensive moneyline probability models | Partial — the Week 13 replay has one shared W8+ ML probability across 67 games; no distinct ML challenger or full-population probability model |
| 6 | Recover or develop comprehensive totals probability models | Partial — the replay has no unconditional P(win/push/loss); one Under row shows the old 54/99 decisive research value without push calibration |
| 7 | Retain existing selective strategies as distinct eligibility rules | Partial — preserve them as separate policy outputs while general estimates are researched |
| 8 | Compare all models on identical out-of-sample game populations | Partial — [same-side comparison](SHADOW_V3_OUTCOME_COMPARISON_20261204.md) now includes Shadow, market, Challenger and stored Champion probabilities on two primary-verified games; Champion tiers remain Pass. Full supported common-population comparison, historical chronology and broader supported common-population coverage remain open; all 61 finals primary-verified |

See the [NCAAFB research probability output contract](PROBABILITY_OUTPUT_CONTRACT.md). Probability outputs must be recorded for every supported market side, independently from eligibility; if a model lacks support, record a precise unsupported status. Keep `P(win)`, `P(push)`, and `P(loss)` separate where estimable. Keep model identity, data cutoff, quote line, source provenance, EV/price gate, tier, and authorization distinct. Never expand a selective rule by removing its gate and calling the resulting extrapolation a general probability model.

The [Shadow outcome comparison](SHADOW_V3_OUTCOME_COMPARISON_20261204.md) matches all 61 recovered games to two concordant secondary result tables with zero score conflicts. Shadow's exploratory log loss is 0.869344 versus market 0.876835; paired gain 0.007491, bootstrap 95% interval [-0.000786, 0.015329]. Ten positive Shadow sides went 7–3. Only two finals were independently checked against official school box scores; their same-side comparison favors the market baseline. No model change is supported by this small cohort.

## First research step: conference championships

Start B1 priority 1 with a reproducible population and source-coverage audit. Identify conference championships separately from ordinary regular-season, bowl and CFP games, and retain neutral-site status as a separate feature. Freeze the game IDs, season coverage, available pregame feature cutoffs and exact historical quote coverage before comparing model results.

The initial 2023 snapshot inventory is recorded in [the B1 coverage audit](CHAMPIONSHIP_COVERAGE_20261129.md). The supplied schedule contains 10 FBS conference championship candidates (6 neutral, 4 nonneutral), each tagged regular season/week 14. Numeric spread and total values are present for all 10 in the supplied line table, but exact bookmaker-side prices and quote timestamps are absent, and complete as-of feature bundles are not verified. The local archive and sampled Drive NCAAFB game tables both lack 2023 rows; see the [archive coverage check](AUTHORITATIVE_ARCHIVE_COVERAGE_20261203.md) and the Drive inventory supplement in the [B1 coverage audit](CHAMPIONSHIP_COVERAGE_20261129.md). Thus the population inventory is partial and the Champion/Challenger/Shadow comparison remains blocked; no model result or performance conclusion is claimed.

The first comparison evaluates the frozen Champion, Challenger and Shadow V3 on the same supported contracts, preserving missing-input and unsupported-population rows. The research question is whether an unchanged shared model, a documented adjustment or a separate model is supported. No choice is assumed in advance.

Use chronological development/holdout separation and paired uncertainty analysis. Record sample size, season stability, probability calibration and benchmark comparisons. Existing subset Brier/log-loss calculations do not complete the broader B5 evaluation. Do not count refreshed quotes, opposite sides or alternative models as additional independent games.

Report monetary performance as actual cash winnings/losses when reconciled ticket evidence exists. Do not substitute bet-unit returns for actual P&L. Any hypothetical cash scenario must name its stake assumption and remain separate from actual results. Missing realized-cash evidence is unavailable, not zero.

## Research outputs and operational boundary

For each completed experiment, record the immutable input version and hashes, population/selection rules, frozen model IDs, feature and quote times, train/test boundaries, results, uncertainty and limitations. Preserve all scored rows, including nonpositive EV, Pass, Lean and blocked records. Bovada ties refund: exact integer-line results contribute zero profit/loss, with explicit win/push/loss treatment.

Prior research is reusable evidence only after its artifacts and timing are checked. The prior Week 12 replay does not gain verified prospective status merely by being listed in this plan.

Document conclusions under `docs/research/decisions/` and link reproducible evidence in the shared store. Only an independently reviewed, explicitly approved release can change operational probabilities, tiers, eligibility or sizing. Operational source recovery, contract coverage, export fixes and recovery of the original optimizer continue independently of B6 methodology research.


Latest source checkpoint: [primary finals verification](SHADOW_PRIMARY_FINALS_CHECKPOINT_20261204.md) adds eight official-source finals with zero conflicts, bringing primary coverage to 10/61. All 10 positive-EV Shadow selections are now primary-verified at 7–3. This targeted subset is not representative; the full fixed cohort and original statistical limitations remain.

Current source checkpoint: [nonselected finals batch 1](SHADOW_NONSELECTED_FINALS_BATCH1_20261204.md) verifies twenty more chronological nonselected games with zero conflicts. Primary coverage is now 30/61; 31 remain. The ledger records the exact unverified roster, beginning with Missouri State–Jacksonville State. Historical checkpoint counts above describe their original runs; this is current coverage. Full-cohort numerical results and model authority are unchanged.

## Latest checkpoint: all 61 finals verified

The [completed primary-source audit](SHADOW_ALL61_FINALS_VERIFIED_20261204.md) closes the remaining 31-game final-source gap. All 61 original games now have official school evidence; zero score conflicts and 26 away covers, 31 home covers, 4 pushes. Full-cohort scores and bootstrap intervals remain unchanged and include zero improvement. Earlier coverage counts describe historical checkpoints only; current source coverage is 61/61. Next is a validated external verification-ledger input for the evaluator (currently hard-coded to the original two games), followed by historical chronology and multiweek supported-cohort research. No model promotion or operational change occurred.

## Completed evaluator ledger integration

The [research evaluator now consumes the external verification ledger](VERIFICATION_LEDGER_EVALUATOR.md) and validates per-game identity, date, final scores, review status and source URL. Full replay reports 61/61 primary-verified games; no implicit two-game defaults remain. Twelve unit tests and five external-data checks passed, with exact equality of all prior full-cohort and conditional comparison metrics. The new summary_primary61.json preserves the result without replacing the original summary. Missing rows remain explicit; optional strict mode requires complete verification.

Next uncompleted research gate: recovered historical training/feature source chronology and independent timing evidence, followed by multiweek supported-population comparison. B2/B5/B8 remain Partial; B6/B7 remain Pending.

## Latest chronology checkpoint — 2026-12-04

The [historical chronology audit](CHRONOLOGY_AUDIT_20261204.md) recovered the original clean historical CSV, audit script and authoritative rolling ZIP. It reproduces all 904 retained historical rows (762 training, 142 holdout), with 11 conflicting keys excluded. There are still no historical feature/quote timestamps. Week 12's recovered feature-build manifest and eight hash-matching raw ESPN responses strengthen pregame provenance; all 61 frozen rows match its features within floating-point precision. The build as-of is 136.965 seconds after the saved quote, so contemporaneous price availability is not certified. Week 11 has 67 original pregame quote/score records and matching archived features, but every kickoff precedes the V3 freeze: zero prospective V3 Week 11 games. No new outcome/calibration result or model authority change follows.

Next: recover and audit historical rating/slope generation and timestamped upstream inputs; inspect the archived daily_features implementation and full dependency cutoffs. Then inventory later-week frozen-release/quote/feature coverage before multiweek validation. B2/B5/B8 remain Partial; B6 and B7 remain unstarted. Final verification and ledger integration are complete; earlier next-task and coverage paragraphs are historical checkpoints.

## Recovered feature implementation checkpoint — 2026-12-04

The [2026 feature implementation audit](FEATURE_IMPLEMENTATION_AUDIT_20261204.md) recovers daily_features/other_sports.py and source.py from original saved source bundles. Read-only replay reproduces 241 Week 8–11 golden rows and all 307 Week 8–12 feature rows (66 in Week 12), with maximum errors below 1e-8. Five current/future score perturbations leave earlier features unchanged; a prior-week positive control changes later features. The 761-row frozen base matches the original Week 11 schedule bytes. The new research acceptance verifier checks source hashes and preserves every original artifact.

This completes recovery and result-exclusion replay for the exact 2026 implementation, not historical training chronology. The recovered historical replay constructs 2023/2025/2026 features and does not establish the generator or as-of timing for the 762 older training/142 holdout rows. Week 11 remains retrospective for V3. Next safe task: inventory saved Week 13 replay/certification artifacts for exact release, feature and quote timing, while pursuing the actual older training generator/snapshots. B2/B5/B8 stay Partial; B6/B7 stay Pending. No model, operational authority, actual P&L or modeldata import changed.

## Week 13 source and numerical replay checkpoint — 2026-12-04

The [Week 13 source audit](WEEK13_SOURCE_AUDIT_20261204.md) recovers the 69-game/690-row replay workbook, 65-game feature table and saved 50-game quote board. Original frozen V3 mathematics exactly reproduces all 100 saved Shadow side probabilities, EVs, lines/odds and raw slopes on 50 games, including 95 nonpositive sides and explicit pushes on 27 integer-line games. Six exact matchup aliases are documented. Four roster matchups lack event IDs; 19 roster games lack quotes in that board. Common emitted Champion/Continuous/Shadow spread coverage is one game/side; totals retains one conditional-only value.

Saved pregame artifact metadata corroborates an export checkpoint, but the 50-game board lacks exact capture time/native provenance and the feature CSV lacks build/cutoff timestamps. No new games are admitted to verified prospective validation. Next: inspect complete saved platform/source exports for the exact board capture manifest and Nov25 feature execution/normalization provenance; continue older historical generator recovery. Do not substitute the separate 40-game secondary-source quote CSV. B2/B5/B8 remain Partial; B6/B7 remain Pending. Two deterministic numerical replays and three corrupted-input checks passed. Frozen model/eligibility/sizing authority, cash P&L and modeldata remain unchanged.

## Saved export provenance pass — 2026-12-05

The [bounded export recovery audit](EXPORT_PROVENANCE_RECOVERY_20261205.md) searched the complete platform, core-intake and settings exports plus the platform's nested original rolling archive. No exact Week13 quote/feature/script target was found by filename or text reference; no exact quote/feature-copy hash matched the scanned text members. All 36 indexed NCAAFB Python rows match catalog hashes. The recovered-authorities archive initially hit HTTP503, then downloaded successfully; its original 44-member NCAAFB package matches the catalog checksum and six key files equal previously examined Week11 source bytes. The old export's unavailable label is not a current access conclusion.

The older-year staging rows supply only generic master/repaired source labels, not feature timestamps or a historical generator. No chronology or prospective-validation gate is newly cleared. This bounded export subtask is complete; repeat only for new source versions. Next unblocked B8 task is a research-only probability-contract adapter for the already recovered fixed Week12 cohort: retain both Shadow sides, original selective-model support/eligibility, exact quote time, declared versus verified cutoff, null unknown timing and explicit unsupported states. No frozen scoring or operational authority changes. B2/B5/B8 remain Partial; B6/B7 remain Pending.

## Fixed Week12 probability-contract adapter — 2026-12-05

The [research-only adapter](PROBABILITY_CONTRACT_ADAPTER_20261205.md) emits 488 game/side/label records over 61 frozen games. All 122 Shadow vectors are copied exactly. Champion and Challenger1 each supply one supported half-point three-way record and retain one integer-line conditional-only value without borrowing push probability. Missing Challenger2 identity stays explicit with null release/probabilities. Original selected-side Pass labels and original strategy tiers remain separate from probability coverage; all records remain unauthorized and exploratory.

Fourteen unit tests, three source-corruption checks, chronological ordering and deterministic complete-output replay passed. Feature cutoff remains null with its raw declared text retained for all488 records. No outcomes were rejoined, no source/model was recalculated and no operational authority changed. B8 priority1's fixed spread-adapter substep is complete; B8 overall and B2/B5 stay Partial. Next: inventory exact archived Week12 ML/totals outputs for the same contract, preserving missing components, selective coverage and original authorization. B6/B7 remain Pending.

## Week12 ML/totals source inventory — 2026-12-05

The [component inventory](ML_TOTAL_COMPONENT_INVENTORY_20261205.md) joins all 488 frozen61 ML/totals side-role records to exact strategy rows and quotes, with zero identity/checksum/price conflicts. The wider 66-game source has seven ML estimates; five belong to the fixed61 cohort. Both totals estimates are in that cohort and occur at half-point lines 70.5/64.5. Champion/Challenger values and tiers mirror shared components, not independent models. Five unchanged ML-rule probabilities reproduce exactly; no outcomes or new accuracy metrics are calculated.

The SRS file's batch observation claim follows the saved quote by 221.793835 seconds; per-page timing and quote persistence remain unverified. Exact feature cutoffs remain null. The source identifiers are EXISTING-W8PLUS-ML-UNCHANGED and EXISTING-OU-RESEARCH-UNCHANGED, with explicit no-distinct-challenger labels. Next unblocked step is a research-only shared-component contract projection: 244 additional side records, seven representable selected-side estimates and 237 unsupported sides, preserving original labels/timing/authorization and not duplicating mirrored roles. The inventory substep is complete; B3/B4/B8 statistical validation stays Partial and B6/B7 Pending.

## Fixed Week12 shared-component contract — 2026-12-05

The [shared ML/totals adapter](SHARED_COMPONENT_CONTRACT_20261205.md) emits 244 records, deduplicating mirrored Champion/Challenger role rows into one component per side. Five ML and two half-point totals estimates are preserved exactly; 237 sides remain explicitly unsupported. Source identifiers/roles, original Pass/Lean labels and zero authorization remain distinct from probability support. Exact feature cutoffs stay null and the SRS batch observation remains an unverified per-page timing claim.

Fourteen new tests (28 combined), three source-corruption checks, exact seven-value copy and deterministic chronological full-output acceptance passed. With the unchanged spread projection, coverage is 732 unique records over the same61 games, not new independent forecasts. The fixed-cohort representation subtask is complete; B3/B4/B5/B8 remain Partial. Next: evaluate the selected five ML and two totals estimates against paired market baselines using the existing verified61 finals ledger, without re-verifying finals or claiming prospective validation. B6/B7 remain Pending; frozen scoring/operational authority and actual cash P&L are unchanged.

## Selected Week12 ML/totals probability comparison — 2026-12-05

The [selected-component comparison](SHARED_COMPONENT_OUTCOME_COMPARISON_20261205.md) consumes the already verified61 finals ledger without new source verification. ML n=5 went1–4: model binary Brier/log loss0.163423/0.509383 versus market0.161625/0.504587; paired gains -0.001798/-0.004796 have empirical intervals spanning zero. Totals n=2 went2–0: model0.206612/0.606136 versus market0.250019/0.693185. The totals bootstrap is conditioned only on two wins and cannot establish a general edge; the identical-independent-trial hit-rate reference is15.8%–100%.

Twelve new tests (40 combined), independent point-metric checks, deterministic replay and corrupt-ledger rejection passed. The existing ledger is unchanged and no new prospective games, model changes or actual cash P&L are claimed. B3/B4/B5/B8 remain Partial. Next B2 diagnostic uses fixed absolute-spread bins <=3, >3 to<=7, >7 to<=14, >14, plus integer/half-point coverage, on the existing61 Shadow/market games. Use one canonical side and retained pushes; no tier optimization or selective-gate expansion. B6/B7 remain Pending.

## Fixed61 spread-segment diagnostic — 2026-12-05

The [spread-size/line-type analysis](SPREAD_SEGMENT_DIAGNOSTICS_20261205.md) applies the previously recorded bins with one canonical away side and all four pushes retained. Counts are12/18/16/15 for absolute lines <=3, (3,7], (7,14], >14;35 integer and26 half-point games. The (7,14] group has the largest log-loss point gain0.018943, n=16; other size-bin intervals span zero. Pointwise overlapping slices are not simultaneous evidence or tier optimization. Full original scores and prior overall interval remain unchanged.

Integer lines have4 observed pushes versus approximately1.15 expected from either shared kernel. Twelve new tests (52 combined), weighted partition/full-score reconciliation, deterministic replay and two altered-reference rejections passed. B2 spread-dependent segmentation advances Pending to Partial, with broader validation open. Next: exploratory push-count calibration diagnostics on the35 integer lines using frozen per-game probabilities and the existing ledger, including a Poisson-binomial calculation and independence limitations. No fitting, model/policy changes, cash P&L or modeldata import. B6/B7 remain Pending.

## Integer-line push-count checkpoint — 2026-12-05

The [post-hoc push-count diagnostic](PUSH_COUNT_DIAGNOSTIC_20261205.md) reuses pinned fixed61 evidence:35 integer games have4 pushes versus1.153446 expected by frozen Shadow. Exact independent Poisson-binomial P(N>=4)=2.6624%; the discrete central95% predictive count range is0–4. Shared-uniform dependence gives6.5824%, and the arbitrary-dependence Markov upper bound is28.8361%. These are sensitivity scenarios, not calibration proof. The illustrative14-slice union-bound reference is37.2732%, not a valid correction for adaptive selection. No fitting or kernel change follows.

Eight new tests (60 combined) and deterministic complete replay passed. This narrow subtask is complete; B2/B5/B8 remain Partial and B6/B7 Pending. Historical training/feature timing and Week13 exact quote/feature provenance remain unresolved; no new prospective games. Next safe source task: resolve the four missing Week13 roster event IDs against original identities and official schedules, preserving unmatched/quote/cutoff gaps and not substituting the separate40-game quote board. Frozen authority, actual cash P&L and modeldata are unchanged.

## Week13 physical-identity supplement — 2026-12-06

The [official-source identity audit](WEEK13_IDENTITY_AUDIT_20261206.md) corroborates all4 missing-ID matchups on November28 with correct away/home orientation, covering40 original NO_SNAPSHOT_QUOTE rows. Repeated same-season flex matchups require date-aware identity keys. Four candidate ESPN numbers remain secondary leads: primary provider pages are reader-blocked, so verified IDs stay null. School kickoff evidence corroborates the saved roster; a conflicting conference time display is preserved rather than silently normalized. No quote, feature, probability or prospective game is added.

This targeted physical-identity source task is complete; provider crosswalk verification requires readable provider-owned evidence. Next unblocked B8 task: research-only Week13 probability-contract projection across69 roster matchups, preserving100 saved Shadow side vectors on50 quoted games and19 missing-quote games as distinct unsupported states. Exact quote/cutoff timing and old training chronology remain unresolved. All Plan B statuses and frozen operational authority remain unchanged; no cash P&L or modeldata import.

## Week13 research probability-contract projection — 2026-12-06

The [Week13 adapter](WEEK13_PROBABILITY_CONTRACT_20261206.md) emits828 unique records over69 roster games:103 supported archived vectors,725 unsupported (including1 conditional-only total), and zero authorization. All100 Shadow side vectors on50 games and690 source tier/status/scalar rows copy exactly;19 missing-quote games and4 null-provider-ID matchups remain distinct. Missing Challenger2 release identity stays explicit, without borrowed estimates or expanded gates.

New event-time checks find a6-hour workbook/header-versus-board discrepancy on all50 quoted games and feature-event-clock differences on31/50. Both source values are preserved; resolved starts remain null for the50 conflicts, while quote/feature-cutoff/score times remain null for all828 rows. This is source representation, not new prospective evidence. Seventeen new tests (77 combined), deterministic replay and4 changed-input rejections passed. Next: shared Week12/13 model/market coverage and timing-readiness comparison, with physical-game denominators and no pooled outcome/prospective claims until provenance clears. All Plan B statuses/frozen authority remain unchanged; no cash P&L or modeldata import.

## Week12/13 support and timing-readiness checkpoint — 2026-12-06

The [multiweek inventory](MULTIWEEK_READINESS_20261206.md) validates1560 records over61+69 roster game entries:234 supported sides,1326 unsupported, including3 conditional-only records. Shadow covers61+50=111 game entries, while identified Champion/Challenger1/Shadow common support is one exact same-side spread per week (Iowa State+2.5; Arkansas+14.5). Adding unidentified Challenger2 leaves zero common contracts. Counts are descriptive, not a new multiweek performance sample.

All supported records still lack independently verified feature cutoffs; Week13 quote/score clocks and resolved starts remain missing. Zero games pass independent timing readiness. Twelve new tests (89 combined), deterministic replay and8 changed-input rejections passed. Next chronology task: inspect raw XLSX serialization/cell styles and retained source schedule event fields behind the50 workbook six-hour conflicts and31 feature-clock discrepancies, preserving unresolved source states and separating kickoff from quote/feature observation timing. B2/B5/B8 remain Partial; B6/B7 Pending. No model/operational authority, cash P&L or modeldata change.

## Week13 raw clock lineage checkpoint — 2026-12-06

The [OOXML/schedule audit](WEEK13_CLOCK_LINEAGE_20261206.md) explains50 six-hour conflicts:500 quoted-model clock cells are raw General-format numbers whose serial-as-UTC interpretation exactly matches the saved board; the column header instead labels CT. Original timezone intent/writer execution remains unverified and prior resolved starts stay null. The19 missing-board games use190 literal text clock cells.

All65 feature KickoffUTC strings equal the retained schedule start_date. Of31 quoted feature/board discrepancies,29 are schedule-TBD values (all05:00 UTC) and2 are explicitly non-TBD conflicts: Air Force–New Mexico differs by24 hours and Massachusetts–Bowling Green by3½ hours. Ten new tests (99 combined), deterministic replay and4 changed-input rejections pass. Zero capture/feature-observation/prospective gates clear; all model/operational authority and prior outputs remain unchanged.

Next safe source task: independently check official pregame schedule/game-note date/time evidence for those2 non-TBD conflicts, retaining exact timezone and publication limits. Scheduled kickoff remains separate from missing quote/feature observation chronology. B2/B5/B8 Partial; B6/B7 Pending. No actual cash P&L or modeldata import.

## Week13 official scheduled-time supplement — 2026-12-06

The [official pregame source review](WEEK13_OFFICIAL_SCHEDULE_20261206.md) corroborates the saved board in both non-TBD conflicts. Air Force–New Mexico is Friday November27,2:30PM MT (21:30 UTC); UMass–Bowling Green is November28,3:30PM local (20:30 UTC using explicitly inferred Eastern venue timezone). School previews are dated November23; BGSU's November16 announcement documents the kickoff adjustment. Older feature/schedule clocks remain preserved,24 hours later and3½ hours earlier respectively. No original projection is repaired and zero capture/feature-observation/prospective gates clear.

Next safe task: all65-game Nov24-to-Nov25 feature-value/normalization lineage comparison using the original saved recovery package and Nov25 CSV, with exact IDs/hashes and no fitting, outcome adoption or scorer replay. Historical training chronology and exact execution/native capture receipts remain unresolved. All Plan B statuses/frozen authority stay unchanged; no cash P&L or modeldata import.

## Week13 Nov24–Nov25 feature-value lineage — 2026-12-06

The [65-game comparison](WEEK13_FEATURE_LINEAGE_20261206.md) matches all raw feature IDs/canonical pairs. Raw slope differences are <=2.90e-14; PFPA reconstructed from Nov25 printed averages agrees within4.55e-5. The stored Nov25 divisor2.4260393184964273 matches sample SD over307 historical+65 current rows, while the pinned Nov24 writer specifies307+69, reconstructed at approximately2.416120205 from rounded values. This implies approximately0.409% smaller Z magnitudes under the Nov25 reference, without changing raw slopes or proving either normalization's release authority.

Twelve new tests (111 combined), deterministic audit and4 changed-input rejections pass. Zero execution/cutoff/prospective gates clear; all original source/probability/operational authority remains unchanged. Next safe task: inspect frozen Champion/Continuous release/scorer artifacts for their declared Z normalization contract and population/cutoff, without refitting or recomputing gates. Historical training chronology and native quote/feature execution receipts remain unresolved. B2/B5/B8 Partial; B6/B7 Pending. No actual cash P&L or modeldata import.

## Frozen normalization contract checkpoint — 2026-12-06

The [source-contract audit](NORMALIZATION_CONTRACT_AUDIT_20261206.md) recovers rolling within-season Week8-through-target sample SD (ddof1), including target-week feature rows, in4 builder/replay contexts;3 scorer contexts consume precomputed Z. The Git README explicitly describes an expanding denominator. No fixed numeric divisor policy is found. The observed65-versus69 Week13 paths differ in reference membership, not a recovered fixed-scaler release switch; exact population/as-of authority remains unverified and neither divisor is selected.

No scripts/scorers or gates are executed, and zero timing/prospective gates clear. Next safe training-provenance task: inspect existing receipts and recover/inventory the exact original45-contract Champion calibration ledger and reference-feature/cutoff metadata from retained/connected sources, keeping its2023–25+4 Week8 population separate from Shadow's2018–2024 cohort. No reconstructed population may be substituted silently. All Plan B statuses/frozen operational authority remain unchanged; no cash P&L or modeldata import.


## Champion calibration membership checkpoint — 2026-12-06

[Original membership recovery](CHAMPION_CALIBRATION_MEMBERSHIP_20261206.md) recovers the hash-receipt-matching frozen41 ledger (15/16/10 games in2023/24/25) and four explicitly admitted Week8 additions. Original41 counts Moderate14W14L / Strong11W2L plus four losses (3 Moderate,1 Strong) exactly reconcile V2's45-game25W20L authority (Moderate14W17L, Strong11W3L). The saved original continuous package timestamp independently matches its pregame Week8 declaration; native capture remains blank and historical41 per-game observation clocks are absent. Membership inventory is complete; timing validation is not.

No fitting, scorer/probability replay, new outcome metrics, prospective admission, actual cash P&L or modeldata import. B1–B5/B8 remain Partial; B6/B7 Pending. Next: exact41 identity/slope/Z crosswalk to original closure/support feature/reference frames and their timestamp manifests, keeping66-row closure candidates distinct. Apply the standing [model analysis reporting standard](../../handoff/MODEL_ANALYSIS_REPORTING.md) after every run.


## Champion original41 feature/reference crosswalk — 2026-12-08

[The exact41 crosswalk](CHAMPION_FEATURE_REFERENCE_CROSSWALK_20261208.md) matches all recovered calibration IDs/orientations/year/weeks to the1857-row closure frame and its41-row2023–25 primary selected subset. Raw slope differences are<=1.78e-15; stored Z differences<=4.44e-16. Sixteen cumulative same-season reference sets reproduce all41 Z values within8.89e-16. All41 raw provider58 close records match original lines/selected prices, while32 intermediate feature-frame lines differ and remain source-distinct. No matched provider object supplies an observation timestamp under the documented scan; zero new prospective games.

Read-only source-hash/identity/reference/quote assertions and byte-identical replay pass. Documentation/evidence only, no fitting/scorer, new outcome metric, model authority, cash P&L or modeldata import. B1–B5/B8 Partial; B6/B7 Pending. Next: retained seasonal-schedule/calendar-week/input-result lineage for1158 primary-season reference rows, including exact2023 dependency recovery and independent observation/execution receipts.


## Champion retained schedule/cutoff structure — 2026-12-08

[The schedule audit](REFERENCE_SCHEDULE_CUTOFF_AUDIT_20261208.md) recovers the saved2023 schedule and matches all1158 primary-season reference IDs to retained schedules:363/395/400 for2023/24/25, zero compared field/local-date conflicts. Original2024/25 compressed hashes match closure receipts;2023 has exact retained field/population agreement but no original external-dependency hash receipt. Screening604398 repeated input–target pairs finds zero target or same/later-start inclusions in the declared latest prior-week completed-game sets (minimum scheduled-start lead66hours).

This verifies source structure, not historical observation availability: completed/final fields are retrospective and the2023 file-save metadata is from2026. Zero new independent cutoff/prospective admissions, no fitting/scoring or outcome metrics. B1–B5/B8 remain Partial; B6/B7 Pending. Next: inspect original calibration/validation support packages for ID-linked retrieval/rating/feature/execution receipts; keep missing chronology explicit and do not repeat completed crosswalks.


## Original calibration/validation receipts — 2026-12-08

[Three original support packages](ORIGINAL_CALIBRATION_RECEIPTS_20261208.md) recover the exact2023 dependency receipt: validation source_hashes.json names project_sources/06-cfb_schedules_2023.txt and matches7ffc245da1242fc44c021dae724029074aece78544ba498937cc7703417f0dff. The nested closure ZIP and frozen41 hashes also match. This closes the original2023 byte-identity gap, superseding that specific prior limitation without certifying historical availability.

The56-member/27-CSV inventory finds no independent historical observation/execution cutoff in reviewed artifacts. Four prospective-register rows have blank capture/kickoff/feature-cutoff clocks and VerifiedRegistration=NO; prospective normalization is an assumption-based retrospective replay. Zero new prospective games, no model/scorer/operational or actual cash/modeldata change. B1–B5/B8 Partial; B6/B7 Pending. Next independent B5 task: exact outer/prequential game/model denominators, training/test season disjointness and training-only model-selection boundaries, without refitting or repeating old outcome scores.


## Original outer/prequential fold integrity — 2026-12-11

[The fold audit](ORIGINAL_FOLD_INTEGRITY_20261211.md) reconciles78 outer rows to26 physical test games and138 inner rows to31 physical games/46 fold-game occurrences. Training2023/test2024 is15/16; training2023–24/test2025 is31/10. Same-fold train/test overlap is zero; all19 inner fold/week memberships exclude their targets. Both saved Continuous choices match minimum stored training-only prequential log loss. Sixteen2024 test games enter later2025 training as declared expanding history, not additional independent tests.

Source/metadata assertions only, no model fitting or repeated performance scores. Retrospective design and missing historical observation/execution receipts persist; zero prospective admissions. B1–B5/B8 Partial; B6/B7 Pending. Next B5 calibration slope/intercept work begins with identifiability: distinct frozen forecasts, season/week clusters and outcome support on the original26-game common population, without operational probability changes.


## Calibration slope/intercept identifiability — 2026-12-12

[The original26-game design inventory](CALIBRATION_IDENTIFIABILITY_20261212.md) finds2/4/26 forecast levels for Pooled/Partial pooling/Continuous, with8 for the paired market baseline, across10 season/week clusters. All simple intercept/logit-slope designs have rank2 and overlapping outcomes;Pooled is constant within season and adds no rank beyond a season indicator. Identity-reference independent-Bernoulli slope-SE sensitivities are117.208/7.342/2.905 (market4.147), not fitted or robust uncertainty estimates. No calibration coefficient or probability is fitted/changed.

B5 calibration slope/intercept advances Pending to Partial; estimates/uncertainty remain open. No model/operational authority, new prospective evidence, cash P&L or modeldata change. Next: descriptive calibration-in-the-large and centered-logit diagnostic estimation with explicit small-sample likelihood and limited-cluster sensitivity on the same26 games; no forecast rewrite or promotion.


## Fixed26 descriptive calibration diagnostics — 2026-12-12

[Diagnostic fits](CALIBRATION_DIAGNOSTICS_20261212.md) separate slope-fixed1 offsets from centered-logit free slopes on the original26 games. All four nominal offset intervals include0. Pooled/Partial pooling/Continuous slopes are-36.315/18.280/5.521 (market3.192), with broad nominal profile intervals;Partial pooling's interval excludes1 under independent-likelihood assumptions but omitting2025 produces quasi-separation, and Pooled becomes unidentifiable after either season deletion. All missing/nonfinite states remain explicit. No coefficient is adopted or forecast replaced.

Research-only checksum-pinned CLI plus7 new tests and byte-identical external replay pass. All40 week-deletion fits are finite; sensitivity ranges are not confidence intervals. B5 slope/intercept remains Partial and all frozen operational authority remains unchanged. No actual cash P&L, modeldata import or new prospective games. Next B5 task: original41 Moderate/Strong segment-by-season support and stability, preserving its separate calibration versus26-game outer-test roles.


## Original41 segment-by-season support — 2026-12-12

[Stability diagnostic](SEGMENT_SEASON_STABILITY_20261212.md):Moderate W–L by2023/24/25 is6–3/7–7/1–4;Strong5–1/2–0/4–1. Strong has the higher observed rate in each season, but its season sizes6/2/5 and wide nominal binomial intervals limit inference. Pooled41 Strong11/13 versus Moderate14/28 has unadjusted Fisher p=.0447;the contained26 outer slice6/7 versus8/19 has p=.0809, not independent replication. Leave-one-season-out rate differences remain positive but do not establish a stable future effect.

Research-only checksum-pinned aggregate CLI,6 focused tests, aggregate checks and deterministic replay pass. B5 season stability advances Pending to Partial; no group probability, tier, eligibility, sizing, actual cash/modeldata or prospective change. Next B5 SP+ benchmark task: inspect existing reports and original fixed61 field/unit/ID/time support before any paired margin evaluation; no unsupported probability conversion.


## SP+ fixed61 source support — 2026-12-12

[Source/unit/timing audit](SPPLUS_SOURCE_SUPPORT_20261212.md) matches61 original workbook forecasts to fixed/Shadow IDs and all margin/total/win-probability values;all61 are in the retained FBS reference. SP+ margins are home-minus-away points,opposite the Shadow/market convention. Publication clocks are absent;the importer derives capture from file mtime. All recorded observations follow original quotes by13.620hours. One workbook/fixed kickoff conflict remains (Texas A&M–Oklahoma,225minutes). Later snapshot values match but are not substituted or independent clock receipts.

Source assertions and byte-identical replay pass;documentation/evidence only,no outcome scores repeated. B5 benchmark remains Partial;zero new prospective admissions or authority changes. Next: hash-pinned research-only paired margin MAE/RMSE on original61 SP+/market/Shadow forecasts and existing primary ledger,retaining orientation,clock conflict and retrospective uncertainty. Historical/Week13 independent capture/feature/training chronology remains blocked.


## Fixed61 paired margin diagnostics — 2026-12-12

[Paired margin evaluation](PAIRED_MARGIN_20261212.md) on61 original SP+/market/Shadow forecasts finds MAE11.798361/11.245746/11.090305 and RMSE14.596502/13.933530/13.846393. Shadow-minus-market MAE difference-0.155441 has paired game-bootstrap95% interval[-0.323460,+0.014977];all six paired MAE/RMSE intervals include zero. The preidentified60-game clock-conflict sensitivity retains the ranking but is not independent replication. No forecast,probability,eligibility or operational change is supported.

New hash-pinned research CLI,8 focused tests,independent real-data formula/coverage/sign replay,byte-identical repeat and3 changed-input rejections pass. Prior verified ledger is consumed without new finals verification. B5 benchmark remains Partial;zero prospective admissions. Next: fixed61 published rounded SP+ML versus paired no-vig market probability scoring,with endpoint/rounding/quote coverage,explicit clipping,paired uncertainty and retrospective labeling. Historical independent timing and Week13 native quote/feature receipts remain blocked.


## Fixed61 SP+ rounded ML diagnostics — 2026-12-12

[Binary ML benchmark](SPPLUS_ML_20261212.md) scores all61 original same-game probabilities/price pairs and primary finals,including56 Pass/5 A existing. SP+ versus no-vig market Brier is.181011/.172648;log loss.545235/.526929. Paired SP+-minus-market differences+.008363 and+.018306 have95% intervals[-.005546,+.023511] and[-.019193,+.059656],both including zero. One published100% endpoint won;raw/clip sensitivity and assumed±.005 rounding envelopes are explicit,not calibrated probabilities. Known60-game kickoff-conflict sensitivity retains the observed ordering.

Eight focused tests,independent decimal-odds/score/coverage replay,byte-identical repeat and2 changed-input rejections pass. No finals re-verification,new prospective games,probability/tier/eligibility/sizing/operational change or modeldata import. B5 benchmark remains Partial. Next B3 task:original fixed61 favorite/underdog and odds-range support inventory using price-only selection,physical-game denominators and explicit balanced-price/endpoint/Pass states,before subgroup scoring or threshold optimization. Historical/Week13 independent timing gates remain blocked.


## Fixed61 ML role/odds support — 2026-12-12

[Source-only support audit](ML_ROLE_ODDS_SUPPORT_20261212.md) finds33 home/28 away favorites,61 paired favorite/underdog observations and zero balanced games. Four underdogs have negative prices;sign-only classification is invalid. Eight disjoint odds bands contain9/22/23/11/11/21/22/3 side rows;the11-row near-even negative band has only7 games. Original56 Pass/5 A existing labels and the one-game100%/0% endpoint pair remain preserved. SP+/market direction disagrees on2 games,without outcome interpretation.

No outcome ledger or new loss metric is read/calculated. Complementary-side binary Brier/log loss identity prevents treating122 side rows as independent favorite-versus-underdog performance evidence. Source/boundary/metamorphic assertions,independent role replay,byte-identical repeat and changed-input rejection pass;documentation/evidence only. B3 favorite/underdog Pending→Partial(source/identifiability),odds optimization remains Pending. Next:descriptive reliability and paired losses on fixed market-favorite bands with9/22/23/7 games,one canonical observation per game,no optimized cutoffs/refit. Historical/Week13 timing remains blocked;zero prospective/operational authority changes.


## Fixed favorite-price reliability diagnostics — 2026-12-12

[Recorded-band diagnostics](ML_PRICE_BAND_DIAGNOSTICS_20261212.md) use9/22/23/7 distinct games with8/18/16/4 favorite wins. SP+ has lower Brier/log loss in the22-game band and market in the other3;all8 paired difference intervals include zero. Nominal Wilson frequency intervals are broad;matching a band mean does not validate individual probabilities. Complementary underdog losses are the same dependent game-level experiment. No cutoff is optimized or probability refitted.

New isolated CLI,8 focused tests,independent real-data replay,byte-identical repeat,weighted reconciliation to prior whole61 scores and2 changed-input rejections pass. B3 segmentation stays Partial and odds optimization Pending;no prospective/model/operational change. Next source task:recover/inventory saved Week14/Dec9 NCAAFB artifacts for exact release/vector/input and quote/feature/build timing before any multiweek/postseason admission. Historical independent receipts and Week13 native chronology remain blocked.


## Newer-week/postseason source recovery — 2026-12-13

[Source audit](NEWER_SOURCE_RECOVERY_20261213.md) recovers9 targeted artifacts. The generic week14_updated_betsheet(1).xlsx and paired_audit.json are NFL and excluded. Correct NCAAFB R27/R47 exports share9 games/54 contracts/90 rows after numeric-string normalization;Updated has10 games/60 contracts/100 rows,with20 Shadow win/push pairs and conditional-only Champion/Continuous scalars. The December9 JSON/CSV/XLSX source has41 matchup tuples/246 contracts,82 published ML probabilities,164 point-edge-only spread/total rows and no internal runtime execution. Duplicate representations are not pooled.

Read-only schema/mass/normalization/export-parity assertions and byte-identical replay pass. No new metric,performance/prospective game,model/operational authority or modeldata import. Native quote/feature/build clocks remain absent;newer SP+ snapshot identity is unresolved. Next:recover/authenticate the native Week14 ledger declared by hash8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40 and its R13 writer/runtime/input manifests from saved project artifacts/retained archive contents. Current indexed hash search and bounded archive member-name scan did not locate it;no global unavailability claim. All Plan B statuses remain unchanged.


## R13 byte lineage and native candidates — 2026-12-13

[Read-only lineage audit](R13_SOURCE_LINEAGE_20261213.md) recovers6 sources and validates352 manifest entries. R13's exact R12 parent matches;all39 top-level Python files are byte-identical. Importer checksum matches the model-only package,but sanitized package/source-authority hashes remain distinct. No importer/scorer/bundled tests are run.

Recursive target-hash search across22 ZIP-compatible containers/1216 member instances finds no8fb519… ledger. Recovered all.csv v17 is a different100-row Week14 revision(d20acb…);run_receipt.json v1 describesNov28/420 rows and hashes26d06…,not either Week14 candidate. Current CSV declares Nov29T16:00Z feature cutoff and Dec4 07:49CT user receipt time,explicitly not bookmaker quote time;retrospective/native timing gaps remain. No version is restored and no ledger reconstructed.

Manifest/ancestry/receipt assertions and byte-identical repeat pass;documentation/allowlisted evidence only,no new metric,performance/prospective game or authority/import change. Exact ledger recovery remains blocked pending a read-only older-version/original export plus matching input/receipt bytes. Next unblocked B4 task:PFPA offense/defense feature and release-domain inventory from recovered R13 sources/feature tables,without scorer execution,fitting or model changes. All overall statuses remain unchanged.


## PFPA offense/defense source inventory — 2026-12-13

[Source/domain audit](PFPA_SOURCE_INVENTORY_20261213.md) confirms the original and R13 PFPA total is the equal-weight sum of four prior team scoring/allowing averages,not fitted offense/defense coefficients. Audited exports retain only the combined scalar:241/241 original and376/376 retrospective values,67/67 retrospective board values,but65/67 in the preserved Nov26 snapshot. Separate components/denominators are not stored;two original missing rows remain unchanged. Same-event score columns are not pregame component averages.

The selective Under gap<=-5,research54/99,Lean/zero allocation and conditional-only integer-total treatment remain source rules;no general totals model or new domain is released. Source/formula/domain/coverage/ID/algebra assertions and exact repeat pass;no scorer or fitting. B4 offense/defense Pending→Partial(definitions/coverage);other statuses unchanged. Next:separate retrospective component ledger for the376 original IDs from retained765-row schedule,strict prior FBS/regular-week inputs,PFPA reconciliation only. No original input replacement,SRS/Z replay,missing-snapshot fill or native-ledger/prospective claim.

## PFPA components — 2026-12-14

[Derived retrospective ledger](PFPA_COMPONENT_LEDGER_20261214.md) reconciles376/376 IDs;prior counts5–11,max error1.42e-14. No scorer,fitting,probability or authority change. Next:component variation/identifiability relative to fixed sum. All broad statuses and timing blockers unchanged.


## PFPA component design — 2026-12-13 (America/Chicago)

[Feature-only identifiability](PFPA_COMPONENT_IDENTIFIABILITY_20261213.md):376 rows/six weeks;O/D correlation-.401504,T/S+.021404. Intercept+O/D and intercept+T/S have rank3;adding T,O,D together is exactly redundant(rank3/4). All weekly and leave-one-week designs remain full rank. Over99.95% of contrast feature variance remains after total/week effects;this is not predictive improvement. No outcomes,fitting or probability changes.

Input/rank/statistics/condition-number assertions and byte-identical repeat pass;documentation/evidence only. All broad statuses/timing blockers unchanged. Next:team/history reuse and candidate chronological split audit using retained schedule,including307 earlier/69 later rows;no outcome fit,new finals review or prospective admission.


## PFPA team/history split reuse — 2026-12-13 (America/Chicago)

[Source/dependence audit](PFPA_SPLIT_REUSE_20261213.md) completes five candidate prefix splits without outcome grading. The307 earlier/69 later partition has zero target-ID overlap,138/138 shared teams,628/695 later history games shared and all307 earlier targets reused in later features. All376 component denominator pairs reconcile independently. Zero self/later-start input pairs are found in retained schedule metadata;independent timing remains unverified. Week13 source snapshot has0/69 completed-with-scores and4 LOCAL_REVIEW IDs;this is not a global outcome-unavailability claim. Same-team-pair reuse on4 dates is preserved rather than merged.

Archive/source assertions,independent per-team replay and byte-identical repeat pass;documentation/aggregate evidence only. No finals verification,model fitting,new performance/prospective games,probability/tier/eligibility/sizing/cash P&L or modeldata import. All broad statuses and native-ledger/timing blockers remain unchanged. PR26 remains closed/draft as observed;no reopen or merge.

- [x] Inventory exact69 Week13 target outcome coverage and receipt chronology in saved original project artifacts,using existing identity/verification evidence and exact date/orientation/ID keys;separate source presence,primary verification and probability/timing qualification. No fixed61 finals repetition,outcome fitting or untouched/prospective claim.


## Week13 original outcome-source recovery — 2026-12-14

[Saved-artifact inventory](WEEK13_OUTCOME_COVERAGE_20261214.md) recovers original week13_finals.csv (a3d0d315…fc9b3),69/69 exact target IDs and valid score pairs,zero name/orientation conflicts. All69 cite one secondary On3 URL;no outcome dates,observation timestamps or raw receipt are stored. Retain65 numeric/4 LOCAL_REVIEW IDs. New primary/performance/prospective admissions all zero. Saved50-game Shadow and67-game retrospective-feature sources have50/67 matching outcome IDs respectively,coverage only. Generic official_finals_reconciliation.csv is NFL and excluded.

Checksum/schema/identity assertions,independent SQLite69-row exact-name join and byte-identical repeat pass;documentation/evidence only. Old schedule0/69 remains immutable;source recovery is complete but independent outcome/date and forecast chronology remain open. No model,probability,tier,eligibility,sizing,cash P&L or modeldata import;all broad statuses unchanged.

- [x] Recover a dated producer/raw-response receipt for exact week13_finals.csv SHA256 a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3 from saved artifacts;otherwise document the bounded receipt search and begin bounded primary-source Week13 date/orientation/final review,preserving4 LOCAL_REVIEW provider gaps and independent forecast-timing gates. No fixed61 repetition,unverified-ledger integration or model fitting.


## Week13 receipt search and primary batch1 — 2026-12-14

[Bounded receipt/primary review](WEEK13_PRIMARY_BATCH1_20261214.md):13 local NCAAFB ZIPs/707 eligible text members and saved-file queries find no exact producer receipt in reviewed scope. First3 chronological targets have3 primary final-score matches,zero score conflicts;2 retained CT dates agree,Miami@WMU has a preserved TBD date conflict(Nov23 CT versus officialNov24). All original sources stay unchanged. This new supplement covers3/69,with66 not yet reviewed there;no forecast-timing,performance or prospective admissions and no evaluator-ledger integration.

Checksum/membership/date/score assertions pass;manual opened primary pages supply corroboration. Documentation/evidence only;all broad Plan B statuses and original receipt/native-ledger/provider/forecast-timing blockers remain unchanged. No model/probability/tier/eligibility/sizing,cash P&L or modeldata import.

- [x] Week13 primary outcome batch2:review next3 retained rows401862837 Florida Atlantic@East Carolina,401862838 Temple@Memphis,401862839 Tulane@South Florida against official date/orientation/final sources;append cumulative review IDs/conflicts,do not repeat batch1/fixed61 or clear independent forecast-timing gates.


## Week13 primary batch2 — 2026-12-14

[Next3 primary outcome reviews](WEEK13_PRIMARY_BATCH2_20261214.md) agree on all3 recovered finals,with3 preserved TBD CT-date conflicts. Cumulative supplement coverage6/69:6 score matches,zero score conflicts,2 date-concordant/4 date-conflicting rows;63 not yet reviewed there. USF Oct12/Tulane Nov16 primary schedule announcements corroborate Tulane's Nov28 date/time separately from feature/quote capture. No original source repair or forecast-timing admission.

Recovered2 pruned originals from saved artifacts with exact hashes. Source/membership/name/score/Central-date/cumulative-ID checks pass;documentation/evidence only. No model/probability/tier/eligibility/sizing,cash P&L or modeldata import;all broad statuses and receipt/native-ledger/provider/forecast-chronology blockers unchanged.

- [x] Week13 primary outcome batch3:review next3 retained rows401856762 Mississippi State@Ole Miss,401858536 Nebraska@Iowa,401866472 Buffalo@Akron against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior6,retain original clocks and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch3 — 2026-12-14

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH3_20261214.md) agree with all3 recovered scores and all3 retained non-TBD Central dates. Cumulative supplement coverage9/69:9 score matches,zero score conflicts,5 date-concordant/4 date-conflicting rows;60 not yet reviewed there. Prior4 conflicts and all original sources remain unchanged;event-date concordance does not certify quote/feature/training chronology.

Two original hashes,planned membership/excluded priorIDs,exact name/orientation/score/date,cumulative9-ID/count and next3 checks pass. Documentation/evidence only,no performance/prospective admissions,model/probability/tier/eligibility/sizing,cash P&L or modeldata import. All broad statuses and receipt/native-ledger/provider/forecast-chronology blockers unchanged.

- [x] Week13 primary outcome batch4:review next3 retained rows401866473 Toledo@Ohio,401869930 App State@South Alabama,401856759 Florida@Florida State against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior9,retain original clocks and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch4 — 2026-12-14

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH4_20261214.md) agree with all3 recovered scores and non-TBD CT dates. Cumulative supplement coverage12/69:12 score matches,zero score conflicts,8 date-concordant/4 date-conflicting rows;57 not yet reviewed there. Ohio recap's explicit noonET display matches retained Toledo scheduled UTC,but postgame event information does not certify pregame capture. All originals/prior conflicts unchanged.

Two hashes,planned membership/excluded prior9,exact name/orientation/score/date,cumulative12-ID/count,Toledo scheduled conversion and next3 checks pass. Documentation/evidence only,no timing-qualified/performance/prospective admissions,model/probability/tier/eligibility/sizing,cash P&L or modeldata import. All broad statuses and receipt/native-ledger/provider/forecast-chronology blockers unchanged.

- [x] Week13 primary outcome batch5:review next3 retained rows401864549 North Dakota State@San José State,401856756 Texas@Texas A&M,401858544 Minnesota@Wisconsin against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior12,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch5 — 2026-12-14

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH5_20261214.md) agree with all three recovered scores and non-TBD Central dates. Cumulative supplement coverage15/69:15 score matches,zero score conflicts,11 date-concordant/four date-conflicting rows;54 not yet reviewed there. Texas/Wisconsin explicit6:30PM CT displays agree with retained scheduled UTC,without certifying pregame capture. Source division labels remain provenance,not a new classification/domain authority. Originals/prior conflicts unchanged.

Two hashes,planned membership/excluded prior12,exact identity/orientation/score/date,cumulative15-ID/count,two scheduled conversions,classification preservation and next3 checks pass. Documentation/evidence only,no timing-qualified/performance/prospective admissions,model/probability/tier/eligibility/sizing,cash P&L or modeldata import. All broad statuses and receipt/native-ledger/provider/forecast-chronology blockers unchanged.

- [x] Week13 primary outcome batch6:review next3 retained rows401856880 West Virginia@Utah,401856757 Auburn@Alabama,401856758 LSU@Arkansas against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior15,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch6 — 2026-12-15

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH6_20261215.md) corroborate all three recovered scores. Utah's Nov27 date agrees; Auburn@Alabama and LSU@Arkansas official Nov28 dates conflict with retained TBD Nov27 Central dates. Cumulative supplement coverage18/69:18 score matches,zero score conflicts,12 date-concordant/six conflicting rows;51 not yet reviewed here. Alabama's explicit scheduled6:30PM CT converts to Nov29 00:30UTC; unlabelled actual kickoff is kept separate. No original clocks or prior conflicts repaired.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative18-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. All broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers remain unchanged.

- [x] Week13 primary outcome batch7:review next3 retained rows401856760 Georgia Tech@Georgia,401856761 Louisville@Kentucky,401856763 Oklahoma@Missouri against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior18,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch7 — 2026-12-15

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH7_20261215.md) corroborate all three saved scores and identify three TBD Central-date conflicts:Georgia Tech@Georgia,Louisville@Kentucky and Oklahoma@Missouri officialNov28 versus retainedNov27CT. Cumulative supplement coverage21/69:21 score matches,zero score conflicts,12 date-concordant/nine conflicting rows;48 not yet reviewed. Oklahoma's explicit scheduled3:15PM CT converts to Nov28 21:15UTC; no authenticated pregame capture follows.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative21-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch8:review next3 retained rows401856764 South Carolina@Clemson,401856765 Tennessee@Vanderbilt,401856873 Arizona State@Arizona against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior21,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch8 — 2026-12-16

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH8_20261216.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:South Carolina@Clemson,Tennessee@Vanderbilt,Arizona State@Arizona officialNov28 versus retainedNov27CT. Cumulative supplement coverage24/69:24 score matches,zero score conflicts,12 date-concordant/12 conflicting rows;45 not yet reviewed. Explicit Tennessee7PM ET and Arizona7PM MST scheduled displays convert to Nov29 00:00/02:00UTC without authenticating original pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative24-ID/counts,two scheduled conversions and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch9:review next3 retained rows401856874 Baylor@Houston,401856875 UCF@Colorado,401856876 Cincinnati@BYU against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior24,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch9 — 2026-12-16

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH9_20261216.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Baylor@Houston,UCF@Colorado,Cincinnati@BYU officialNov28 versus retainedNov27CT. Cumulative supplement coverage27/69:27 score matches,zero score conflicts,12 date-concordant/15 conflicting rows;42 not yet reviewed. Houston recap publication/BYU PDF storage path dates are kept separate from explicit event dates;selected kickoff displays do not authenticate zoned actual kickoff or pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative27-ID/counts and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch10:review next3 retained rows401856877 Kansas@Oklahoma State,401856878 Kansas State@Iowa State,401858311 Boston College@Miami against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior27,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch10 — 2026-12-16

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH10_20261216.md) corroborate all3 saved scores,including Kansas@Oklahoma State47–49 after2OT,and identify3 TBD Central-date conflicts:officialNov28 versus retainedNov27CT. Cumulative supplement coverage30/69:30 score matches,zero score conflicts,12 date-concordant/18 conflicting rows;39 not yet reviewed. Explicit Kansas scheduled5:15PM CT converts to Nov28 23:15UTC without certifying original pregame capture;BC's location-display discrepancy is retained without new venue certification.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative30-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch11:review next3 retained rows401858312 Duke@Wake Forest,401858313 NC State@North Carolina,401858314 Notre Dame@Syracuse against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior30,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch11 — 2026-12-16

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH11_20261216.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Duke@Wake Forest,NC State@North Carolina,Notre Dame@Syracuse officialNov28 versus retainedNov27CT. Cumulative supplement coverage33/69:33 score matches,zero score conflicts,12 date-concordant/21 conflicting rows;36 not yet reviewed. Selected clock displays lack explicit zones;no pregame capture or UTC kickoff is authenticated. Other season-record inconsistencies are not certified by this outcome/date review.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative33-ID/counts and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch12:review next3 retained rows401858315 Pittsburgh@California,401858316 SMU@Stanford,401858317 Virginia@Virginia Tech against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior33,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch12 — 2026-12-16

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH12_20261216.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Pittsburgh@California,SMU@Stanford,Virginia@Virginia Tech officialNov28 versus retainedNov27CT. Cumulative supplement coverage36/69:36 score matches,zero score conflicts,12 date-concordant/24 conflicting rows;33 not yet reviewed. Explicit Cal4:30PM PT and SMU2:30PM CT schedules convert to Nov29 00:30/Nov28 20:30UTC;current postgame displays do not authenticate original pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative36-ID/counts,two scheduled conversions and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch13:review next3 retained rows401858537 Illinois@Northwestern,401858538 Purdue@Indiana,401858539 Penn State@Maryland against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior36,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch13 — 2026-12-17

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH13_20261217.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Illinois@Northwestern,Purdue@Indiana,Penn State@Maryland officialNov28 versus retainedNov27CT. Cumulative supplement coverage39/69:39 score matches,zero score conflicts,12 date-concordant/27 conflicting rows;30 not yet reviewed. Illinois' explicit scheduled11:30AM CT converts to Nov28 17:30UTC;current postgame displays do not authenticate original pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative39-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch14:review next3 retained rows401858541 Washington@Oregon,401858542 Michigan State@Rutgers,401858543 USC@UCLA against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior39,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch14 — 2026-12-17

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH14_20261217.md) corroborate all3 saved scores,including Washington@Oregon33–27 after2OT,and identify3 TBD Central-date conflicts:officialNov28 versus retainedNov27CT. Cumulative supplement coverage42/69:42 score matches,zero score conflicts,12 date-concordant/30 conflicting rows;27 not yet reviewed. Selected clock displays lack explicit zones;postgame event evidence does not authenticate original pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative42-ID/counts and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch15:review next3 retained rows401861969 UConn@Wyoming,401862840 Tulsa@UTSA,401862841 Army@Rice against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior42,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch15 — 2026-12-17

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH15_20261217.md) corroborate all3 saved scores. Tulsa@UTSA officialNov27 agrees with retained TBD Nov27CT; UConn@Wyoming and Army@Rice officialNov28 conflict with retainedNov27CT. Cumulative supplement coverage45/69:45 score matches,zero score conflicts,13 date-concordant/32 conflicting rows;24 not yet reviewed. Army's explicit scheduled2PM ET converts to Nov28 19:00UTC; current postgame displays do not authenticate original pregame capture. Tulsa recap's December5 championship clock is not assigned to this game.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative45-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch16:review next3 retained rows401862842 Navy@Charlotte,401862843 UAB@North Texas,401864550 UTEP@Northern Illinois against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior45,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch16 — 2026-12-17

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH16_20261217.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Navy@Charlotte,UAB@North Texas,UTEP@Northern Illinois officialNov28 versus retainedNov27CT. Cumulative supplement coverage48/69:48 score matches,zero score conflicts,13 date-concordant/35 conflicting rows;21 not yet reviewed. Navy's official preview datedNov23 explicitly schedules noonET onNov28 (17:00UTC);a current read does not authenticate historical capture or feature/quote timing. Unlabelled actual clocks remain unconverted.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative48-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch17:review next3 retained rows401869947 Coastal Carolina@James Madison,401869954 Louisiana Tech@Georgia Southern,401869959 Louisiana@Georgia State against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior48,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch17 — 2026-12-17

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH17_20261217.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Coastal Carolina@James Madison,Louisiana Tech@Georgia Southern,Louisiana@Georgia State officialNov28 versus retainedNov27CT. Cumulative supplement coverage51/69:51 score matches,zero score conflicts,13 date-concordant/38 conflicting rows;18 not yet reviewed. Louisiana's explicit1PM CT/2PM ET schedule agrees with Georgia State's preview datedNov23 and converts to Nov28 19:00UTC;current pages do not authenticate historical capture or original feature/quote timing. Unlabelled actual clocks remain unconverted.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative51-ID/counts,two scheduled-zone conversions and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch18:review next3 retained rows401871102 Marshall@UL Monroe,401871103 Southern Miss@Old Dominion,401858540 Michigan@Ohio State against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior51,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch18 — 2026-12-17

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH18_20261217.md) corroborate all3 saved scores. Marshall@UL Monroe and Southern Miss@Old Dominion officialNov28 conflict with retained TBD Nov27CT;Michigan@Ohio State agrees with retained non-TBD Nov28CT. Cumulative supplement coverage54/69:54 score matches,zero score conflicts,14 date-concordant/40 conflicting rows;15 not yet reviewed. Marshall's explicit1PM ET/noonCT and Southern Miss's noonCT schedules convert to Nov28 18:00UTC;current earlier-dated previews do not authenticate historical capture or original feature/quote timing. Southern Miss's official-hosted AP recap is syndicated corroboration,not a second independent primary report.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative54-ID/counts,scheduled-zone conversions and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch19:review next3 retained rows401866474 Central Michigan@Ball State,401866475 Massachusetts@Bowling Green,401870804 Kennesaw State@Western Kentucky against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior54,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch19 — 2026-12-17

[Next3 official final/date reviews](WEEK13_PRIMARY_BATCH19_20261217.md) corroborate all3 saved scores and retained non-TBD Nov28CT dates:Central Michigan@Ball State,Massachusetts@Bowling Green,Kennesaw State@Western Kentucky. Cumulative supplement coverage57/69:57 score matches,zero score conflicts,17 date-concordant/40 conflicting rows;12 not yet reviewed. Ball State's explicit noonET and WKU's noonCT scheduled conversions match retained17:00/18:00UTC. Massachusetts source3:30PM schedule/3:32PM actual displays lack zones;retained17:00UTC remains unchanged and exact clock concordance unresolved. Current earlier-dated pages authenticate no historical feature/quote capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative57-ID/counts,scheduled conversions/equality and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch20:review next3 retained rows401871063 Liberty@Missouri State,401871082 Sam Houston@Florida International,401871083 New Mexico State@Middle Tennessee against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior57,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.

## December 18, 2026 — Week 13 completed and first paired two-week diagnostic

[Evidence and methods](TWO_WEEK_REVIEW_20261218.md). Batches 20–23 completed together, excluding the first 57. All 69 scores match official sources. 41 schedule dates conflict (40 TBD), but all 50 quoted board dates match. Week 12 plus Week 13 now have 130 reviewed finals. No new timing-qualified games.

Shadow V3 versus the paired key-aware market on 111 games has three-way log gain +0.00296 (95% within-week game bootstrap −0.00267 to +0.00853). Week 13 reversed Week 12. Positive research sides went 9–6. No promotion or operational change. B1–B5 and B8 remain partial, B6 and B7 pending. Ten focused tests and deterministic replay passed. The overnight task now follows the live branch.

- [x] All 50 Week 13 Shadow vectors reproduced from raw slopes and paired prices. The [historical push support audit](TWO_WEEK_REVIEW_20261218.md#whole-number-spreads) found two pushes in 66 whole lines in the original 142-game holdout, both at 3 or 7. Zero holdout quote, scoring or start clocks. Twelve focused tests now pass.
- [x] Check the next scheduled report and screen new pregame evidence. If none is admissible, follow up the separate Dec 18 postseason research receipt and archived prediction ledger on the bowl branch. Verify whether any original timestamped forecasts, paired benchmarks and outcome-only records can be joined within their own release domain. Keep these separate from regular-season V3. If inputs remain unavailable, report exact missing paths and preserve the frozen release.


## Night beginning December 18 — opening checkpoint

[Nightly plan](NIGHT_20261218.md) recorded before analysis. [Postseason recovery and reproduced audit](POSTSEASON_RECOVERY_20261218.md) completes N18-1 and N18-2a. Original Drive receipt/parameters/training/holdout/schedules match declared hashes. All119 test predictions and outcomes match, with zero maximum error. Three tests/four rejection scenarios pass. Candidate margin MAE13.1868 vs13.5321, total14.0693 vs13.8962, win Brier.243390 vs.244856. Expected55.64 away wins vs46 actual. Descriptive high-probability band has6/16 wins vs10.61 expected. No prospective games or operational change. All broad B1–B5/B8 statuses remain Partial, B6/B7 Pending.

- [x] N18-1 Recover original postseason receipt, held-out predictions and pinned outputs.
- [x] N18-2a Reproduce119 predictions/outcomes and season calibration diagnostics.
- [x] N18-2b Recover .local_archive/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip (01d618…247) plus source response/receipt pairs and independently reproduce the archived feature inputs without fitting. If unavailable, advance declared season calibration uncertainty. Keep N18-3 pregame screening open.


## December 18, 23:00 Central — N18-2b source and feature parity

[Full evidence](POSTSEASON_FEATURE_PARITY_20261218.md). Exact model-only R13 archive recovered and hash verified. All160 original source response/receipt pairs validated. Ten regenerated schedules are field-identical to saved Windows CSVs (CRLF/LF byte distinction retained). All393 inputs match:274 training/119 holdout, maximum feature error1.60e−13. No candidate fitting or new evaluation games. Four focused tests pass, full result JSON byte-identical on replay. Independent historical capture remains unresolved. B1–B5/B8 Partial, B6/B7 Pending.

- [x] N18-2b Recover and validate exact source-to-feature chain.
- [x] N18-2c Quantify the original win calibration gap by held-out season, with uncertainty and leave-one-season-out sensitivity. Preserve all119 games and original bins, no optimized thresholds or refit. Keep N18-3 pregame screening open.


## December19 midnight — N18-2c calibration uncertainty

Continuing the night beginning December18. [Evidence and methods](POSTSEASON_CALIBRATION_UNCERTAINTY_20261219.md). On119 original held-out games, overprediction remains+8.10pp, with within-season paired bootstrap95%[−.64,+16.69]pp. All three seasons have positive point gaps. Leaving out2025 reverses Brier gain to−.006515 over80 games. The original high band has1/6,3/7,2/3 wins by season. No refit or prospective admission. Five tests and deterministic replay passed. Broad statuses unchanged.

- [x] N18-2c Season calibration uncertainty, preserved bins and leave-one-season-out sensitivity.
- [x] N18-2d Audit neutral-site and homeAway metadata and matchup composition for the same119 original postseason events, establishing classification coverage before segmented calibration. Preserve unknowns, outcomes and fixed bins. No threshold optimization or refit. Continue N18-3 pregame screening.


## December19,01:00 Central — N18-2d site/orientation composition

Continuing the December18 night plan. [Full evidence](POSTSEASON_SITE_COMPOSITION_20261219.md). All119 source/schedule homeAway and neutral flags agree.108 neutral games have candidate/base Brier.251525/.245449;11 non-neutral games.163520/.239040. The non-neutral stratum carries the pooled Brier point gain. All16 high-probability forecasts are source-neutral. Two source-site/venue correspondences retained as review cases; no labels corrected. Six tests and exact replay pass, zero new prospective admissions. Broad statuses unchanged.

- [x] N18-2d Site metadata/orientation coverage and descriptive segment calibration.
- [x] N18-2e Audit site and nominal orientation composition in274 original training games against119 holdout games, using fixed source metadata and parameters to assess baseline population shift. No refit or chronological calibration claim. Continue N18-3 pregame screening.


## December19,02:00 Central — N18-2e training/holdout composition

Continuing December18 night. [Full evidence](POSTSEASON_TRAIN_HOLDOUT_COMPOSITION_20261219.md). All393 source/schedule site and orientation matches verified. Neutral share falls96.35% to90.76%. Training-rate standardization reference47.01% vs47.45% training/38.66% observed holdout. Mix contribution−.432pp, within-site−8.358pp; both conditional intervals include zero. Non-neutral mean away SRS difference changes−2.18 to−9.37. Fixed holdout AUC.5435 neutral/.9167 non-neutral (11 games/3 wins), descriptive. No new training predictions or fit. Six tests/exact replay passed. Broad statuses unchanged.

- [x] N18-2e Observed training/holdout site composition and baseline standardization.
- [x] N18-2f Quantify uncertainty/season sensitivity for fixed neutral-site win discrimination and compare with archived SRS ordering as an outcome-only benchmark. No tuning or refit. Continue N18-3 pregame screening.


## December19,03:00 Central — N18-2f neutral discrimination

Same December18 night. [Full evidence](POSTSEASON_NEUTRAL_DISCRIMINATION_20261219.md). On108 neutral held-out games (43 wins/65 losses), fixed candidate AUC.543470 [.432916,.651887], SRS.541682, paired gain+.001789 [−.003220,+.007156]. Candidate improves10 and worsens5 of2795 dependent win/loss comparisons. Omitting2025 reverses point gain. Six focused tests, independent U-statistic check and exact replay pass. No new forecasts or prospective admission. Broad statuses unchanged.

- [x] N18-2f Neutral-site rank uncertainty and season sensitivity against archived SRS.
- [x] N18-2g Audit original119-game held-out margin and total residuals by source site and season, paired against SRS/PFPA with uncertainty. No refit, new probabilities or model changes. Continue N18-3 pregame screening.


## December19,04:00 Central — N18-2g point residuals

Same December18 night. [Full evidence](POSTSEASON_POINT_RESIDUALS_20261219.md). Neutral margin MAE gain+.6418 [−.0127,+1.2726], non-neutral−2.5661 [−4.0826,−1.1591]. Total candidate gains negative for both groups (−.0756/−1.1299). Neutral margin worsens in2025; removing the2023 non-neutral outlier does not restore that subgroup gain. Five tests, exact stored-loss reconciliation and byte-identical replay passed. No new forecasts or prospective admissions. Broad statuses unchanged.

- [x] N18-2g Site/season margin and total residuals against original baselines.
- [x] N18-3a Recover original2026 postseason forecast/receipt archives, particularly20261218T200049Z_e77ffa13 documented by the adjacent refresh handoff. Inspect original identities, quote/feature/forecast clocks and outcome-only coverage. No live line refresh, reconstructed historical forecasts or automatic admission. Record exact missing artifacts. Same December18 night plan.


## December19,05:00 Central — N18-3a archived2026 forecast receipts

Same December18 night. [Full evidence](POSTSEASON_2026_RECEIPT_RECOVERY_20261219.md). Recovered original run20261218T200049Z_e77ffa13 and linked raw capture. Fifteen selected forecast file hashes, native response hash and250 unique quote IDs reconcile to418 offered model rows. Preserve420 rows:71 vectors (70 Shadow/1 OU) over35 confirmed games,276 no-probability and73 unscored rows. Recorded scoring precedes all35 starts; feature receipt remains retrospective, no new validated prospective/performance admission. Six paper rows represent opposite sides of3 games. Dec15 origin folder located. Five tests/exact replay passed. Broad statuses unchanged.

- [x] N18-3a Recover original2026 forecast/capture and audit identity, clock and coverage lineage.
- [x] N18-3b Authenticate Dec15 v4 original receipt and six linked paper sides, preserving exact forecast/quote clocks, lines/prices and physical-game deduplication. Report missing native capture/dependency evidence. No actual cash inference. Close with a once-counted reconciliation of the December18 night plan.


## December19,06:00 Central — December18 night close

[Paper-origin audit and overnight reconciliation](POSTSEASON_PAPER_ORIGIN_CLOSE_20261219.md). N18-3b matches all6 saved paper sides to3 Dec15 physical-game forecasts,42 value fields and native prices. Recorded score22:45:02UTC precedes each linked start; feature receipt remains retrospective. Five closing tests pass, exact replay.45 focused test methods reported across nine checkpoints; no full application-suite claim. All eight earlier checkpoints completed with verified commits. No missed/failed checkpoint identified for this night.

Opening priorities reconciled: original sources recovered,393 feature inputs reproduced (274 train/119 holdout),119 predictions/outcomes independently reproduced, calibration/site/mix/rank/point diagnostics completed, and Dec18 forecast/capture plus Dec15 paper origins authenticated. These are overlapping diagnostics, not additive validation samples. Zero new independently qualified prospective/performance admissions. Broad B1–B5/B8 Partial, B6/B7 Pending. No promotion or operational change.

- [x] N18-3b Authenticate original Dec15 v4 receipt and six paper-side links.
- [x] Close the December18 night plan with once-counted results, evidence and blockers.
- [x] Recover Dec15 actual-phase schedule SHA256456f8dfae41886df54a564dcc1119ef291bd20af220daf17e7f0f8c1393ea580 and raw final-source receipts; check independent timing for preserved forecast inputs. Continue new pregame evidence screening without line retrieval or retrospective forecast replacement.


## Night beginning December19 — opening source-lineage checkpoint

[Night plan](NIGHT_20261219.md) recorded before analysis. [Exact Dec15 schedule/source audit](DEC15_ACTUAL_PHASE_LINEAGE_20261219.md) recovers hash456f8d…580 and35 receipt-matching raw responses.819 identities preserved. Compatibility alters only58 season_type cells, preserving every actual phase separately.76 prior-event sources match152 saved score fields; all48 targets retain blank scores. Raw observations are15m46s after declared cutoff.44 retained/source starts differ, all still before cutoff. Five focused tests and byte-identical replay pass. No new model/performance/prospective admission.

- [x] N19-1 Recover exact actual-phase schedule and original raw source receipts.
- [x] N19-2a Reconcile original phase/input/source fields and retained clocks.
- [x] N19-2b Independently reproduce48 Dec15 target feature rows from exact compatibility input and R13 archive, checking raw slope/PFPA/Z and feature receipt counts without fitting. Keep prior historical393-row replay closed. Continue N19-3 new pregame evidence screening.


## December19,23:00 Central — N19-2b and new-packet feature drift

[Feature replay and attribution](DEC15_FEATURE_PARITY_AND_DRIFT_20261219.md). Same December19 night plan. Exact Dec15 R13 replay matches48 target rows/144 numeric cells, maximum error5.96e-14 and full431-row receipt. Original strict timing rejects later-observed input. New Dec19 run20261219T130003Z_c48912d6 recovered11 selected files,10 payload hashes and4 source-receipt hashes match. Its823-row input adds4 Week13 games to819 retained IDs. Fixed code reproduces48 new target features; deleting those4 additions restores original48 values (max5.85e-14). Slopes/Z change48/48,PFPA6/48; source capture follows retained Dec15 cutoff. Retained clocks are preserved;65 start strings/44 instants differ.

Twelve focused tests and three byte-identical JSON replays pass. An initial incorrect unchanged-PFPA test expectation was corrected after independent CSV inspection. No probability fitting, new performance games or prospective admission. Full application suite not claimed. Broad B1–B5/B8 Partial,B6/B7 Pending. Standing detailed reporting remains in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] N19-2b Original48 Dec15 target feature/receipt parity.
- [x] N19-3a Discover and screen saved Dec19 pregame packet.
- [x] N19-3b Attribute feature drift to4 added prior games under fixed R13 code; preserve later-capture limitations.
- [x] N19-3c Recover original Dec19 all.csv,frozen_output.json,event_audit.json and native capture20261219T130007Z_7bc66d. Audit forecast/support/quote IDs and exact feature/quote/score/start chronology, retaining48 cohort/39 board/34 receipt-scheduled/35 confirmed denominator distinctions. No live lines, inferred probabilities, retrospective replacement forecasts or canonical-ID overwrites. N19-4 overnight reconciliation remains pending.


## December20 midnight — N19-3c native quote/forecast audit
Same night beginning December19. [Original forecast/native audit](DEC19_FORECAST_NATIVE_20261220.md) verifies390 rows against234 native quotes/39 offered events, original raw body and receipt hashes.69 vectors (68 Shadow/1 OU) cover34 confirmed listed games;268 rows have no probability,53 remain unscored.35 confirmed cohort games include unlisted BYU–Georgia. All390 recorded quote/receipt/score/start chains pass;34 confirmed starts match retained ESPN starts. Retrospective feature cutoff persists, zero new performance/prospective admission.

Safe frozen-to-ledger reconciliation identifies140 explicit enrichment fields across50 pending-opponent rows (50 odds/40 lines/50 statuses), all still unscored with blank probabilities; remaining safe fields agree. Six focused tests and byte-identical replay pass. No probability recomputation, fitting, outcomes, cash inference, modeldata or authority changes. Broad statuses unchanged.

- [x] N19-3c Original Dec19 forecast/support/native quote/clock lineage.
- [x] N19-3d Inspect pinned R13 probability definitions and archived feature-to-forecast mappings; independently reproduce69 supported Dec19 vectors without fitting, gate expansion, missing-value substitution or scorer entry-point side effects. Preserve321 remaining rows and original authorization; report exact missing dependencies. N19-4 closing reconciliation remains pending.


## December20,01:00 Central — N19-3d supported probability replay
Same December19 night. [Replay evidence](DEC19_PROBABILITY_REPLAY_20261220.md) independently reproduces69 saved vectors/207 cells:68 Shadow vectors over34 physical games max error2.22e-16;1 legacy half-point Under vector exact. All321 missing-probability rows untouched. Original R13 archive/source and three frozen dependency hashes verified.32 whole-line Shadow vectors retain push probabilities. Six focused tests and byte-identical replay pass. Scratch originals recovered from saved Library/Drive after maintenance. No fitting, expanded gates, new performance/prospective admission or operational changes. Broad statuses unchanged.

- [x] N19-3d Reproduce69 supported Dec19 vectors from pinned original probability definitions.
- [x] N19-3e Quantify fixed-Dec19-quote Shadow probability sensitivity to Dec15 versus Dec19 raw slope inputs for the same34 supported games. Recover original Dec15 features, retain frozen parameters/quotes/forecasts, and label counterfactual retrospective source sensitivity. No outcomes, recalibration, refit, gate expansion or prospective replacement. N19-4 overnight reconciliation remains pending.


## December20,02:00 Central — N19-3e fixed-quote feature sensitivity
Same night beginning December19. [Probability sensitivity](DEC19_FEATURE_PROBABILITY_SENSITIVITY_20261220.md) compares original Dec15/Dec19 raw slopes at fixed Dec19 quotes for34 supported Shadow games. Mean absolute away-cover change0.048617pp,median0.020278pp,max0.572845pp (Stanford–Oregon State). Three games exceed0.1pp,one0.5pp,none1pp; whole/half-point mean absolute changes0.076857/0.023515pp. Max push change0.000643pp. Current saved-vector parity2.22e-16;321 missing rows unchanged. Six focused tests and byte-identical replay pass. Counterfactual retrospective sensitivity only;zero outcome/performance/prospective additions or operational changes. Broad statuses unchanged.

- [x] N19-3e Fixed-Dec19-quote probability sensitivity to original feature endpoints.
- [x] N19-3f Decompose individual/joint effects of4 added prior games using all16 inclusion subsets, same34 quote pairs and frozen feature/Shadow mathematics. Recover exact Dec19 model_input.csv/hash;preserve phase/cutoff/original forecast authority. Deterministic source attribution only;no outcomes,refit,promotion or live lines. N19-4 overnight reconciliation remains pending.


## December20,03:00 Central — N19-3f four-game source attribution
Same December19 night. [All16 subset analysis](FOUR_GAME_SOURCE_ATTRIBUTION_20261220.md) reconstructs819–823 input/431–435 feature rows and544 dependent game vectors on the same34 fixed quote pairs. Source mean absolute away-cover Shapley contributions:Boise–Colorado State0.004833pp,Oregon State–Fresno0.038096pp,Texas State–Utah State0.016412pp,San Diego State–Washington State0.002642pp. Contributions can cancel. Oregon State–Fresno supplies−0.569582pp of Stanford–Oregon State's−0.572845pp endpoint change. Max joint-minus-singletons interaction0.001368pp;efficiency residual8.67e-19. Endpoint feature parity<5.86e-14;current saved probability parity<6.11e-16. Six focused tests and full deterministic replay pass. Zero new performance/prospective admissions or operational changes; broad statuses unchanged.

- [x] N19-3f Individual/joint attribution across all16 source-inclusion subsets.
- [x] N19-3g Decompose original raw-slope probability contribution versus the same frozen key-aware market anchor at zero slope shift on34 fixed Dec19 quote pairs;compare magnitude with measured source sensitivity. Preserve push treatment,near-zero states,original forecasts and all authority. Retrospective fixed-parameter diagnostic only;no calibrated uncertainty,eligibility change,outcomes or refit. N19-4 overnight reconciliation remains pending.


## December20,04:00 Central — N19-3g market-anchor decomposition
Same December19 night. [Fixed34 anchor analysis](SHADOW_MARKET_ANCHOR_20261220.md) finds mean absolute current slope contribution0.552956pp versus source change0.048617pp. Median per-game source/contribution ratio6.56%. Source change exceeds current contribution in3/34 games;2 direction reversals relative to anchor (Baylor–Missouri,Stanford–Oregon State). All3 cases are whole-point. Anchor decisive no-vig identity error<3.86e-14,current saved error2.22e-16. Six tests,near-zero states and exact replay pass. Within-model retrospective decomposition only;no independent market-performance or uncertainty claim,new outcome/prospective evidence or authority change. Broad statuses unchanged.

- [x] N19-3g Frozen slope contribution versus same key-aware zero-shift market anchor.
- [x] N19-3h Screen newly saved Dec20 original NCAAFB packets and independent feature/training receipts in connected daily/source archives and saved project files. Only new original evidence;no repeated completed audits or inferred historical possession. Record exact search coverage/missing evidence and prepare once-counted6AM reconciliation. N19-4 overnight close remains pending.


## December20,05:00 Central — N19-3h new-source screen and manual export
Same December19 night. [Bounded search/manual export audit](MANUAL_EXPORT_SCREEN_20261220.md) checks4 daily folders,40 source files,59 native-capture folders and documented Drive/Library title queries. NoDec20 packet or independent timing receipt located within bounds; broader Library retry returns100 at cap and surfaces previously unexamined Dec19 manual CSV/JSON.400 rows/40 labels,81 populated probabilities (80 Shadow/1 totals),319 missing.35 Listed labels/71 populated rows;5 If played/10 populated Shadow rows.7600 safe fields match across exports. Manual prices explicitly time-unverified;selected exports lack exact UTC/identity receipt fields. Five focused tests and byte-identical replay pass; no numerical model replay,new outcome/prospective admission or authority change. Broad statuses unchanged.

- [x] N19-3h New-source/timing screen and newly located manual export integrity/coverage.
- [x] N19-3i Replay80 manual Shadow vectors and1 totals scalar/gate from their own stored inputs and pinned original definitions. Preserve70 Listed/10 If played Shadow vectors,319 missing rows and unknown timing/identity. No feature-lineage/prospective claim or native-time substitution. Then complete once-counted6AM reconciliation;N19-4 close pending.


## December20,06:00 Central — December19 overnight close
[Manual replay and full-night reconciliation](MANUAL_REPLAY_OVERNIGHT_CLOSE_20261220.md) reproduces all81 populated manual rows/243 win,push,EV cells exactly (80 Shadow/1 totals),preserving70 Listed/10 If played Shadow rows and319 missing rows. Five closing tests/exact replay pass. Opening plan and8 prior checkpoint commits retrieved/SHA-matched;9 checkpoints/57 focused test methods recorded once. No missed/failed/unverified prior checkpoint identified. Connector lacks parent lists;no separate ancestry-API assertion. No full-suite/CI-pass claim.

Night priorities complete within scope:original819-row source/phase chain and48 feature targets;native390-row/69-vector quote/model chain;34-game fixed-quote sensitivity/all16 source subsets/anchor diagnostics;manual400-row export and81-row replay. Mean source effect0.048617pp,max0.572845pp;2 anchor-direction reversals. Overlapping cohorts/counterfactuals are not additive validation samples. Zero new outcome/prospective/cash evidence;all timing/domain limitations and broadB1–B5/B8 Partial,B6/B7 Pending remain.

- [x] N19-3i Manual81-row numerical replay with missing/conditional/timing states preserved.
- [x] N19-4 December19 night once-counted reconciliation and closing evidence/tests/sync checkpoint.
- [ ] Carry-forward:recover related manual XLSX/HTML and original writer/input receipts;map stored features/matchup identity to checksum-pinned source inputs and inspect explicit timing evidence. Preserve35 Listed/5 If played,319 missing probabilities and unknown observation times;no metadata-as-capture or native-clock substitution. Screen newly saved originalDec20 packets separately. No operational authority change.


## December20 night opening — manual formats and raw-feature lineage
[Night plan](NIGHT_20261220.md) recorded before analysis at7d0021f074365fe983705b2d04dc45ef837751f1. [Opening evidence](MANUAL_RELATED_LINEAGE_20261220.md) recovers original XLSX/HTML,with400rows each and7600/9200 safe field comparisons matching manual JSON. All40 labels uniquely join original Dec15 after rank/whitespace cleanup;slopes match<4.35e-14,PFPA exact. All40 Z values differ,max0.000487129. Manual implied scale2.2823689481335143 versus original2.28339405356292. Predefined423-row displayed-target candidate gives2.304236247238529 and is rejected. Writer/timing receipt not located in bounded title/name searches. Six focused tests and two exact JSON replays pass;no new performance/prospective or authority change.

- [x] N20-1a Original related XLSX/HTML recovery and safe-field parity.
- [x] N20-2a Exact-label/raw slope/PFPA lineage.
- [ ] N20-1b/N20-2b Recover original writer/reference population and receipts;verify documented Z recipe against manual scale,without fitted substitution or original-Z overwrite.423-row candidate is not an explanation. If blocked,advance newDec20 source screen.
- [ ] N20-3 Screen newly saved originalDec20 packets/independent timing evidence.
- [ ] N20-4 Continue checkpoint evidence/tests/sync and6AM once-counted reconciliation.

## December20,23:00 Central — N20-3a newly saved archive screen

Same night beginning December20; checkpoint analysis completed at23:10 Central (December21 05:10UTC). Parent698a6a2984942dce27684f264d61e74ce0b03de1. [Archive evidence](NEW_ARCHIVE_SCREEN_20261220.md). Extended bounded writer/reference searches did not recover the manual normalizer; advance independent N20-3 as already planned. Newly visible daily root entries now include Dec20 and separate Phase6/7 packets. Exact Dec20 receipt binds4 selected payloads:350 rows/35 event IDs,71 populated vectors(70 frozen Shadow/1 existing OU),276 no-probability,3 unscored.48 features are byte-identical to Dec19. Separate unreviewed P7 lock binds204 contracts/34 event IDs and calibration artifact;408 stored raw/calibrated vectors satisfy bounds/sums. All204 recorded quote/receipt/base-score/candidate-score/seal/start orders pass;34 review states remain pending. This is stored metadata/integrity evidence,not independent possession or model/training/native-capture verification.33 event IDs overlap;Texas–Wake Forest has conflicting provider IDs and is not merged. Zero new performance games,prospective admissions or model fits.

Five focused tests,including6 receipt/payload corruption subcases,pass;deterministic JSON replay byte-identical. Safe aggregates,source manifest and isolated audit utility retained. No full-suite/CI-pass claim. No changes to original probabilities,gates,tiers,sizing,operational authority or modeldata. BroadB1–B5/B8 Partial,B6/B7 Pending.

- [x] N20-3a Recover newly saved Dec20 daily/P7 lock/review payloads;verify selected hash bindings,coverage and recorded clocks without adopting reported performance.
- [ ] N20-1b/N20-2b Manual writer/reference-population receipt remains unresolved;retry only newly identified original evidence,without fitting a replacement scalar.
- [ ] N20-4 Continue checkpoints and6AM once-counted reconciliation. No missing/failed checkpoint identified so far this night;future hourly/closing runs not yet verified.
- [ ] N20-3b NEXT:recover exact P7 code,linked P6 model/receipt and native capture20261220T034307Z_5c3efd;verify dependency identity,feature/training/quote/seal lineage read-only. Recover P7 referenced training bytes where available. Resolve Texas–Wake Forest provider crosswalk before an outcome join. Keep prior paired analyses closed and recorded probabilities unchanged. Daily capture20261220T130010Z_3a589b remains a separate pending audit.

## December21,00:00 Central — N20-3b1 exact dependencies/native prices

Same night beginning December20,parent30c1f9f7a4ed954985b30396fbd70ad67561c3d5. [Dependency audit](P7_DEPENDENCY_NATIVE_20261221.md). Recovered23 selected saved originals. P7 lock matches P6 model916c190…461 and verified receipt03804f…257;parent receiptfd46d8…491 and3 selected parent payloads bind48 features/823 inputs.6 native response bodies pass hashes,lengths and Date/Age checks. All204 committed contracts/34 IDs match original native IDs,prices,lines,starts and source clocks. Stored model has2851 unique support keys across2015–2019/2021–2022,weeks8–16;construction/timing unverified. Earlier same-label receipt differs in3 code and3 output hashes despite identical model bytes;do not substitute it.

Six focused tests,5 dependency corruption subcases and byte-identical replay pass. Initial EVEN price-token parsing issue corrected with tested EVEN=+100 equivalence;original bytes unchanged. No full-suite/CI-pass claim. Zero new outcome/prospective admissions. B1–B5/B8 Partial,B6/B7 Pending. No probability,model,authority or cash changes.

- [x] N20-3b1 Recover and bind exact P6 model/receipt,parent selected dependencies and204 native quotes.
- [ ] N20-1b/N20-2b Manual writer/reference-population receipt remains unresolved.
- [ ] N20-4 Continue checkpoints/tests/sync;6AM once-counted reconciliation pending.
- [ ] NEXT N20-3b2 Recover exact checksum-named P6/P7 source code and P7 training dependency bytes;inspect construction before new model-math replay. Preserve distinct execution receipts. If source code remains unrecovered,advance separate saved daily capture20261220T130010Z_3a589b audit. No new fitted substitute,probability imputation,live lines or repeated paired analyses. Texas–Wake Forest provider crosswalk and independent temporal attestation remain open.

## December21,01:00 Central — N20-3c daily native-source audit

Same December20 night,parent8acccaeed46545d211fd53ab364c09ba70cb942c. [Full daily evidence](DEC20_DAILY_NATIVE_20261221.md). N20-3b2 new bounded GitHub/default-branch,Drive andLibrary hash/input-name searches did not recover source/training bytes;advance planned daily-native fallback.11 saved capture files recovered.4 raw bodies pass hashes,lengths and Date/Age clocks;210 extracted quotes and all350 model rows/35 event IDs match native keys/values and recorded prestart chains.279 missing-probability rows preserved;71 populated rows unchanged. All350 select attempt0004 snapshot13:00:04UTC. All4 attempts span12:55:06–13:00:04(298sec);manifest zero-skew selected-board summary must not be applied to all attempts. No manifest/source overwrite or implementation-defect claim.

Five focused tests,2 payload-corruption subcases and byte-identical replay pass. No full-suite/CI-pass claim. Zero new outcome/prospective admissions or model/authority/cash change. B1–B5/B8 Partial,B6/B7 Pending.

- [x] N20-3c Exact saved daily quote/source/clock audit,with selected-versus-all-attempt timing populations explicit.
- [ ] N20-1b/N20-2b Manual writer/reference-population receipt remains unresolved.
- [ ] N20-3b2 Source code/training construction remains unresolved;no fitted replacement.
- [ ] N20-4 Continue checkpoints/tests/sync and6AM once-counted close.
- [ ] NEXT N20-3b3 Inspect original saved P7 legacy.txt,golden.txt,evaluation.json for exact code/training dependency locations/provenance. Do not adopt/rerun their reported paired performance. Recover only exact hash-matching sources if found;otherwise record precise blockers and continue independent new evidence. Independent temporal attestation and Texas–Wake Forest crosswalk remain open.

## December21,02:00 Central — N20-3b3 provenance inspection and diagnostic plan

Same December20 night. Saved P7 legacy.txt,golden.txt,evaluation.json recovered and inspected for dependency provenance. Evaluation hash matches P7 lock;none contains64-hex source/training hashes or source-code locations. Golden report describes November2 fixture NCAAFB_20261102,not a P7-specific test;legacy transcript reports227 historical tests,not tests executed this run. These reports are not adopted as independent P7 validation.

Plan addition N20-3b4 before analysis:using only pinned original forward.csv and lock,quantify stored calibrated-minus-raw win/push/loss displacement by market on34 event IDs/204 contracts. Include all stored pairs;no probability filling,model fitting,source-code reconstruction,outcome scoring or eligibility change. Baseline is each exact same-quote raw stored vector. Check complementary opposing sides/push coherence and describe magnitudes with mean/median/max,not confidence intervals for predictive benefit. Expected deliverable:aggregate displacement/coherence tables,exact evidence,isolated audit/tests. Missing code/training/timing continues to block validation,not this explicitly retrospective prediction-only diagnostic. All existing frozen authority remains unchanged.

## December21,02:00 Central — N20-3b3 provenance and N20-3b4 stored displacement

Same December20 night;diagnostic plan recorded before calculation at25d9bce3cffeb353a41a7af836097f0e93ff33cc. [Full evidence](P7_STORED_DISPLACEMENT_20261221.md).3 saved reports inspected:evaluation hash matches lock;none supplies original code/training hashes or locations. Golden fixture isNov2/9 outputs;legacy227-test transcript is historical reporting,not this run's validation. No old performance metrics adopted.

On original204 contracts/34 IDs,use canonical AwayML/AwaySpread/Over to avoid side double-counting. Mean absolute raw→calibrated win shift0.802137/0.641976/2.386536pp;max2.068979/2.037667/4.748653pp.29/34Total canonical shifts exceed1pp. Opposite-side win/loss/push residual0 inboth states. Fixed stored-vector diagnostic only;no model math,accuracy,refit or new outcome/prospective admission.5 focused tests,2 corruption subcases and exact replay pass. Full-suite/CI-pass not claimed. BroadB1–B5/B8 Partial,B6/B7 Pending.

- [x] N20-3b3 Saved report dependency/provenance inspection.
- [x] N20-3b4 Same-quote stored calibration displacement/coherence diagnostic.
- [ ] N20-1b/N20-2b Manual writer/normalization receipt andN20-3b2 exact source/training construction remain unresolved.
- [ ] N20-4 Continue checkpoints and6AM once-counted reconciliation.
- [ ] NEXT N20-3b5 Check necessary storedML/Spread nesting constraints on34 exact IDs,raw/calibrated separately,at original signed spreads andpush conventions. Structural retrospective diagnostic only;no model repair,new probabilities,accuracy claim or operational authority. Continue source/training recovery when new evidence appears.

## December21,03:00 Central — N20-3b5 necessary ML/Spread nesting

Same December20 night,parent9db0777781152f45787c591ef1a570c8d9634884. [Full nesting evidence](P7_ML_SPREAD_NESTING_20261221.md). Original34 IDs/68 canonical AwayML/Spread contracts,raw/calibrated separately.12negative/22positive handicaps,18integer/16half lines. Bothstates0/34 violations at1e-10 probability tolerance. Median slack10.197366→10.368017pp;minimum approximately0 inUSC−1–OleMiss. Push-aware containment passes;cal residual−1.39e-15pp is floating-point scale. Necessary event nesting only,not full joint oraccuracy validation. Zero new outcome/prospective evidence.7 focused tests,2 corruption subcases,independent enumerated-margin oracle andexact replay pass. No full-suite/CI-pass claim orauthority changes.

- [x] N20-3b5 Stored raw/calibrated ML/Spread necessary nesting with push mass.
- [ ] N20-1b/N20-2b manual writer/reference receipt andN20-3b2 exact source/training construction remain unresolved.
- [ ] N20-4 Continue checkpoints/sync and6AM once-counted close.
- [ ] NEXT N20-3b6 Inspect connected development branch inventory/source-package pointers for exact hash-named P6/P7 source/training originals,beyond prior default-branch-only searches. No branch mutations orapplication changes. If no source lead emerges,advance integer-lattice/push-support structural checks on fixed stored vectors;no new fitted implementation,joint-feasibility certification oraccuracy claim. Independent timing/Texas–Wake Forest crosswalk remain open.

## December21,04:00 Central — N20-3b6 branch sources and training populations

Same December20 night,parent9078fb9d39d1306706a5ef7c18e67d668a87f471. [Full source recovery](P7_BRANCH_SOURCE_RECOVERY_20261221.md). First100-branch page reveals P6/P7/matched development branches. P7 source3texts andP6 manifest correspond exactly to runtime hashes underexplicitCRLF-only representation;retrievedLF hashes differ. P6 core/check/report do not match pins underLF/CRLF/BOM variants;do not substitute.12 historical source CSV hashes match manifest. Authenticated P6/P7 ledgers reconcile415/858/1306 earlier-year training counts;2024/25 event sets agree(443/448). No full tuple-digest,feature construction orhistorical timing certification;source modules not executed.

6 focused tests,6 module syntax parses andbyte-identical replay pass. No old branch test/performance claims adopted,no full-suite/CI-pass claim.0 new outcome/prospective evidence. BroadB1–B5/B8 Partial,B6/B7 Pending;no authority changes.

- [x] N20-3b6 Branch source/package discovery,P7 text-representation proof,12 pinned input recovery andtraining-population mapping.
- [ ] N20-3b2 remains Partial:exact P6 runtime bytes andordered training-tuple hashes unresolved.
- [ ] N20-1b/N20-2b manual writer/reference-population receipt remains unresolved.
- [ ] N20-4 Continue checkpoints/sync and6AM once-counted close.
- [ ] NEXT N20-3b7 Advance approved fixed34 P7 integer-lattice/push-support checks(half-point zero push,integer-score identities,no-tie ML). No source/model repair ornew probabilities. Continue exact P6 runtime recovery onlyfromnew original archive/worktree leads. Independent timing/Texas–Wake Forest crosswalk remain open.

## December 21,05:00 Central — N20-3b7 integer-score/push support

Same December 20 night,parent5c57e7af1af060e62156027dad0f256c7ac3e7e3. [Full integer-support evidence](P7_INTEGER_PUSH_SUPPORT_20261221.md). All2,851 pinned score tuples pass integer/parity/nonnegative/no-tie checks. On34 games/102 canonical contracts in both states,34ML,16 half-point spreads and21 half-point totals retain zero push. All18 integer spreads and13 integer totals retain positive push with possible support equality. Spread median push4.223914%→4.390148%;Total2.269221%→2.458440%. Stored levels,not observed calibration. Necessary checks only;no full joint/accuracy certification. Seven focused tests,two corruption cases,enumerated oracle andexact replay pass. Zero new outcome/prospective admissions;authority unchanged.

- [x] N20-3b7 Fixed34 integer-score/push-support diagnostic.
- [ ] N20-3b2 exact P6 runtime/full training tuples andN20-1b/N20-2b manual writer/reference population remain unresolved.
- [ ] NEXT N20-4 at6AM:screen only newly saved original source/timing evidence;then once-counted December20 night reconciliation of opening plan,verified commits/results/tests/limits. Flag missing/failed/unverified runs andcarry exact blockers forward. No repeated completed analysis,overlap-as-sample-growth ornew probabilities. Independent timing/Texas–Wake Forest crosswalk remain open.

## December21,06:00 Central — December20 overnight close

[Closing analysis and once-counted reconciliation](OVERNIGHT_CLOSE_20261221.md). Opening plan7d0021f andeight prior research commits/reports/test sources/aggregates retrieved andSHA-matched.47 focused methods recorded once;not rerun atclose. Closing numerical/document assertions pass. Daily/P7 roots show10/5 unchanged named entries;bounded new-source Drive/Library screens return0 after a corrected Drive filter. One read retry andone local packet-size issue resolved;no missing/failed/unverified prior checkpoint remains. No full-suite/CI-pass orparent-list ancestry claim.

Opening priorities:related400-row formats and40-label slope/PFPA lineage complete;40 Z differences/normalizer receipt unresolved. Daily350 rows/210nativequotes andP7 204contracts/34IDs authenticated;P7 sourceCRLF correspondence,12 inputs and415/858/1306 prior-population counts verified. Three P6 runtime modules andfull training tuples remain unresolved. StoredP7 mean absoluteML/Spread/Total changes0.802137/0.641976/2.386536pp;29/34 totals exceed1pp. Nesting/integer-push checks findno contradictions butdo not prove calibration/fulljoint validity. Zero new outcome/prospective/cash evidence ormodel fits. BroadB1–B5/B8 Partial,B6/B7 Pending.

- [x] N20-4 December20 night checkpoint/test/evidence synchronization and6AM reconciliation.
- [x] Nine run records including this close;count8 earlier research checkpoint test totals once.
- [ ] Carry forward N20-1b/N20-2b original manual writer/reference population/timing receipt,andN20-3b2 exact P6 runtime bytes/full training tuples.
- [ ] NEXT:recover a new original manual writer/reference-vector receipt ormatching P6 runtime archive;verify pins before replay. Inspect newly saved sealed scoreboard/source receipts when available,retaining pending/unverified states. No probability imputation,promotion,new model fit,operational change orrepeated completed analysis. Independent timing andTexas–Wake Forest provider crosswalk remain open.


## Night beginning December21 — opening plan

[December21 night plan](NIGHT_20261221.md) recorded before analysis. Continue the December20 verified close without repeating completed work. N21-1 new original writer/runtime recovery;N21-2 new sealed scoreboard/source evidence;N21-3 supported incremental evaluation only when inputs permit;N21-4 tests/sync and6AM reconciliation. Exact hashes,original probability/quote/support states andfrozen authority preserved. Broad B1–B5/B8 Partial,B6/B7 Pending.

## December21 night,22:00 Central — N21-2a new original scoreboard

The [night plan](NIGHT_20261221.md) was recorded before analysis at52b84f4e8396a4d00ddf514be213f547221c6a6a. [Opening evidence](NIGHT_OPEN_SCOREBOARD_20261221.md). New daily-root entries15 versus10;modified-name/Library writer/runtime searches return0 within bounds,butenumeration recovers new Dec21 original run.4 files recovered;parent/source hashes agree. Original13:00:04.471947UTC scoreboard has47 events,9 finals/38scheduled;all34 locked P7 games arepresent withmatching participants/starts andremain pending.9 finals areoutside cohort. Observation is2h59m55.528s beforefirststart,not current status atnight.0new outcome/prospective admissions;no metrics invented.

6 focused tests,4 corruption subcases andbyte-identical replay pass. No full-suite/CI-pass claim. Existing source/runtime/training/manual normalization/timing/crosswalk blockers remain explicit;authority unchanged. BroadB1–B5/B8 Partial,B6/B7 Pending.

- [x] N21-1 bounded new original source search;no matching writer/runtime receipt recovered.
- [x] N21-2a original Dec21 scoreboard/34-game identity/clock readiness.
- [ ] N21-2 later authenticated target observations andN21-3 supported incremental evaluation remain open.
- [ ] N21-4 continue checkpoints/tests/sync and6AM reconciliation.
- [ ] NEXT N21-2b inspect new postseason context report/receipt/source-observation JSONs for explicit pregame covariate timing andexact original-ID links. New model labels remain unreviewed;no feature/model application orreported-performance adoption. Seek later sealed scoreboard receipts independently when available.

## December21 night,23:00 Central — N21-2b context integrity

[Context audit](CONTEXT_INTEGRITY_20261221.md).20 saved files recovered;2 CSV/report hashes and8 metadata entries agree. Only6/8 HTML bodies match pins:utsa.html andwm.html fail;full bundle digest also differs. Neither source claim is adopted.31/34 locked ESPN IDs/kickoffs have62 context-only team-label rows;3 games lack context.55 rows explicitly retain unverified participation. Annotation categories overlap andcount team rows withlistings,not confirmed absences. Allsource receipt clocks arepost-P7-seal/prestart metadata;context was not part offrozen inputs.0 new outcome/prospective admissions ormodel fits.

6 focused tests andbyte-identical replay pass,including deliberate mismatch detection. Initial binary-annotation assumption corrected topositive count-valued team rows;originals unchanged. No full-suite/CI-pass claim orauthority changes.

- [x] N21-2b bounded context coverage/timing/integrity inspection;partial status explicit.
- [ ] Full context authentication blocked by2 mismatched bodies andaggregate digest.
- [ ] N21-1 original writer/runtime recovery,N21-2 later target observations,N21-3 supported evaluation remain open;N21-4 ongoing.
- [ ] NEXT N21-2c inspect saved original versions/other archived copies ofutsa.html andwm.html plusmatching receipts. Accept only exact pins,preservevariants,no current-page substitution forpast evidence. Later authenticated scoreboard evidence remains independent work.


## December21 night,23:05 continuation — N21-2c saved revisions

[Saved revision audit](CONTEXT_SAVED_REVISIONS_20261221.md). Both immutable saved revisions match original body pins andlisted sizes. Original downloaded copies each containone extra ASCII s in an http link;cause unestablished,variants preserved. In-memory selection now8/8 bodies andfull16-file bundle match;source-reference bytecoverage67/69→69/69. Coverage remains31/34 games,62rows,55 participation-unverified. No temporal/source-assertion/model-validity upgrade,0new outcomes/prospective admissions/fits. Six focused tests andexact replay pass;initial test-pin transcription corrected. No full-suite/CI-pass claim. This continuation is not an additional scheduled hourly slot.

Bounded exact-name runtime searches return0;Dec21 daily folder hasonly the previously reviewed13:00 run. Unreviewed active/review packet inventories identify next source leads,not adopted performance. BroadB1–B5/B8 Partial,B6/B7 Pending;frozen authority unchanged.

- [x] N21-2c context byte-integrity blocker cleared using exact saved revisions;previous downloaded mismatch evidence preserved.
- [ ] N21-1 original writer/runtime/full-training/timing/crosswalk blockers remain;N21-2 later target observations andN21-3 supported evaluation open;N21-4 ongoing.
- [ ] NEXT N21-2d recover saved postseason_w8_active_20261220_v1 receipt.json,bind payloads andinspect explicit model/input/quote/forecast clocks andsource/package pointers. No adoption ofreported model performance orauthority;seek later sealed scoreboard originals independently.


## December22,00:00 Central — N21-2d active packet andselected native source

Same December21 night,parent62804f0734ba37be431dfd9beab3647452dbb89a. [Active source audit](ACTIVE_PACKET_SOURCE_20261222.md). All7 payloads match receipt9965e048…ab17. Separate research releaseNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 contains31forward/4excluded games and93stored win scalars.31/34 P7 IDs match participants,provider IDs andstarts. All35 original PP gates BELOW_Z,kept separate fromestimates.119 historical rows(41/39/39) and8December rows inventoried only,no paired outcome analysis repeated.

Selected native attempt0001 body95185bytes matches pin;all210quote IDs/prices/lines/starts agree. SnapshotDec20 13:45:26UTC,received13:50:38.607544,active seal17:56:59.870634. Date-minus-Age311seconds agrees. Allselected quote clocks postdate P7seal andcannot substitute originalP7quotes. Recorded ordering isnot independent historical possession.3 source texts matchactive pins underexplicit CRLF representation,without executing code orresolving distinct originalP6pins.

8focused tests andexact replay pass. One oversized transfer resolved bychunking beforehash validation.0new outcome/prospective admissions/fits. Frozen authority unchanged,B1–B5/B8 Partial,B6/B7 Pending. N21-4 ongoing,6AMclose pending.

- [x] N21-2d active packet receipt/identity/recorded chronology andselected native quote audit.
- [ ] N21-1 original writer/runtime/fulltuples,independenttiming andprovider crosswalk remainopen;N21-2 later observations/N21-3 eligibleevaluation remainopen.
- [ ] NEXT N21-2e recover exact active producer/bowl_candidates source andsource/history/R1 dependency packages fromnewreceipt pins. Inspect construction/orderedtraining membership read-only beforemathreplay. Continue seekinglatersealedscoreboards independently.


## December22,01:00 Central — N21-2e producer and training lineage

Same December21 night. [Producer lineage audit](ACTIVE_PRODUCER_LINEAGE_20261222.md) recovers exact producer source, candidate CRLF correspondence and three matching parent files. The new active-study link binds the12 existing original inputs. Membership reconciles274training targets and119evaluation targets against masked schedules,zero ID overlap. All393 target outcomes are masked. 714 inherited R1 input cells and238 evaluation team-week sequences agree. Derived ordered fingerprints remain distinct from original active runtime tuple receipts.

Source explicitly generates historical features retrospectively and reconstructs active training features in memory. No archived active-fit matrix found. Historical completion metadataDec18,2026 cannot certify past pregame possession. No source module executed,fit orpaired performance repeated.6focused tests,2syntax parses andexact replay pass.0new outcome/prospective admissions. BroadB1–B5/B8 Partial,B6/B7 Pending. Frozen authority unchanged,N21-4 ongoing.

- [x] N21-2e active producer/parent recovery and original membership mapping,with active-fit-matrix limits explicit.
- [ ] N21-1 original manual/runtime/fulltuple blockers,independent timing,crosswalk andlater target observations remain open.
- [ ] NEXT N21-2f recover exact input-run model_input.csv and features.csv from matched input receipt. Audit31 forward played-week identities/cutoff against masked panel,then fixed-coefficient stored prediction replay only if complete inputs permit. No fitting ormodel/authority changes. Seek later saved scoreboard originals independently.


## December22,02:00 Central — N21-2f current feature and fixed-coefficient replay

Same December21 night,parent8679c23f8a80eb78e23d7e39f4deba9b535c5cbf. [Forward feature replay](FORWARD_FEATURE_REPLAY_20261222.md) restores exact current panel/cache/venue originals after missing scratch copies.823panel rows comprise775prior/48maskedtargets. All31forward identities,62played-week sequences and31cached slopes match.12original cumulative rating feature systems recalculated,no predictive-coefficient fitting.

All186stored margin/win cells reproduce. Maximum reconstructed win error1.5543122344752192e-15 andmargin error5.46229728115577e-14. Stored-input margin error0,win error2.7755575615628914e-17. All62played-week sequences differ from12/13/14/15. This verifies feature/equation consistency without predictive benefit orindependent possession claims.4exclusions preserved,0new outcomes/prospective admissions.

6focused tests,independent scalar oracle andbyte-identical replay pass. No full-suite/CI-pass claim. Frozen authority unchanged,B1–B5/B8 Partial,B6/B7 Pending,N21-4ongoing.

- [x] N21-2f current original feature/venue linkage and31-game fixed-coefficient replay.
- [ ] Historical timing,original active fit-matrix identity,manual normalizer,distinct originalP6runtime/crosswalk andlater target observations remainopen.
- [ ] NEXT N21-2g screen newly saved later target observations. If unavailable,derive274-row active training-feature audit matrix frompinned historicalpanels without fitting predictive coefficients. Label reconstruction separately from originalruntime execution. No repeated119-game paired performance.


## December22,03:00 Central — N21-2g training-feature reconstruction

SameDecember21 night,parent259123aade57269adfa34b0395f822b38b09993d. [Training matrix audit](ACTIVE_TRAINING_MATRIX_20261222.md) findsno later observation inthecheckedDec21folder/noexactDec22folder. Independent fallback reconstructs274training rows from7pinned historical panels,5111prior rows and84rating feature systems. All274targets masked. Inherited SRS/calendar differences<1.41e-13. Derivedmatrix digest e9f071d4…dbad explicitlydoesnot certify originalfit-time memory.

Trainingcalendar/active correlation0.600398,forward0.539313. Forward31has1SRSand1calendar-slope value outside trainingranges,0activeslope exceptions.548training team-week sequences include17calendar12–15. Fixedcoefficientequation residuals recorded without optimization ornewacceptance criteria. No newprobabilities,pairedperformance,outcomegames orprospective admissions.

7focusedtests,finite-differencegradientoracle andexactaggregate/matrixreplays pass. Frozenauthorityunchanged,B1–B5/B8Partial,B6/B7Pending,N21-4ongoing. Originalexecutionidentity andindependenttiming remainopen.

- [x] N21-2g later-saved-source screen andderived274-row training-feature/support audit.
- [ ] N21-1 manual/runtime blockers,original activefit-matrixidentity,independent timing,crosswalk andlater outcomes remainopen.
- [ ] NEXT N21-3a fixed31 original margin/logit SRS-versus-trend contribution audit,withtwo rangeexceptions explicit. No fitting,newprobabilities,performance scores orcausal claims. Continue later savedscoreboard research independently.


## December22,04:00 Central — N21-3a stored equation contributions

SameDecember21 night,parent6dd14e32227d84938c52322f2a17e0d7fe530a4a. [Contribution audit](ACTIVE_CONTRIBUTIONS_20261222.md) reconciles186margin/logitcells for31forwardgames,marginresidual0/logitresidual3.89e-16. Meanabsolute trend terms R1→active are0.410489→0.109250marginpoints and0.008160→0.072627logitunits. Active trendopposes SRSin20/31games,with4logitreversals and0marginreversals. R1has0logit/1marginreversal. Fouractive reversals arenearbalanced anddo notbythemselves establish jointprobability contradiction orcalibration.

Active-minus-R1signed component identities reconcile. Two priorrange exceptions preserved. No newprobabilities,outcomes,prospective admissions,predictivefits orcausalclaims.6focusedtests andexactreplay pass. Frozenauthorityunchanged,B1–B5/B8Partial,B6/B7Pending,N21-4ongoing.

- [x] N21-3a fixed31 stored SRS/trend margin/logit contribution audit.
- [ ] Independenttiming,originalruntime/fitidentity,manualnormalizer,crosswalk andlaterobservations remainopen.
- [ ] NEXT N21-3b inspect saved postseason_w8_review_20261220T211008571468Z review.json/games.csv andneworiginal source-observation pins. Preservepending/conflicting/presealstates beforeanyoutcomescoring,thenprepare6AMonce-countedreconciliation.


## December22,05:00 Central — N21-3b saved review andclosing preparation

SameDecember21night,parenta349db6afbbf9812bff0727768c1e93c50f6dd00. [Saved review audit](SAVED_REVIEW_CLOSING_PREP_20261222.md) bindsoriginalreview/games toexactactive study and31forwardIDs. CheckedDec20 21:10:15.768004UTC,beforefirsttargetstartby18h49m44.232s.31AWAITING_NEW_SNAPSHOT,0citedsources,0verifiedgames,metricsnull. Thisarchivedreviewcannotdescribecurrentstatus. BoundedDec21folderstillonlymorningrun,noexactDec22folder.0newoutcome/prospectiveevidence.

5focusedtests andexactreplaypass.8priorimmutable report/testsourcesretrieved,51priorfocusedmethods countedonce,56throughthisrun. Notrerun andnotfinalreconciliation. Frozenauthorityunchanged,B1–B5/B8Partial,B6/B7Pending.

- [x] N21-3b savedemptyreview/source-admission audit andclosinginventorypreparation.
- [ ] Originaltiming/manual/runtime/fitidentity/crosswalk/later-observation blockersremainopen.
- [ ] NEXT N21-4 at6AM:new-onlysaved-source screen,preparedfingerprint/runhistoryverification andonce-countedfullnightreconciliation. Countresearchrecordsseparatelyfromscheduledslots,flagmissing/failed/unverifiedruns,carrypreciseblockersandnexttaskforward.


## December22,06:00 Central — December21 overnight close

[Once-counted close](OVERNIGHT_CLOSE_20261222.md) verifies9 prior research checkpoints,18report/test bytefingerprints and9resultartifacts.56 focused methods countedonce,notrerun.4closing assertions pass. All8 prior hourly records completed,none missing/failed. Thisclose isseparate fromlaterterminal recording.10researchrecords includingclose and9hourlyrecords aredistinctcounts.

Opening priorities reconciled:manual writer/originalruntime recovery unresolved;source/context/active packet lineage and31forward/274training feature audits completewithinlimits;newoutcomeevaluation blocked bynoqualifying laterfinals. Contextselected8/8bodies/fullbundle match,active210nativequotes match,186storedcells reproduce.2forwardrangeexceptions and4activewin-logitreversals documented.0newoutcome/prospective/cashevidence. BroadB1–B5/B8Partial,B6/B7Pending,frozenauthorityunchanged.

- [x] N21-4 December21 night evidence/tests/synchronization and6AMonce-counted reconciliation.
- [ ] Carrymanualnormalizer,distinctoriginalP6runtime/fulltuples,independenttiming,originalactivefitidentity,crosswalk andlaterfinals forward.
- [ ] NEXT inspect saved NCAAFB_Plan_B_Research_2026-12-21.zip fororiginalwriter/runtime/input-receipt leads,verifybytes/version anddistinguishoriginalsfromdocumentation. Theninspectnewdaily originalreceipts forlater targetobservations andgradeonlynewauthenticatedeligiblefinals againstunchangedforecasts. No repeatedpairedanalysis ornewauthority.


## Night beginning December25 — opening plan

[December25 night plan](NIGHT_20261225.md) recorded before analysis. Current HEAD5994bdae8fbf8242ac0f6cfcbac463f2ded296a6 remains latest verified checkpoint; intervening nights not verified. N25-1 inspect exact saved December21 research ZIP for original writer/runtime/input receipts; N25-2 later saved observations/chronology; N25-3 supported incremental validation only on new eligible evidence; N25-4 tests/sync/hourly checkpoint and06:00 close. Existing completed finals/ledger/paired studies and31-forward/274-training diagnostics remain closed. BroadB1–B5/B8Partial,B6/B7Pending; frozen authority unchanged.


## December25 night,22:00 opening — N25-1/2/3 evidence checkpoint

[Opening research](OPENING_RESEARCH_20261225.md) resumes verified5994bda after plan e6e846612051d119961d862065fe78593d68aa49, recorded before analysis at22:08:16Central. Exact688377-byte saved research ZIP inspected:37members,21input-manifest matches,15receipt-bound copies;0of11runtime references(10unique pins) bundled. Original manual/P6runtime/fit identity blockers remain;packaged model-fitting and optimizer code not executed.

NewDec24original receipt/source/body hashes agree. Saved observation2026-12-24T13:30:04.056071Z has47events/18finals. Locked34roster:8exact-startfinals admitted,25pending,1start-changequarantine(ArizonaState–Washington01:30→01:40UTC).24canonical market records/48quote sides are8games,notadditional samples. Same8active-study games scored separately atown frozenprices. P7 ML/spread/total decisive Brier0.242665/0.359249/0.229866 versusmarket0.175416/0.246558/0.249209;allthree paired Brierintervalsspan0. ActiveBrier0.233235 versusownmarket0.174162. Immature recorded-lock diagnostic,notindependentlycertifiedprospectivevalidation;no promotion/cash/authoritychange.

13focusedtests pass,0skipped;hash/path/identity/clockcorruption,Decimaloracle,syntheticpushseparation andexactreplay included. Initialstrictkickoffcheck exposeddiscrepancy;quarantineimplementedwithoutsourcerepair. Automationenabled/active hourly22–06Central;previous24returnedrecords no_update,notverifiedresearchcompletion,historytruncated. Currentopeningwasin_progressatlookup;no futureterminalclaim.

- [x] N25-1 exact saved research-package bounded recovery/inventory.
- [x] N25-2a neworiginalDec24source chain/34dispositions andstrictquarantine.
- [x] N25-3a new8-gamefrozenP6/P7andseparateactiveoutcomediagnostic.
- [ ] N25-2 later/cross-snapshotoriginalevidence andschedule-changechronology.
- [ ] N25-3 remainingcohortvalidation onlyasneweligibleinputspermit.
- [ ] N25-4 hourlycheckpoint/test/sync andDecember26,06:00close.
- [ ] Originalmanual/runtime/fulltuples/fitidentity/independenttiming/Texas–Wakecrosswalkremainopen. BroadB1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N25-2b recoverDec21lateandDec22/23originalscoreboardreceipts/bodies;check8admittedfinalsforconflicts andlocate401874411startchange01:30→01:40. Preservequarantineuntilsupporteddisposition;thenaddonlynewuniqueeligiblefinalsfromlaterobservations. KeepDecember25planacrossmidnight. No userdecisioncurrentlyneeded.


## December25 night,23:00 — N25-2b cross-snapshot consistency

[Cross-snapshot audit](CROSS_SNAPSHOT_AUDIT_20261225.md) recovers three original receipt/source/body chains and compares four observations throughDecember24.136game/snapshot records represent34lockedgames.18finalobservations reconcile to9uniquefinalstategames including1quarantine;9repeatedfinalobservations add0games. Eightadmittedgames have16consistentfinalobservations.0scoreconflicts,0finalregressions,0participantconflicts. Priorperformance metrics unchanged;no scoring rerun.

ArizonaState–Washington401874411 retains01:30UTC inDecember22 13:00:04.442546UTCpendingobservation andfirstshows01:40UTC inDecember23 13:00:03.989391UTCfinalobservation. Change window86399.546845secondsspanskickoff;noindependentpregamechangereceiptrecovered. Quarantineretained,nohindsightcertification.8newfocusedtests pass,0skipped;nightunique focusedmethods21,earlier13notrerun. Latestdaily-root screen24entries,datedchildrenthroughDecember24only;boundedavailability result.

- [x] N25-2b original cross-snapshot final consistency andstart-change bracketing.
- [ ] N25-2 laterobservations/start-changepregameevidence;N25-3remainingcohortvalidation;N25-4ongoing/06:00closepending.
- [ ] BroadB1–B5/B8Partial,B6/B7Pending;manual/runtime/fulltuples/fitidentity/independenttiming/Texas–Wakecrosswalkblockersunchanged.
- [ ] NEXT N25-2c inspect savedoriginalviews/complete-sourceexports forpregame401874411changeobservationwithinboundedwindow. Preservequarantinewithoutone. Screennewdailyoriginalsforincrementaleligiblefinals;continueindependentmanual/runtime/chronologyrecoveryfromnewleads. No repeatedpairedanalysis orsampleinflation.


## December25 night,midnight continuation — N25-2c saved exports

[Saved export audit](SAVED_EXPORT_AUDIT_20261226.md) finds top-levelDec22/23completeexports differ fromoriginalreceiptpins; separatelyarchivedoriginal_r13copiesmatchbothpins exactly. Original330/300rows span33/30events;all20-fieldprojections preserved in792/720rowpresentationvariants underexplicitmissing/null andnumeric-stringnormalization.462/420additionalpresentationrowsarenotnewgamesorvalidatedmodels. Noaccountfieldsadopted.

Dec22original10targetrowsretain01:30UTC;Dec23contains0targetrows(finishedgameomitted). Earlierderivedview3targetrowsalsoretains01:30. No newpregamestart-change evidence,noquarantineclearance,noperformance rerun,0newadmittedgames.5newfocusedtests pass,0skipped,26unique methodsnight-to-date;earlier21notrerun. BroadB1–B5/B8Partial,B6/B7Pending,frozenauthorityunchanged.

- [x] N25-2c bounded savedview/export search andoriginalprojection audit.
- [ ] Start-change/independenttiming/manual/runtime/fulltuples/fitidentity/Texas–Wakecrosswalk/laterfinalblockersremain.
- [ ] N25-3remainingeligiblevalidation,N25-4checkpoint/sync/06:00closeopen.
- [ ] NEXT N25-1b inspect savedBetsheet_Data_2026-12-19(1).zip metadata/version andcomparepriorarchivebeforecontentrecovery;followonlyneworiginalruntime/manual/input-receiptleadswithhashverification. Independentlyscreennewscoreboards;retainquarantinewithoutneworiginaltiming. Do notrepeatexhaustedexportsorpairedstudies.


## December 25 night, 01:00 — N25-1b/1c archive recovery

[Archive recovery](ARCHIVE_RECOVERY_20261226.md) completes the accessible December19 duplicate comparison and adds migration inventory within approved source recovery. Three copies are byte-identical,206204 bytes/18 members,zero NCAAFB-named entries. Earlier libfile_15a5ed05d3208191a3439d8f80709351 is not visible; accessible same-name copy has a distinct Library identity. No equivalence to the inaccessible object asserted.

Migration archive40418921 bytes/247members, four nested ZIPs/367members,601nondirectory entries hashed with0matches to three P6runtimepins. Two historical reproduction verification records report62games/186markets(Nov2) and67/201(Nov8), with declared feature/quote clocks. These are unverified chronology leads,not new evaluated cohorts. Daily-root24entries stillthroughDec24.0new eligiblegames,8admitted/25pending/1quarantined unchanged. Sixsource assertiongroups pass;26uniqueunitmethodsnight-to-date unchanged. No performance rerun orauthoritychange.

- [x] N25-1b accessible saved archive identity/hash comparison.
- [x] N25-1c migration/nested inventory and historical chronology leads.
- [ ] N25-2 independent timing/later observations;N25-3remaining incrementalvalidation;N25-4ongoing/06:00close.
- [ ] BroadB1–B5/B8Partial,B6/B7Pending. Manualwriter/P6runtime/fulltuples/Activefitidentity/independenttiming/Texas–Wakecrosswalk/start-change blockersremain.
- [ ] NEXT N25-1d inspect nov02_production_feature_rebuild and nov08_week11_rollforward in pinned GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip. Bind reported clocks to original raw-capture metadata,feature-file hashes andscorer construction read-only;check cohort overlap before any evaluation. No archived fetcher/fitter execution or repeatedpairedstudies. Independentlyscreennew savedscoreboards only.


## December25 night,02:00 — N25-1d historical chronology

[Historical chronology audit](HISTORICAL_CHRONOLOGY_20261226.md) binds recovered package metadata to stored features without archived code execution or fitting. Target62Week10/67Week11games have0IDoverlap withprior111/119studies or eachother.174/241feature rows reproduce stored-rating slope/PFPA/Z arithmetic within7.1055e-15. Internal quote/start/lastModified ordering has0violations, but no independent response/possession receipt. November2manifest19/23matches;fourderivedfeature/rating/provenance variants mismatch and0expectedcopiesfoundwithinmigration+nestedarchives. November8all201rowsretainUnscored status despitepopulatedML/total cells;producerbinding unresolved. No newvalidatedcohort/performanceclaim.

5newtests pass,0skips;31unique focusedmethodsnight-to-date. Earlier26notrerun. Daily-root24entriesstillthroughDec24;postseason8admitted/25pending/1quarantined unchanged. Noauthoritychange.

- [x] N25-1d bounded historical chronology/feature arithmetic/status/overlap audit.
- [ ] Independent capture/feature/training possession,4manifestvariants andNov8producer/statusbinding unresolved.
- [ ] N25-2laterobservations;N25-3remainingvalidation;N25-4ongoing/06:00close. BroadB1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N25-1e compare129archived raw-event quotes to normalized quoted_lines.csv byoriginalevent/market/side/line/price,read-only. Preservemissingprobabilities andoriginalstatus. Seek onlyneworiginalreceipt/manifestvariant leads;nonewodds/fitting/finalsverification/repeatedpairedstudies. Existingmanual/P6runtime/fulltuples/Activefitidentity/Texas–Wake/start-changeblockersremain.


## December25 night,03:00 — N25-1e quote parity

[Historical quote parity](HISTORICAL_QUOTE_PARITY_20261226.md) verifies129/129raw-to-normalizedevent joins,772sideprices,516sidelines,258teamnames and129listedstarts,with0differences. BostonCollege–NotreDame33386565rawMLabsent;bothnormalizedMLblank,2missingcontracts preserved. Onlyrank-suffix/whitespace,EVEN andexplicitdatetimeformat normalization. No newodds orprobabilities.

8newtests pass,0skips;39unique focusedmethodsnight-to-date;earlier31notrerun. Independentcapturetiming,4Nov2manifestvariants andNov8all201Unscored/producerbinding remainunresolved. Preliminarynumeric-ID/final-stateprobe finds62/62Nov2targetIDs in28archivedsourcefiles,0scoreconflicts;participant/settlementadmissionpending,0newadmittedgames,0performanceevaluations. Postseason8/25/1unchanged. Daily-rootstill24entries,latestDec24.

- [x] N25-1e archivedraw-to-normalizedquoteparity andmissingcontracthandling.
- [x] N25-3b preliminary62-IDarchivalfinalcoverage only.
- [ ] N25-3b identity/settlement/unchangedforecastcomparisonpending;N25-2timing/laterobservations;N25-4ongoing/06:00close.
- [ ] B1–B5/B8Partial,B6/B7Pending;existingmanual/P6runtime/fulltuples/Activefitidentity/Texas–Wake/start-changeblockerspersist.
- [ ] NEXT N25-3b bind62targetfinalparticipant identities andoriginalcontracts to unchangedNovember2forecastrows. Evaluateonlynonmissingstoredprobabilities aftersupportedjoins,reportdescriptivepairedmodel/marketerrors,push/missingcoverage andgame-baseduncertaintywhen supported. Preservemanifest/timing/statuslimits;nofitting/imputation/promotion/newodds/repeatedpairedstudies. Independentlyscreennew savedscoreboards only.


## December25 night,04:00 — N25-3b retrospective forecast evaluation

[November2 retrospective](NOV02_RETROSPECTIVE_20261226.md) binds62archivedparticipant/date/final/contract identities;14nonmissingpairedforecastrows span13games,with56spread/56ML/60total rows missing.6spread5–1,6ML0–6,2total0–2,noobservedpushes. Champion/Challenger/marketBrier spread0.237727/0.205415/0.251832,ML0.060228/0.060228/0.053138,total0.297521/0.297521/0.252174. SpreadChallenger−market−0.046417 nominal95[-0.078050,-0.004674];versusChampion−0.032313[-0.061084,+0.004443]. Sparse retrospective diagnostic only,independenttiming/4derivedmanifestvariants remainunresolved. Originalforecast/quote pinsmatch;no probabilitiesrecomputed.

8newtests pass,0skips;47unique focusedmethodsnight-to-date. DecimalBrier/influenceoracle andcoverage assertionspass. Prior39notrerun. Postseason8/25/1andearlierstudiesunchanged. Daily-root24entrieslatestDec24.

- [x] N25-3b November2stored-forecast retrospectivecomparison andleave-one-game-outdiagnostics.
- [ ] N25-2independenttiming/laterobservations;N25-3remainingmultiweekvalidation;N25-4ongoing/06:00close.
- [ ] B1–B5/B8Partial,B6/B7Pending;originalmanual/P6runtime/fulltuples/Activefitidentity/Texas–Wake/start-changeblockerspersist.
- [ ] NEXT N25-3c recover savedoriginaloutcome sources for67November8targetIDs andproducer/status evidence for201-rowexport before anyadditionalforecastevaluation. Preserve201Unscoredstatuses/missingprobabilities;no executioncertificationfrompopulatedcells. Continue new-onlytiming/source research,nomodel/policychange orrepeatedstudies.


## December25 night,05:00 — N25-3c Week11 source reconciliation

[Week11 source reconciliation](WEEK11_SOURCE_RECONCILIATION_20261226.md) recovers2identical44-memberZIPs andstandaloneexport/lines/report.43/44membersmatchmigrationvariant;oneprovenanceCSVdiffers. Standalone201-rowexportmatchespriorbytes;all201Unscoredstatusespersist. Receipt-matchedDecember20ESPNbody(1087208bytes) has67/67targetfinalIDs/participants.10listedstartchanges,1datechange;2changedgameshavepopulatedforecastrows. No pregamecertification.

Existingfinalized7ML/3totalreportisadistinctquotecohort:4/10opportunitiesmatchthisexportline/pricewithnonmissingprobability,6differormissing;2lackprobability. Performance notadopted orrepeated. Originalexecutionreceipt/finalizedoutputbundleunrecoveredafterboundedsourcesearches.0newperformanceevaluations.

5newtests pass,0skips;52unique focusedmethodsnight-to-date;earlier47notrerun. Source/date/cohortassertionspass. Nov2diagnostic/postseason8/25/1unchanged. Daily-root24entrieslatestDec24.

- [x] N25-3c source/cohort/statusscreen;67archivedoutcomeidentitiesbound.
- [ ] AdditionalWeek11performanceheldpendingproducer/statussourcebinding;independenttiming/4Nov2manifestvariants/finalizedbundle unresolved.
- [ ] N25-2laterobservations/timing;N25-3multiweekvalidation;N25-4ongoing/06:00close. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N25-4 at06:00 new-onlysaved-originalscreen andonce-countedDecember25nightopeningplanreconciliation. Verifycommits/tests/runrecords,flagmissing/failed/unverifiedslots,carrypreciseblockersforward. No repeatedcompletedanalyses,newodds,fit,promotionorpolicychange.


## December25 night closed — December26 06:00

[Once-counted overnight close](OVERNIGHT_CLOSE_20261226.md) reconcilesopening e6e8466/baseline5994bda against8verifiedresearchcheckpoints. N25-1boundedarchive/chronology/quoteauditscompletewithunresolvedoriginals;N25-2postseason0→8admitted/25pending/1quarantined;N25-3new8-gamepostseasondiagnostic andseparate14-row/13-gameNovember2retrospectivecomplete,Week11source-only67identitieswithproducer/statusconflicts;N25-4nightclosecompleteuponpublication.52unique focusedmethods,0newtestmethods/experimentsrerunatclose. NineJSONresultsparse,sevencommittedtestfilessum52,eightpriorcommitsandcompletedhourlyrecordverified. No missing/failedpriornightcheckpoint;olderno-updatesnotcounted. Closingpublicationverifiedseparately,notprematureterminalstatusclaim.

New-onlyscreensfind24dailyrootentrieslatestDec24,0newLibraryexacttitlematchesafter11:00Z. Noadditionaleligibleoutcomes. BroadB1–B5/B8Partial,B6/B7Pending. Manualwriter/P6runtime/fulltuples/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/start-change/laterfinalblockerscarryforward. Nopromotion,fit,authoritychange,cashorimportclaim.

- [x] N25-4once-countedopening-planreconciliation,evidence/checkpoint/testinventoryandclose.
- [ ] NEXT N26-1verify13existingNovember8ML/totalprobabilityvalues againstoriginalstoredfixed-ruleinputs/arithmetic,read-only. Preserve201Unscoredstatuses,missingvalues,eligibility andvariants. Source-bindingdiagnosticonexistingvalues only,noprobabilityfill/newforecast/scorerexecutioncertification/performance rerun. Independentlyseekneworiginalreceipts/manifestvariants/outcomeobservations.


## December26 night opening plan

[Night plan](NIGHT_20261226.md) records priorities before analysis at baseline91d7e4223b37a9e70d447efe4727305f35d5f056. N26-1checks only13populatedNovember8ML/total values against originalfixed-rule inputs;N26-2producer/status/chronology evidence;N26-3new-onlysupportedvalidation;N26-4checkpoints/06:00close. Preserve201Unscoredstates,missingprobabilities,sourcevariants andallfrozenauthority. Previouscompletedstudiesstayclosed. BroadB1–B5/B8Partial,B6/B7Pending.

- [ ] N26-1fixed-rule audit starts after this pre-analysis plan is published.


## December26 opening checkpoint — N26-1 / N26-3 source lead

[Opening analysis](OPENING_RESEARCH_20261226.md) follows pre-analysisplan efa9eddd0deda0639ccfdd4c7b83a782343c56a8. N26-1verifies13existingNovember8values/26rolecells within1.0254e-16:6MLfixedlog-odds,5marketanchors,2totals54/99.188missingpairs preserved;201statusesmatchlineinput andremainUnscored. No originalexecution/pregamecertification.6newtests pass,0skips;priornight52notrerun. Initialsyntheticprecisionassertioncorrected,then6pass.

Newdailyroot29entrieslatestDec26. Recovered receipt-pinnedrun20261226T063139Z_8e552d69 bodyobservedDec26 06:31:40.852680Z,47events/20finals. Two newfinalcandidates:401874415Wyoming–Tulane34–26 and401874416SanDiegoState–UNLV25–47,bothoriginalstartsunchanged. Forecast/participant/contractjoinpending,noperformancecomputed,prior8/25/1retaineduntiladmission. Frozenauthorityunchanged.

- [x] N26-1fixed-rule/valueaudit;N26-2boundedstatusinheritancecheck;N26-3newsourcechainrecovery.
- [ ] N26-2producer/chronologyorigins;N26-3incrementalvalidation;N26-4ongoing/Dec27 06:00close. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N26-3a verify/admitonlytwo newfinalIDs againstoriginalfrozenforecast/quote/participantrecords,thenincrementalevaluateonlynewrows andcombinewithstoredpriorresultswhereappropriate. Preservequarantine,missingstates andoriginalprobabilities;nooldcohortrerun orprospectivepossessionclaim. Continueoriginalreceiptrecoveryfromnewleads independently.


## December26 night,23:00 — N26-3a incremental outcomes

[Incremental outcome report](INCREMENTAL_OUTCOMES_20261226.md) admits401874415Wyoming–Tulane34–26 and401874416SanDiegoState–UNLV25–47 after frozenID/start/quote/chronology checks. Coverage10final/23pending/1quarantined. Only2newgames scored;24oldmarket and8oldActive score records reused unchanged.6newcanonicalrecords,12sides,notadditionalgames. CombinedP6/P7/marketBrier ML0.240552/0.241449/0.180895,spread0.338015/0.342881/0.246815,total0.225356/0.231722/0.248936,n10each. CombinedP7−marketspread+0.096066 nominal95[+0.006843,+0.195727];small recorded-lockdiagnostic,independentpregamepossessionunestablished. AllP7−P6Brierintervalsspan0. No model/policychange.

7newtests pass,0skips;night13unique focusedmethods. Decimalweightedscore andpriorrecordimmutability assertionspass;nooldforecastrescoring. Historicalstudiesclosed. Existingblockerspersist. December26folderstillonlytheknownsavedrun.

- [x] N26-3a two newfinal admissions/incremental scoring andstored-score aggregation.
- [ ] N26-2source/producerchronology;N26-3furthernew-sourcevalidation;N26-4ongoing/Dec27close. BroadB1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N26-2a inspect latestknownrun primary_receipt.json/run_archive.json for exact originalproducer/source pointers;follownewhash-pinnedmanual/runtime/feature receipt leads only. Keep currentimplementationdistinctfromfrozenP6/Active execution;excludeaccountartifacts/newodds. Independentlyscreennew savedoutcomes.


## December26 night,midnight — N26-2a producer lineage

[Producer receipt audit](PRODUCER_LINEAGE_20261227.md) binds3receiptpayloads to63-entryarchive,validatesparent/daily/reportlinks and14/14outputhashreferences in explicitroot/nestedscopes. Outputpayloadsnotdownloaded. Recordedsource→selection→score→publish→sealclocksinternallyordered,notindependenttemporalattestation. KnownP6parameterhashmatches;dailycodepinsdifferfromhistoricalruntimepins.4currentmainfiles and8presealpath-historyversions yield0selectedcodehashmatches. Boundedsearch only,no globalsourceabsenceclaim.

5newtests pass,0skips;night18unique focusedmethods,earlier13notrerun. Initialnestedpathassumptioncorrectedforrootanalysis_report.md,no sourcechanges.0newperformanceevaluations;10final/23pending/1quarantined andmetricsunchanged. Othercompletedstudiesstayclosed.

- [x] N26-2a selectedreceipt/source-pointeraudit;originalruntimecertification remainsunresolved.
- [ ] N26-2furtherchronology/runtime/ordered-inputrecovery;N26-3new-onlyvalidation;N26-4ongoing/closepending. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N26-2b inspect currentP6inputmanifest/caller references atpinnedmainb08f6ca9811f500228a399fe3df498320abe4e81,read-only;followonlyexacthash-pinnedoriginaldataset/runtime/ordered-inputpointers. Do nottreatcurrentdefinitionasoriginalexecution. Independentlyscreennew savedoutcomes.


## December 26 night, 01:00 — N26-2b serialization and declared target order

[Input serialization audit](INPUT_SERIALIZATION_AUDIT_20261227.md) finds the archived P6 manifest differs from current fetched text only by 14 CRLF endings: 1098 versus 1084 bytes, all 12 input mappings and exact recovered payload hashes match. Explicit LF-to-CRLF candidates match four selected daily implementation pins among eight previously fetched path-history versions. This corrects the prior raw-text mismatch interpretation; original bytes/results remain preserved. Three distinct historical P6 runtime pins remain unrecovered; no original execution or timing certification.

Read-only declared target selection yields 2851 training and 1306 holdout keys, zero duplicate/overlapping keys. Each archived validation market has the same 1306 keys in the same order (3918 market rows, not independent games). All 274/119 postseason result keys match membership/order and corresponding schedule scores remain masked. Full original feature tuples are not recovered and ratings/model code were not run.

Six new focused methods pass, zero skips; night24 unique methods, earlier18 not rerun. Safe evidence, code and docs synchronized with publication readback/check inspection. New-only saved-source screen still29daily-root entries and only known December26 run; no new admitted finals or performance scores. Coverage10/23/1 and prior metrics unchanged.

- [x] N26-2b bounded input-manifest/caller/serialization/target-order audit.
- [ ] N26-2 original runtime/full tuples/independent chronology recovery; N26-3 further new-only validation; N26-4 checkpoints/December27 06:00close.
- [ ] Broad B1–B5/B8 Partial, B6/B7 Pending. Manual writer, three historical P6runtime pins, original full tuples, Active fit identity, independent timing, fourNovember2variants, Week11producer/status/finalizedbundle, Texas–Wake crosswalk and quarantine/laterfinal blockers persist.
- [ ] NEXT N26-2c inspect historical checker path history and remaining selected research implementation paths under explicitly labeled LF/CRLF candidates against exact historical receipt pins; follow new hash-pinned original leads only. No account-module access, execution certification, fitting, new odds or repeated performance work. Independently screen new saved outcomes. No user input currently required.


## December 26 night, 02:00 — N26-2c P7 source and calibration chronology

[P7 source binding](P7_SOURCE_BINDING_20261227.md) matches all three original P7 lock module pins under explicit CRLF serialization at dd6a9b423d7f824dbeef861bf25457bd3dd7574e. Two also match daily implementation pins, increasing selected bound daily paths4→6 of12; remaining entries outside this selected screen. Historical P6 checker at f04459d still differs in LF/CRLF; all three distinct historical P6 runtime pins remain open. Commit clocks follow declared original seals and cannot certify earlier possession.

Hash-pinned calibration metadata declares target2024/2025/2026 training415/858/1306 games from strictly earlier2023/2023–24/2023–25 seasons, consistent with prior recovered schedule counts. Full tuple hashes unreproduced, no fit/model execution/performance rerun. Four new focused methods pass, zero skips; night28 unique methods, prior24 not rerun.

New connected-source lead: saved fit_audit_20261226T070009Z results1063bytes/SHA256d3fab7c2ee3da75bfe7d23ded5823a84d65234ed80a4f3fc47baac52fdfea66a references matching lock/calibration; numerical claims not adopted pending checker/input review. New-only saved-outcome screen still29root entries and onlyknownDecember26run; coverage10/23/1 and metrics unchanged.

- [x] N26-2c bounded selected P7/checker path-history, serialization and calibration-metadata audit.
- [ ] N26-2 original runtime/full tuples/independent chronology; N26-3 further new-only validation; N26-4 checkpoints/December27 06:00close.
- [ ] B1–B5/B8 Partial, B6/B7 Pending. Original manual/P6runtime/fulltuples/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/quarantine-laterfinal blockers persist.
- [ ] NEXT N26-2d recover saved check_fit.py1QSY8QG4-oZSB1uCU1tLkE9FW9DQEbYh4, verify exact source pin020a84ba1f8616bf84c4776b9c9be4d68b8e91cd239f48bfc00b4dc12f69d73d and inspect input/tuple/metric construction read-only before adopting any claims. No newfit/scorerexecution/completed-performance rerun. Independently screen new saved outcomes. No user input currently needed.


## December 26 night, 03:00 — N26-2d checker and original P6 support

[Checker evidence audit](CHECKER_EVIDENCE_AUDIT_20261227.md) verifies saved4376byte checkerSHA020a84ba1f8616bf84c4776b9c9be4d68b8e91cd239f48bfc00b4dc12f69d73d. It imports P6sample (feature least-squares fits), not P7, so was not executed. It records errors without enforcing report tolerances; explicit checks on all3saved scalar records pass1e-6parameter/1e-12metric thresholds and gradient_norm/25 arithmetic. Underlying computations not independently replayed.

Recovered original132430byte P6model.json from saved verified folder matches916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461. All2851ordered seven-field support tuples recovered, key/order hash matches prior schedule audit,0duplicate IDs. P6support payload is no longer missing. OriginalP7calibration tuples/independent feature reconstruction and timing remain unresolved. Hash-pinned season_tests coverage3834market rows/1278target season-events (443/448/387),no performance rerun.

Five new focused methods pass,0skips;night33unique methods,prior28notrerun. Saved-source screen still29root entries/onlyknownDec26run. Coverage10/23/1 andpriorperformance unchanged.

- [x] N26-2d checker source/acceptance audit and original P6support payload recovery.
- [ ] N26-2 independent chronology/runtime/P7calibrationtuples;N26-3 further supported diagnostics/new-onlyvalidation;N26-4 checkpoints/Dec27 06:00close.
- [ ] B1–B5/B8 Partial,B6/B7 Pending. Remaining manual/3historicalP6runtime/P7tuples-featureavailability/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/quarantine-laterfinal blockers persist;P6support payload gap resolved.
- [ ] NEXT N26-3b descriptive feature-support coverage/shift audit comparing stored2851P6support strength/points to1278P7storedtargets, deduplicated byseason/event and stratifiedyear/regular-postseason. Reportfinite/missing,ranges/quantiles/out-of-range counts without fitting,probabilitygeneration,rescoring,gate/policychange orpregamecertification. Independently screen new savedoutcomes/timing. No user authority needed.


## December 26 night, 04:00 — N26-3b stored-feature support and shift

[Feature support audit](FEATURE_SUPPORT_AUDIT_20261227.md) uses exact original2851P6support tuples and3834P7market rows deduplicated to1278targets. Allfeaturesfinite/consistent,0support-target event overlap. 0/1278outside raw/reflected strength orpoints ranges. Range inclusion is not density,model-support,eligibility or calibration certification.

Targetpoints mean52.884994vs support56.046243,difference−3.161250(−0.479575supportSD);median52.577381vs55.875. Targetseason2024/25/26points means53.591421/52.754945/52.226890,n443/448/387. Regular/post medians52.516667/53.454545vs support55.857143/56.147727,n1200/78targets. Strengthmean shift−0.019014supportSD. Newdescriptive feature differences only,no attribution/fit/probability/performance claim.

Five new focused methods pass,0skips;night38unique methods,prior33notrerun. New-only source screen still29rootentries/knownDec26run;postseason10/23/1andpriormetricsunchanged.

- [x] N26-3b descriptive feature coverage/ranges/quantiles/shift byseason/phase.
- [ ] N26-2remainingruntime/P7tuple/independentchronology;N26-3furtherdiagnostics/new-onlyvalidation;N26-4checkpoint/Dec27 06:00close.
- [ ] BroadB1–B5/B8Partial,B6/B7Pending;manual/3historicalP6runtime/P7tuples-featureavailability/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/quarantine-laterfinal blockerspersist.P6supportpayloadrecovered.
- [ ] NEXT N26-3c stored-feature local-density diagnostic:targetnearest distinct physicalsupportgame distances vs support leave-one-game-out baseline,with explicit strengthreflection and fixed5/5coordinate scaling. Quantiles/tails byseason/phase only;no kernelweight/probability/ESS,fitting,rescoring,eligibility/policychange orpregamecertification. Independentlyscreennew savedoutcomes.No user authority needed.


## December 26 night, 05:00 — N26-3c stored-feature local geometry

[Nearest-distance audit](FEATURE_DISTANCE_AUDIT_20261227.md) compares1278storedtargets with2851P6physical supportgames using fixed5/5scaled Euclidean distance andstrengthreflection. Supportbaseline excludes ownID inbothorientations. No weights/probabilities/ESS/fit/scoring computed.

Support leave-one-game-out median/P95/P99/max0.049303/0.192324/0.376221/2.302787;targets0.045661/0.158626/0.286003/0.632111.33/1278(2.58%)above baselineP95,8/1278(0.63%)aboveP99,0abovebaselineMax. Alltailtargetsregular;6of8P99tails2025. Postseason78median0.034618,0abovebaselineP95. Geometry alone cannot certify model support,calibration,eligibility orpregamevalidity.

Five new focused methods pass,0skips;6realdata scalaroracleassertions maxdifference6.9389e-18. Night43unique testmethods,prior38notrerun. New-onlyscreens still29rootentries/knownDec26run;10/23/1andpriorperformance unchanged.

- [x] N26-3c distinct-game reflected nearest-distance descriptive diagnostic.
- [ ] N26-2remainingruntime/P7tuples/independentchronology;N26-3new-onlyeligiblevalidation;N26-4December27 06:00close.
- [ ] BroadB1–B5/B8Partial,B6/B7Pending;originalmanual/3historicalP6runtime/P7tuples-featureavailability/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/quarantine-laterfinalblockerspersist.P6supportpayloadrecovered.
- [ ] NEXT N26-4at06:00:new-onlysaved-originalscreen,once-countedDecember26opening-planreconciliation,verifycheckpoints/testinventory/Gitchecks andflagmissing/failed/unverifiedslots. Carryexactunfinishedworkforward;nocompletedanalysisrerun. Recorddistincteligibleadvancesonlyifnewinputspermit.No userinputcurrentlyrequired.


## December 26 night closed — December 27, 06:00

[Once-counted overnight close](OVERNIGHT_CLOSE_20261227.md) reconciles openingplanefa9eddd/baseline91d7e422 against eight verified hourly research commits. N26-1:13existingvalues/26rolecells verified,missing/statespreserved. N26-2:12inputpins,6selecteddailycodeidentities,3/3P7lockmodules,original2851P6supporttuples recovered;historicalruntime/P7tuples/independenttiming unresolved. N26-3:2newfinals take8/25/1→10/23/1;oldscore records reused;new1278target feature-shift/geometry diagnostics remainretrospective. N26-4nightclose publication/readbackcheckedseparately.

Night43unique focused testmethods;8GitresultJSONs parse and8testfiles inventorysum43. Prior38notrerunat05:00;0methods/experiments rerunatclose. Sixdistance scalaroracleassertionsnotadditionalmethods. Gitcompareopeningplan→finalanalysisHEADaheadexactly8commits;openingplanpreservedasprefix. No missinghourlycheckpointidentified;initialcorrectedtest/pathassumptions andCRLFinterpretationdisclosed. CIworkflow/statuslists empty,notCIpassed.

Closingnewsaved-source screenstill29dailyrootentries/latestDecember26/onlyknownrun20261226T063139Z_8e552d69;0neweligiblefinals. P7minusmarketspreadBrier+0.096066nominal95%[+0.006843,+0.195727],n10;allP7minusP6Brierintervalsspan0. Targetpointsmean52.884994vs56.046243(−0.479575SD),nearestmedian0.045661vs0.049303;notcalibration/prospective/promotionevidence. Frozenauthorityunchanged.

- [x] N26-4once-countedopening-plan/checkpoint/test/evidenceclose,withGitpublicationverificationreportedafterpush.
- [ ] BroadB1–B5/B8Partial,B6/B7Pending;overallPlanBunfinished. Originalmanual/3historicalP6runtime/P7tuples-featureavailability/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/quarantine-laterfinalblockerscarryforward. P6supportpayloadrecovered.
- [ ] NEXT N27-1 inspect savedphase7_sources_20261219 and research_20261218/validation artifacttrees read-only for originalstored2023calibrationtupleexport matching e20882892f823d816dcc6ccc2fb3926d162bacc5cd9ab6abe7fb55d527ce6891. Followexactreceipt/manifestpointers,nofeaturefit/regeneration. Ifabsent,documentboundedsearchandadvanceanotherneworiginallead. Independentlyscreennew savedoutcomes;nonewpolicy/modelauthority.No userinputcurrentlyrequired.


## December 27 night opening plan

[Night plan](NIGHT_20261227.md) recorded beforeanalysis at c0b5bfb. N27-1original2023P7calibrationtuple recovery;N27-2newchronology/runtimeleads;N27-3new-onlysupportedvalidation;N27-4checkpoints/December28 06:00close. Baseline10/23/1;previousnight43methods/8checkpointsclosed. Completedstudiesstayclosed,frozenauthorityunchanged. B1–B5/B8Partial,B6/B7Pending.

- [ ] N27-1starts afterpreanalysisplanpublication;target415stored2023tuple records matching e20882892f823d816dcc6ccc2fb3926d162bacc5cd9ab6abe7fb55d527ce6891. No featurefit/regeneration.


## December 27 opening checkpoint — N27-1 / N27-3 source lead

[Opening research](OPENING_RESEARCH_20261227.md) follows preanalysisplanb53e0baa48a9183d8d52476576e7534a5d7c8ee0. Complete named-treeinventory:phase7sources2files,validation15,evaluation1metadata15,researchroot3children;sourcefolder352entries/2pages(176receipt/176gzip). ValidationparameterhashbindsR1,274training/119holdout;2023holdout41IDsisnot415P7tuples. No originalP7tupleexportidentifiedinlistednames;compressedbodiesnotsearchedinternally,noglobalabsenceclaim. Sample2023receiptobservedDec18,2026isretrospective,notpregameavailability.

Dailyroot31entries(previous29),Dec26folder2runs(previous1). Newrun20261226T133003Z_a75c6d95 andlaterActive reviewsourcepointer recovered. BodySHA2dfcd3b99fb437b4010e444da8505cc23ac9398482c2aeebaf33c73d2f401a21,parentreceipt dfa3129e38120e3cfbf22324c5a59f0e9d2cfffb9ab8e39f03a220a50b43475e;originalbody/34rosterjoins pending. Review31statesnotadoptedas34gameroster.0newadmissions/scores;10/23/1baselineunchanged.

3newfocusedmethods pass,0skips;night3methods,previousnight43notrerun. N27-1boundedinventory/scopecomplete,tuplegapremains;N27-2chronology/runtimeopen;N27-3newsourcebindingpending;N27-4checkpoint/Dec28closeongoing.B1–B5/B8Partial,B6/B7Pending;existingprovenance/quarantineblockerspersist.

- [ ] NEXT N27-3a recovernewrunrun_receipt.json1fevaZVezswAZUaG_bCv5umbJZ3HcdlQZ,sources.json1_D-RoXNfNtYr9gZZ7yu-faRneI4mBNOQandoriginalespn_bowlsbody1L5VBS2iRBWboTqum1xVxJCWWqBWvcNyi;verifyexactpins/receiptreferences/archivebindingthen34gameidentity/start/finalscreen. Scoreonlyneweligiblegames,reuseold10scores,preservequarantine,nopolicy/feature/modelchange.No userinputneeded.


## December 27 night, 23:00 — N27-3a later original observation

[Later source screen](LATER_SOURCE_SCREEN_20261227.md) verifiesnewrun20261226T133003Z_a75c6d95:receipt/manifest/body3archivebindingspass,body812975bytesSHA2dfcd3b99fb437b4010e444da8505cc23ac9398482c2aeebaf33c73d2f401a21. RecordedobservedDecember26 13:30:04.234626UTC;score13:30:13.270970;seal13:30:20.041817. Internallyordered,notindependentpregameattestation.

47sourceevents/20finals;34/34frozenrosterandparticipantjoins,11rosterfinalobservationsincludingexistingquarantine.10/10admittedfinalsstillmatchstarts/scores,0regressions/conflicts,0/23pendingnewlyfinal.401874411retains01:40vslocked01:30UTC,event/competition/startDate;quarantineretained.0newadmissions/performance/oldforecastrescoring;10/23/1unchanged.9finalsourceeventsoutsidefixedrosterexcluded.

5newfocusedmethods pass,0skips;night8unique methods,prior3notrerun,previousnight43excluded. Savedrootstill31entries/Dec26two-knownruns,noDec27datedchild. N27-3aboundedsource/rosterscreencomplete;N27-1tuplegap,N27-2chronology/runtime,N27-3furthereligiblevalidation,N27-4checkpoints/Dec28closeopen.B1–B5/B8Partial,B6/B7Pending;existingblockersandfrozenauthorityunchanged.

- [ ] NEXT N27-1b reuseprevioussavedarchiveinventories/manifestindexes fornewtargeted2023P7tuple/cacheexportpointersearch,415records/trainingSHA e20882892f823d816dcc6ccc2fb3926d162bacc5cd9ab6abe7fb55d527ce6891. Inspectonlynewcandidatepayloads,norepeatedarchivehashinventory/featurefit/regeneration. Independentlyscreennew originals;norescoreofprior10orquarantineclearancewithouttimingevidence.No userinputneeded.


## December 27 night, midnight — N27-1b targeted tuple pointers

[Archive pointer audit](ARCHIVE_POINTER_AUDIT_20261228.md) reusespriorinventoriesandinspects5selectedstoredexports/staticreferences,notrepeatedglobalarchivehashscans. P6validationhas415unique2023IDs(1245marketrows)butnostrength/points/rawmargin/total;P7season-testscontainrequiredfieldsbut0year2023rows. Activehistorical41year2023postseasonrecordsalsolacksstrength/points/week. LegacyDB_CLEAN4572rows/0year2023;MASTERstaging6079rows/101year2023,but0nonblankSourceGameIDsandrequiredfeaturesabsent. No privatewageringvaluesretained.0original2023tuplesbound;traininghashunreproduced,nofeatureregeneration/fit/performance.

5newfocusedmethods pass,0skips;night13methods,prior8notrerun,previousnight43excluded. Selectedoriginal2archive/5memberhashesverified. Source screenstill31rootentries/Dec26two-knownruns,noDec27/28datedchild.10/23/1andpriorperformanceunchanged.

- [x] N27-1b boundedtargetedarchivefield/pointerinspection.
- [ ] N27-1originalP7tuples,N27-2runtime/independentchronology,N27-3new-onlyeligiblevalidation,N27-4checkpoints/Dec28closeopen.B1–B5/B8Partial,B6/B7Pending.Existingmanual/3historicalP6runtime/P7tuples-featureavailability/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/quarantineblockerspersist.P6supportpayloadrecovered.
- [ ] NEXT N27-1c inspect savedearlierphase6_20261219folder1AdcBAMSt4mJal6Gtzu37dANi4e-bRfNm andP7initial-reviewmetadataforneworiginalhistory/feature/cacheexportpointers. Skipknownverifiedsupport/metrics,recoveronlynewcandidatepayloadpins/schema/IDs/bytes,nofit/regeneration/probabilityfill. Independentlyscreenneworiginals/retainquarantine.No userinputrequired.


## December 27 night, 01:00 — N27-1c earlier receipts and initial reviews

[Earlier receipt audit](EARLY_RECEIPT_AUDIT_20261228.md) inventoriesearlierP6folder7files/P7initialreview2/firstreview3andreads4newmetadata/prosepayloads. EarlierP6receipt4c013c83…bbea3 names3differentPythonpinsbutidenticalmanifest;3of6outputreferencesmatchverifiedreceipt(model/validation/paper),3differ. No model/metricCSVpayloadredownloaded,newsourcebodyor2023tupleexportrecovered. Sameparameterhashdoesnotcertifyidenticalexecution.

P7initialreviewDec20 04:48:29.264468UTC:34AWAITING_NEW_SNAPSHOT,0observations/settledsides. Firstreview04:52:33.890181UTC:34PENDING,1declaredobservation,0settledsides. Newpointerrun20261220T045207Z_e6b16565,observed04:52:09.429051UTC,body21909974720059987df107d6dcf44e9c84ccac969d0b02269ee45fc1bf219bd2,parentreceiptbeb5bfcdfe8e0b7041982f9de7de5877949fb9687ad7e66d05095cd5060a5775. Sourcechain/34-rowpayloadjoinsnotyetverified;noindependentpossessionclaim.

3newfocusedmethods pass,0skips;night16methods,prior13notrerun,previousnight43excluded. Freshroot31entries/Dec26two-knownruns,noDec27/28datedchild.0newadmissions/performance;10/23/1unchanged. N27-1ctaskcompletewithinbounds,N27-2firstsnapshotchainpending,N27-3new-onlyvalidationandN27-4Dec28closeopen.B1–B5/B8Partial,B6/B7Pending;existingblockers/frozenauthorityunchanged.

- [ ] NEXT N27-2a recoverinitial/firstreviewgames.csv1tcWW0BxOKFZsTMd4v3C3uKR-XP5iwZah and1cIWKj3gIpg-WeE6SmqDMaUxUF8fdUX5B,verifypinsand34ID/participant/start/statusbindingtofrozenroster;locatesavedDec20run20261220T045207Z_e6b16565receipt/bodyviafoldermetadataandverifyexactpinsbeforechronologyclaims. Noscoring/fit/featuregeneration orhindsightquarantineclearance.No userinputneeded.


## December 27 night, 02:00 — N27-2a first post-lock source binding

[Initialsourceaudit](INITIAL_SOURCE_AUDIT_20261228.md) recovers2reviewgamesCSVsandfirstpost-lockrunreceipt/manifest/body. CSVpinsmatchreviewJSON;each34IDs/namesmatchfrozenroster,butneitherCSVhasparticipant/startfields. Originalbody801418bytes/SHA21909974720059987df107d6dcf44e9c84ccac969d0b02269ee45fc1bf219bd2matchesreceipt/manifest/reviewpins;34/34sourceparticipant/startjoinsmatch,0rosterfinals.8sourcefinalsoutside34rosterexcluded.

Run20261220T045207Z_e6b16565foundinDecember19localfolder,notDecember20folder. Recordedsource04:52:09.429051UTC,score04:52:20.880832,review04:52:33.890181afterP7seal04:48:29.002828andbeforefirstlockedstartDec21 16:00UTC. Noindependentpossessionattestation. run_archive.jsonnotlisted/readfailsFileNotFoundError;noarchivebindingclaimed.401874411still01:30inthisearlybody,notproofwhenlater01:40changebecameknown;quarantineunchanged.

3newfocusedmethods pass,0skips;night19methods,prior16notrerun,previousnight43excluded. Currentcoverage10/23/1andpriormetricsunchanged;0newprobabilities/performance/admissions. Rootstill31entries/latestDec26two-knownruns. N27-2aboundedbindingcomplete,independenttiming/N27-1tuples/N27-3new-onlyvalidation/N27-4Dec28closeopen.B1–B5/B8Partial,B6/B7Pending;existingblockers/frozenauthorityunchanged.

- [ ] NEXT N27-2b inspectprovider-managedmetadata/revisionavailabilityforfirstsnapshotbody,firstreviewandP7lock. Bindhistoricalrevisionbytes toknownhashesbeforeusingproviderclock;creation/currentmodificationtimealonenotproofcurrentbytesexistedthen. Reportexactindependentboundormissingrevisionevidence,notcontentclockcertification. Continue new-onlyoutcomescreens;nofit/scoring/quarantinechange.No userinputrequired.


## December 27 night, 03:00 — N27-2b provider revision availability

[Provider revision audit](PROVIDER_REVISION_AUDIT_20261228.md) checks exactly firstbody/firstreview/P7lock. Current raw SHA-256, provider SHA-256/MD5 and size match3/3 originals. Three current revision metadata rows returned, no previous revision IDs; keepForever false. All3 revision-content reads fail INVALID_ARGUMENT: No supported mimetype returned for revision. Historical revision bytes/checksums unavailable through exposed read;0historical hash bindings/0new independent pregame bounds. Current file metadata is not historical-byte certification.

ReportedDecember20UTC modification times:lock04:48:29.125/source04:52:09.431/review04:52:33.901, ordered, respective embedded-time differences+122.172/+1.949/+10.819ms. These are external metadata consistency comparisons only; feature/training/quote chronology unverified. Current-source screen31rootentries/latestDecember26two-knownruns/noDecember27/28datedchild;0newadmissions/performance,10/23/1unchanged;quarantine retained.

4new focused methods pass,0skips;night23unique methods,prior19notrerun,previousnight43excluded. Realdata three-artifact audit succeeds with failed-content states;previous evidence exactGit/local match. Temporary orchestration helper error corrected beforetests;not an experiment. N27-2bboundedinspectioncomplete,independenttiming/N27-1tuples/N27-3new-onlyvalidation/N27-4December28closeopen. B1–B5/B8Partial,B6/B7Pending;existingblockers/frozenauthorityunchanged.

- [x] N27-2b current byte/provider-checksum and revision metadata inspection.
- [ ] NEXT N27-2c inspect previously uninspected05:30UTC runfolder1WCcGdfuVYRAxDPZ8jq85zMY5LTTevc78 underDecember19localfolder. Recoverexactreceipt/manifest/bodypins andcompare34participant/startfieldsagainst bound04:52body,focusing401874411. Reportonlyboundeddeclaredobservationwindow;noindependentpregamecertification/quarantineclearancefromcontentclocks. Independentlyscreennewoutcomes;nofit/featuregeneration/probabilityfill/rescoring/policychange.No userinputrequired.


## December 27 night, December28 03:58 — N27-2c follow-up source
[Follow-up snapshot](FOLLOWUP_SNAPSHOT_AUDIT_20261228.md) binds newly recovered05:30run receipt613e0d0b…22a6,manifest729e212e…d639,body3221a460…04fb (819291bytes). Recordedobserved05:30:19.212298/selection05:30:26.532462/score05:30:31.354565UTC. No archiveindex listed, no independent timing certification.
47sourceevents;8→9finals but all9outside34roster, newoutsidefinal401874298excluded.34/34participant/startmatches,34unchangedcomparisonrecords,0rosterfinals.401874411stillDecember23 01:30UTC;declared01:30history extends38min9.783247sec,doesnotlocate01:40firstknowledge/clearquarantine. Receipt35scheduledgames/350modelrows/new05:27:39quote is distinct fromfrozen34games/204contracts/03:41:49quote;notadopted.
4new focused methods pass,0skips;night27unique methods,prior23notrerun. Initial unnecessaryone-marketdedupline rejectedrealdata(two sides),removed;finalaudit/tests pass,countmethods once. Freshroot31entries/December26two-knownruns,no new source;0admissions/performance,10/23/1unchanged.
- [x] N27-2c bounded follow-up source binding/comparison.
- [ ] N27-1original2023tuples,N27-2independenttiming/runtime,N27-3new-onlyvalidation,N27-4December28 06:00closeopen.B1–B5/B8Partial,B6/B7Pending;existingblockers/frozenauthorityunchanged.
- [ ] NEXT N27-2d recover05:30run board_input.json1-NzDNavJ2p6KHKii4Eq1RMHinYh_QBJQ andcohort.csv1fcjH1lHw-616U3vQy7DcMt_DeJwa4Vot;verifyreceiptpins,inspect35vs34population and05:27:39manualquoteprovenance without adoptingquotes/probabilities. Independentlyscreennewoutcomes;nofit/featuregeneration/rescoring/policychange.No userinputneeded.


## December 27 night, December28 04:58 — N27-2d saved board/cohort
[Board scope audit](BOARD_SCOPE_AUDIT_20261228.md) recoversboard17627bytes/SHAad5b1760…b9c4c andcohort3595bytes/SHA1bc4d982…958f,bothreceiptpinsmatch.35board/48cohortrows:35listedconfirmed,9excludedstarted-special,4unresolved.34/34frozenESPNIDspresent;oneextra401874299Miami–Utah,notaddedtofrozenroster.35/35boardreference/namejoinsbutBYU–Georgia401874342cohortreference34935995differsfromevent_id35146798;unresolved,notrewritten.
All35rowscitearchivedbookmakerAPIURL;0rowcapture/manualfields. Receipt05:27:39quoteisdeclarationonly,160.212298secbeforedeclaredsource;manualprovenanceunverified. quotes_sha256differsrawboardand8testedserializations;digestinput/writerunresolved,notcorruptionclaim.0newforecasts/admissions/performance;freshroot31entries/December26two-knownruns;10/23/1unchanged.
4newfocusedmethodspass,0skips;night31unique methods,prior27notrerun. Initialreference-equalityassumptionfailedrealdata;auditornowexposesmappingconflictwithoutadoption;tests/finalauditpass,countmethods once. Frozenauthorityunchanged.
- [x] N27-2d boundedboard/cohortscope/provenanceinspection.
- [ ] N27-1tuples,N27-2independenttiming/runtime/manualwriter-quotedigest/BYU–Georgiacrosswalk,N27-3new-onlyvalidation,N27-4closeopen.B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N27-4December28 06:00: freshnew-onlysource screen,once-countedopeningplan/eightanalysischeckpoint/testinventoryreconciliation,Gitpublicationchecks,flagmissing/failed/unverifiedslots;carryexactblockersforward,nocompletedexperimentreplay.No userinputrequired.


## December27 night closed — December28 06:00
[Overnight close](OVERNIGHT_CLOSE_20261228.md) reconcilespreanalysisopeningplanb53e0baa48a9183d8d52476576e7534a5d7c8ee0/baselinec0b5bfb against8verifiedresearchcommits through3e5e5f8. Originalnightplanpreservedasprefix;Gitcompare8ahead/0behind/8commits/38researchfiles.8GitresultJSONsparse,8testsourceASTinventoriessum31distinctmethods;previousnight43excluded,0experiments/unitmethods rerunatclose. No missing22–05researchcheckpointidentified;retrieval/execution/temporaryorchestrationfailuresandcorrectionsretainedinclose.
N27-1original415year2023P7tuplesunrecovered,wrong-scopecandidateexportsdocumented;N27-2first/follow-upsourcechains/providercurrentchecksums/35vs34boardcoveragebound,but0independenthistoricalrevisionbindingsandmanualquoteprovenanceunknown. BYU–Georgiareference34935995/event35146798crosswalkunresolved. N27-3later133003runverified,0neweligiblefinals;10/23/1andpriorn10metricsunchanged. N27-4once-countedclosecomplete,publicationcheckedseparately.
Closingfreshscreen31rootentries/latestDecember26/twoknownruns/noDecember27/28datedchild. P7minusmarketspreadBrier+0.096066nominal95%[+0.006843,+0.195727];allP7minusP6intervalsspan0,unchanged. No prospectiveupgrade/modelchange/promotion/cashP&L.
- [x] N27-4December28nightclose andopeningplanreconciliation.
- [ ] B1–B5/B8Partial,B6/B7Pending;overallPlanBunfinished. Originalmanualwriter/quotedigest,3P6runtime,P7tuples-featureavailability,Activefit,independenttiming,4Nov2variants,Week11producer-status-finalizedbundle,Texas–Wake/BYU–Georgiacrosswalks,quarantine/latereligiblefinalblockerscarryforward.P6supportpayloadrecovered.
- [ ] NEXT N28-1readlatestHEAD/plan,recover05:30run event_audit.json1C2gDXZsJABffiLFqs72DUdPb8R4iA2kr,verifyreceiptpin e908984b60c2e831e9b60a89f19d99d110c07d06e536daec0c2ebe7e72f689d2,inspectBYU–Georgia34935995/35146798→401874342mappingwithoutrewritingfrozenP7. Followonlyhash-boundoriginalquote-writerleads;independentlyscreennewoutcomes;nopolicy/feature/modelchange.No userinputrequired.


## December 28 night opening — N28-1
[Opening research](OPENING_RESEARCH_20261228.md) follows preanalysis night plan 65e69eb42b13a6589a885da58907db47795666ea. Original05:30 event audit9299bytes/SHAe908984b…89d2 matches receipt.35/35 event/ESPN/participant/start joins pass.34/35 board references equal saved event IDs; BYU–Georgia34935995 versus35146798→401874342 remains an unexplained alias, no frozen rewrite.4 focused tests pass,0skips;prior31 not rerun.0new probabilities/admissions,10/23/1unchanged.
Freshroot33entries/latestDecember27/run20261227T133004Z_aaff41b1. Run has original_r13 and daily_betsheet children; both list empty with no next token. New outcome bytes unavailable, no final claim. N28-1 bounded inspection complete, N28-2/N28-3/N28-4 open. B1–B5/B8Partial,B6/B7Pending. Existing training/runtime/manual quote/chronology/crosswalk/quarantine blockers retained.

**December 28 · B2/B3/B5 source follow-up outside scheduled slots.** [Original football training audit](ORIGINAL_TRAINING_20261228.md) quantifies the previously flagged 2025 label problem. Across 83 unique early validation games, 42 grades reverse and two become pushes. Exclude the original August result from reliable baselines. The later 910-row 2023 reconstruction matches all 415 P6 IDs but lacks the P7 feature tuples and verified timing. Six synthetic checks passed separately from nightly totals. For historical work prioritize Gambling’s NCAAFB Model and NCAAFB Data Clean records and verify attachments, including unprefixed exports. No change to the night plan or frozen authority.

- [ ] NEXT N28-3a recover December27 run receipt/source via connected search/metadata/saved originals. Run1tlXl84ibBrsDT6gVTzekxU8xBvlp8Qqw; original child1m_iQ6aZ34v7_VvEgHl2ACb2BhjZV8nle; daily child1avjb9zo2-3G48Rj1WdMoJ4f-ZcRSt10x. Verify receipt/source/archive before new-only final admission. Independently follow hash-bound alias/quote-writer leads. No user input required.


## December 28 night · 23:00 N28-2/N28-3a
[Multi-season label audit](MULTISEASON_LABELS_20261228_2300.md) resumes a27a2c3. Dec27 run/children/full-text/folder retrieval returned no receipt/source bytes. N28-2 independent fallback checks 3,001 archived early2022/2024 and late2021/2022/2024 records, excluding prior early2025. Remove1,062 exact forecast repeats. Of1,939 distinct forecasts,1,676/1,541gamekeys have unique finite stored scores.26grade disagreements across25keys all become pushes,0covered win/loss reversals.258missing-score and5conflicting-score records excluded.5focused unit tests and independent five-cell matrix check pass. Opening4+this5=9nightly unit tests;interactive6 remain separate. Frozen10/23/1unchanged. Next N28-2b trace5conflicting/258missing score records against recovered later repaired masters with exact key/line joins. N28-3a remains open for original receipt/source recovery. B1–B5/B8Partial,B6/B7Pending. No user input needed.


## December 28 night · midnight December 29 — N28-2b
[Repair coverage](REPAIRED_LABEL_COVERAGE_20261229_0000.md) resumes16edd82. Recovered5original Gambling files after scratch maintenance. Exact263previously excluded forecasts reproduced. Final audited master resolves52records/52subsetkeys,25win/loss reversals plus2pushes;all rely on this later source version.206missing-score and5conflicting-score forecasts remain. Retrospective record coverage1676→1728/1939,86.44%→89.12%. Independentfinals/fitmembership/timing unverified.5newunit tests plus independent pandascheckpass,14nightlyunit methods total,interactive6separate. Frozen10/23/1 unchanged. N28-2b boundedcomplete. NextN28-2c tracefinalmasterscore-repairorigin and211remainingrecordsthroughoriginalrepair/auditartifacts,requireexplicitidentity/scorecrosswalk;N28-3areceipt/snapshotstillopen. B1–B5/B8Partial,B6/B7Pending.No userinputneeded.


## December28 night ·01:00 December29 — N28-2c
[Score provenance](SCORE_PROVENANCE_20261229_0100.md) resumesaf5d21b. All52midnight additions match earlier postseason-repaired base. New exact original-row overlay joins supply68links/55subsetkeys among211remaining forecasts, including5score conflicts. Late2024newlinks show32reversals/4pushes. Retrospective coverage1796/1939(92.63%),143incomplete mappings remain.27source hashes verified;one manifest-listed Parquet missing,explicitly recorded.5newunit tests pass,19nightlyunit total,interactive6separate. Frozen10/23/1 unchanged. NextN28-2d inspect recoveredOctober23late-season score-source table/audit for explicitidentity-linebinding to143remainingforecasts;retainpartial/ambiguousjoins.No user input required.


## December28 night ·02:00 December29 — N28-2d
[October score links](OCTOBER_SCORE_LINKS_20261229_0200.md) resumes85c7e71. OriginalOctober23audit/source/features supply13newreference/auditlinks across11keys among143remainingforecasts;2winsbecomelosses. FreshprimarysourcesconfirmAuburn14–Alabama28andOklahoma17–LSU37onNov30,2024. Remaining11newrecordsarearchivedreference-tieronly. Priorstrongercoverage1796/1939unchanged,plus13reference-tier=1809/1939(93.30%)withsomeevidence;130unlinkedremain.5newunit tests pass,24nightlyunit total,interactive6separate. Frozen10/23/1unchanged. NextN28-2e inspectsinglepair-presentbutweek/line-unmatchedforecastagainstexactarchivedrows,thencheckavailableprimaryevidenceforthe11reference-onlyrecords.No userinputneeded.


## December 28 night · 3 AM December 29 — N28-2e
[Primary follow-up](PRIMARY_FOLLOWUP_20261229_0300.md) resumes 7a2c666. UTSA–Army mismatch is original +7 versus October +6.5. Official 29–24 final gives original +7 a win, without changing either line. Nine primary fixture reads confirm eleven prior reference-only forecasts plus the additional +7 record. Documented Syracuse wrong-schedule response, Army news retrieval failure and official fallbacks. Eight original dates remain blank. Evidence coverage 1810/1939 (93.35%), 129 unlinked. No new grade reversals/pushes. No code change or new unit tests; nightly 24 remains, interactive six separate. Frozen10/23/1 unchanged. Next N28-2f characterize remaining 129 by week/key/line and exact score/event-ID evidence in named masters. No user input needed.


## December 28 night · 4 AM December 29 — N28-2f
[Remaining forecasts](REMAINING_FORECASTS_20261229_0400.md) resumes4ea8b7d. All129 targets lack scores in three named masters. Pinned saved2024source pool links128forecasts/113keys/113eventIDs with unique final scores and consistent known Chicago dates;64grade reversals,0pushes. Originaldatesblank43,known86. Memphis–Tulane excluded for originalNov26 versus sourceNov28Chicago,event401645376. Retrospective some-evidence coverage1938/1939(99.95%);notallprimaryverified. Freshdailyroot27entries/latestDec27,no newpointer.6newunit tests pass,30nightlyunit total,interactive6separate. Frozen10/23/1unchanged. NextN28-2g traceMemphisdatehistory and prepare supported archived-probability label-sensitivity diagnostic without fitting;preservepushes andgamegrouping.No userinputneeded.


## December 28 night · 5 AM December 29 — N28-2g
[Label sensitivity](LABEL_SENSITIVITY_20261229_0500.md) resumes e022a5c. Official Memphis box score confirms Nov28 and34–24, but original Nov26 meaning remains unresolved; exclusion retained. Archived selected-side p passes price/line/EV identity for1895decisive forecasts/1736originalkeys;32pushes,11ambiguous/missingprices,1dateconflict excluded. Fixed-p game-key Brier0.251605→0.251293,delta−0.000312,descriptive95%key-bootstrap[−0.001204,+0.000580].123changeddecisivelabels,notnewgames.5newunit tests pass,35nightlyunit total,interactive6separate. Frozen10/23/1unchanged. NextN28-4 verify forecast/key weighting sensitivity and reconcile all slots/tests once at6AMclose. Source/membership/timing blockers carry forward. No user input needed.


## December 28 night closed · 6 AM December 29
[Verified close](OVERNIGHT_CLOSE_20261229.md) reconciles all nine slots with37distinct unit methods,including2newclosingmethods;interactive6excluded. Final equal-forecast label-sensitivity Brier0.251168→0.250882,delta−0.000286,descriptive95%key-clusterinterval[−0.001215,+0.000639],same1895forecasts/1736originalkeys. Equal-key result−0.000312alsoincludeszero. Retrospective score evidence1938/1939acrossdistincttiers,262recordsadvancedfrominitialcoverage;Memphisdateconflictretained. Frozen34/204cohort10admitted/23pending/1quarantinedunchanged. N28-1boundedcomplete/aliasopen,N28-2advanced/originalmembership-runtime-clocksopen,N28-3sourceblocked/0newadmissions,N28-4closed. B1–B5/B8Partial,B6/B7Pending. No failed/missing/unverified report slot identified;source failures recorded. Priorcompletednightlinkpreservedinclose.
- [ ] NEXT recover exact original fit/calibration indexes and producer receipts for archived forecasts to establish reusable historical comparison membership. Reuse verified outcome evidence, preserve frozen models and timing limits. Independently follow new receipt-bound Dec27/later source pointers. No user input required.


## December29 night opening · 22:00Chicago — N29-1
[Opening membership audit](ORIGINAL_MEMBERSHIP_20261229_2200.md) follows preanalysis plan71e77f9. Recovered October23closure/support originals;embedded closure identical,173/173internalmanifest hashes match. Bound66selected Year/game keys to1857archived feature rows,including41primary2023–25calibration rows and25older sensitivity-only rows. Primary2024/25folds train15/31,test16/10;closure final_folds includes25older rows(train40/56). Within-fold overlap0;16tested2024games become2025training under expanding design. No untouched-heldout or execution-time certification. Four August nested/calibration exports recovered from dated build leads but aggregate-only,exact original fit indexes absent. Five focused tests pass,countonce. Freshroot27entries/latestDec27;three sourcechildrenempty,no newadmission,10/23/1unchanged. N29-1advanced,N29-2partial,N29-3sourceblocked,N29-4opening. B1–B5/B8Partial,B6/B7Pending. No userinput or scopechange.
- [ ] NEXT N29-1a trace original August per-game outer-test exports and producer code/index receipts from August30 04:31/04:33UTC build leads;keep October repaired branch separate. Independently follownewreceipt-boundDec27/later evidence. No fits/modelchanges.


## December29 night ·23:00Chicago — N29-1a
[Original forecast identity](FORECAST_IDENTITY_20261229_2300.md) resumes0f5030a;sameopeningplan. Six original August outer/unified exports are aggregate-only,no original indexes. New visible-input identity diagnostic on originalearly1480/late1687rows removes577/564exactduplicates to903/1123distinctrows. Early900visiblecells,0pvariation;late1112cells,10varyingcells/20rows,all2024week13,maxspan.0654554071. Hidden slope/version/fit fields absent,no nondeterminism/leakageclaim;retainvariants. Four new focusedtests pass,tonight9distinct methods.Prior metrics/10admitted23pending1quarantinedunchanged;freshroot27entries/latestDec27,no newpointer. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N29-1b trace10late2024week13variant groups to original stored four-week slopes and producer/calibration identities,nofeaturegeneration/refit. Independently follownewreceipt-boundDecember sources.No userinputneeded.


## December29 night ·00:00ChicagoDecember30 — N29-1b
[Stored slope lineage](SLOPE_LINEAGE_20261230_0000.md) resumesf01a7c3,sameplanacrossmidnight. OriginalcleanSHA271b7290…2d23recovered. All10priorlate2024week13variantcells match2source rowswith2distinctstoredslopepairs.20archivedprobabilitiesretain40candidateedges,0uniquep-to-slopebindings. All4572ordered safeidentity/featureprojectionrows matchscoreupdatedcopy. Omittedinputalternativessupported,notcausalscorerexplanation/timingcertification. Originalforecastindex/runtime/calibratorabsent. Five newtests passafterBOMreaderfix,tonight14distinctmethods. Freshroot27/latestDec27,0admissions,10/23/1unchanged. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N29-1c extendstored-input identityaccountingacrossoriginallatearchive,distinguish exactduplicates/distinctslopestates/ambiguouspjoins,andpursueoriginalproducer/index/calibrationreceipts.Nofeaturegeneration/refit;newreceipt-boundDecemberworkindependent.No userinputneeded.


## December29 night ·01:00ChicagoDecember30 — N29-1c
[Late input coverage](LATE_INPUT_COVERAGE_20261230_0100.md) resumes78e4c5f,sameplan. Complete original late archive1687rows→1123distinctforecasts:1093onecandidate storedstate(534onesourcerow,559repeatedrows),30multiplestatesacross17originalkeys(2022:6;2024:24). Zero invalid/unmatchedforecasts. Stored-state coverage97.33%,zerooriginalexecution/fitbindingscertified. CandidateCSVretainsoriginalforecast/sourceindexeswithoutprivatefields. Five newtests pass,tonight19distinctmethods. Freshroot27/latestDec27,0newadmissions,10/23/1unchanged. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N29-1d inspect30ambiguousforecasts/17keys for original input-version/date/quote distinctions and producer/calibration receipts;preservevariants,independent single-state provenance/newDecemberwork continues.No features/refit/timingcertification.No userinputneeded.


## December29 night ·02:00ChicagoDecember30 — N29-1d
[Ambiguous input differences](AMBIGUOUS_INPUT_DIFFERENCES_20261230_0200.md) resumes4456faa,sameplan. All17sourcepairs/30forecasts haveblankDate/Time andsamespreadprices;3pairsdifferMLprices. Five2022keys/6forecasts haveequaldeclaredSRS/slope-difference/sentineltuplesdespiteindividualSRSoffsets;24otherforecasts retain distinctslopes. Conditionalequivalenceonly,no originalruntimebinding or reclassification of1093/30baseline. Five newtests pass,tonight24distinctmethods.Freshroot27/latestDec27,0admissions,10/23/1unchanged. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N29-2a planrefinement:prepare matched outcome/price coverage forfixed1093single-statecandidatecohortusingpriorverifiedrepairsandoriginalselectedspreadprices;recordpushes/keyduplication,freezeinclusionbeforeperformance.Keep30rawambiguousout. No fills/refit/holdoutorclockcertification. Receipt/newDecemberpursuitindependent.No userinputneeded.


## December29 night ·03:00ChicagoDecember30 — N29-2a
[Single-state cohort freeze](SINGLE_STATE_COHORT_20261230_0300.md) resumes3b722d9,sameplan/refinement. Fixed1093candidatejoin yields1075decisive records/963originalkeys;15pushrecords(14keys),2ambiguousprice records,1Memphisdateconflict excluded;all30rawambiguousout.112keyshavetwoforecasts,max2. Originalarchivedp/line/EV andunique originaltwo-sidepricescheck;outcomeevidencetiersretained. FrozenCSV SHAa93b703e77149c9575bf87c147d43102f8a100adcdf033f456639f50e03664e8. No performancemetricscomputed. Five newtests pass,tonight29distinctmethods.Freshroot27/latestDec27,0admissions,10/23/1unchanged.B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N29-2b verify frozenhash then paired decisive Brier/logloss againstsame-source two-side no-vigmarket,equaloriginalkeyprimary/recordweightsensitivity,5000descriptive keybootstrap seed20261230,seasoncounts.Nofits/tuning/holdoutorclockcertification.Receipt/newDecemberworkindependent.No userinputneeded.


## December29 night ·04:00ChicagoDecember30 — N29-2b
[Frozen paired comparison](FROZEN_PAIRED_COMPARISON_20261230_0400.md) resumes30cf1ee;frozenSHAa93b703e…64e8unchanged,1075records/963keys. Equal-key model/marketBrier.251745641/.250157847,delta+.001587793,descriptive95%[-.001099126,+.004193381];loglossdelta+.003213489,[-.002203950,+.008459894]. Equal-recordBrierdelta+.001020658,[-.001648562,+.003653085]. Allintervalsspan0. 2021favorsmarket,2024model;2022nearzero/signchangeswithweights. No promotion/holdoutcertification. Five newtests pass,tonight34distinctmethods. Freshroot27/latestDec27,0admissions,10/23/1unchanged.B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N29-2c samefrozenhash dependence-sensitivity:within-yearoriginalweek-blockresampling,fixedyearkeyshares,5000replicatesseed20261230,retainallwithinblockkeys/records. Storedweeklabelsnotcalendarcertified;notuning/subgroupselection.Receipt/newDecemberworkindependent.No userinputneeded.


## December29 night ·05:00ChicagoDecember30 — N29-2c
[Original-week sensitivity](WEEK_BLOCK_SENSITIVITY_20261230_0500.md) resumesf3a3285,samefrozen1075records/963keys.22originalweekblocks(8/5/9by2021/22/24),fixedyearkeyshares,5000replicatesseed20261230. Pointdeltasunchangedwithin1e-12.Brier+.001587793,newdescriptive95%[-.000752099,+.004141572];logloss+.003213489,[-.001496943,+.008364180],bothspan0. Narrowerintervalsalso reflectconditioningyearweights,notdependenceabsenceorbettercertification. Five newtests pass,tonight39distinctmethods.Freshroot27/latestDec27,0admissions,10/23/1unchanged.B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N29-4at06:00finalnumeric/coverageinvarianceandnew-onlyscreen,reconcileall8earlierreportsplusclose/unique39methods,flagfailedmissingunverifiedslots/sourcefailures,publishcloseandupdatePagecompletednightwithpreviouscloselink.Nocompletedexperimentreplay.No userinputneeded.


## December29 night ·06:00ChicagoDecember30 — N29-4 close
[Verified overnight close](OVERNIGHT_CLOSE_20261230.md) reconciles all8earlierreports plus06:00close,39distinctunitmethods counted once;0newunitmethods/0performanceexperimentreplays atclose. Independentcoverage/hash/numericalinvariants pass,maxdifference7.834444898380255e-15. Frozen1075records/963keys unchanged;equalkeyBriermodel−market+.001587793,key95%[-.001099126,+.004193381],withinyearweek95%[-.000752099,+.004141572],allinclude0. OriginalOctober66selectedmembers/25oldersensitivity resolved;August originalfitindexes/runtime/independentclocks remain open. FreshDrive27entries/latestDec27;3knownchildren0accessibleentries,0newadmissions,10/23/1unchanged. No failed/missing/unverified earlierreport slots;sourceaccessfailures retained. B1–B5/B8Partial,B6/B7Pending. Previousclose retained,Page replaced with completednight/readback afterpublication. No userinputneeded.
- [ ] NEXT: originalAugust30producer/index/calibrator/execution receipts and independentchronology;independentnewDecemberbytes. Ifblocked,predeclareoutcome-evidence-tier sensitivity on unchangedfrozencohortbefore subgroupresults. No refit/promotion/operationalchange.


## December30 night opening ·22:00Chicago — N30-1/N30-2/N30-3
[Outcome-tier sensitivity and new source recovery](OUTCOME_TIER_SENSITIVITY_20261230_2200.md) follows preanalysis e06969d87725b658ef3148afef978fccc30aebf2. Frozen1075records/963keys unchanged;storedoriginal846/752Brierdelta+.003437368[+.000484012,+.006363108],other229/211−.005004055[-.010351790,+.000477623]. Confoundedseasonmix;all6tiersretained,smallnintervalswithheld,1cross-tierkey.5newtests pass,tonight5. OriginalAugustsearchbuildreferencesonly,nofit/executionreceipt. Drive38entries;4Dec28–30reviewfoldersnowaccessible,latest3originalfilesrecoveredhashverified. Source31events/15claimedfinalsnotyetreconciledwithfrozen34;December10/23/1unchanged. N30-1partial,N30-2openingcomplete,N30-3recoveryadvanced,N30-4opening. B1–B5/B8Partial,B6/B7Pending.Noinputneeded.
- [ ] NEXT N30-3a map31sourceeventsagainstfrozen34,traceDec28snapshotrawbytes/receipt/frozenprobability/manualquoteversionsbeforeadmittinganynewfinal;originalexecutionsearchindependent.Thenpredeclarewithin-seasonprovenancecomparison.


## December30 night ·23:00Chicago — N30-3a
[December28 source crosswalk](DEC28_SOURCE_CROSSWALK_20261230_2300.md) resumes1591feb6;sameopeningplan. OriginalP7lock/forwardpinsmatch;review→receipt→manifest→810740byteESPNbodyhashchainmatches. All31reviewIDssubsetof34;3omittedIowa–NotreDame/Texas–Wake/BYU–Georgiapresentpending.34participantsmatch,33starts;ASU01:30→01:40quarantineretained. BodyobservedDec28 13:30:04.819344UTC:15sourcefinals/18pending/1quarantined,including5newcandidatefinals401874417/418/419/420/422.0admissions/0scoringuntilcontractvalidation;10/23/1baselineunchanged. Laterrefresh19games/190rows/newDec28quotesnotadopted.5newtestspass,tonight10unique. N30-3asourcechain/crosswalkcomplete,N30-3bnext;originaltrainingreceiptsstillmissing.Noinputneeded.
- [ ] NEXT N30-3b originalfrozencontractvector/line/quotechecksfor5candidates;admiteligibleonly,score15newcanonicalmarketrecordsandcombinewithsavedprior10withoutrescoringoldforecasts;Activeownpricesseparate.


## December30 night ·00:00ChicagoDecember31 — N30-3b
[Five-final increment](FIVE_FINAL_INCREMENT_20261231_0000.md) resumes5113156,sameopeningplanacrossmidnight. FiveoriginalID/start/final/contractvector/line/manualquotechecks pass;15newcanonicalrecords/30sides,fivephysicalgames.30oldrecordsreusedunchanged,0oldprobabilitiesrescored. Coverage15admitted/18pending/1quarantine. Combined15BrierP6/P7/market ML.232949/.232783/.193370,spread.312510/.315068/.246898,total.260285/.263379/.249296;allP7−market/P6intervalsspan0. P7n10→15changes−.008666/−.027813/+.031657,notmodelchanges.5newtestspass,tonight15unique. Activeownpricediagnosticstilln10;nextincrementseparate.Noauthoritychangeorinputneeded.
- [ ] NEXT N30-3c bindoriginalActiveforward/receiptandscoreonlysame5newgamesatownfrozenprices,combinewithsaved10Activerecords;thenpredeclarewithin-seasonprovenancework.Originalexecution/independentclocksremainopen.


## December30 night ·01:00ChicagoDecember31 — N30-3c
[Own-price Active increment](ACTIVE_INCREMENT_20261231_0100.md) resumes7d3205f;sameplan. OriginalActive receipt9965e048…ab17,forward2a216c8b…73d1,quoteevidencea26361ac…d9d8ehashesmatch.5newgames/5scores,10oldscoresunchanged;20newML/spreadquotesidescheckownDec20 13:45:26anchors/clocks. Active15Brier.226526336vsR1.232259415/strength.232411833/market.192700951;Active−market+.033825385[-.021633167,+.085821858],allpairedintervalsspan0. Active31coverage15final/15pending/1quarantine,overlapsP7's15/18/1notadditive.5newtestspass,tonight20. Noauthoritychangeorinputneeded.
- [ ] NEXTpredeclaredN30-2a within-EACHyear2021/22/24storedoriginalvsotherprovenancesensitivityonunchanged1075/963hash;allcellsretained,empty/tinynexplicit,noCI<30keys,5000keydrawsseed20261231,nofit/causalclaim/fullbootstrapreplay. Originalreceipt/newsourceworkindependent.


## December30 night ·02:00ChicagoDecember31 — N30-2a
[Within-year provenance](YEAR_PROVENANCE_20261231_0200.md) resumes5c84cb0;predeclaredpriorslot,samefrozen1075/963hash.2021original325keysBrierdelta+.007776266[+.002705079,+.012747346],other2keys+.038812081/noCI;2022original278keys+.000314836[-.003433887,+.004112726],otherempty.2024original149keys−.000200743[-.007403403,+.007182433],other209keys−.005423348[-.010892041,+.000046282]. Pooledoppositesignnotreplicatedwithin2024;yearmixlimitation,nocausalsourceclaim. All6cellsretained/countsconserve;priorpooledpointsreconstruct,0fullcohortbootstrapreplays.5newtestspass,tonight25. Freshroot38entries/latestDec30review,no newpointer;December15/18/1andActive15/15/1unchanged. Noauthoritychange/inputneeded.
- [ ] NEXTN30-2b2024week/provenanceoverlapandunmatchedcoverageinventorybeforematched-weekperformancedesign;preserveallweeks/noresult-basedselection. Originaltrainingreceipts/new-onlyDecemberworkindependent.


## December30 night ·03:00ChicagoDecember31 — N30-2b
[Week provenance coverage](WEEK_PROVENANCE_COVERAGE_20261231_0300.md) resumese848566;predeclaredcoverage-only. Frozen2024386records/358keys:original159/149onlyweeks10/11/12;other227/209only13/14/15/90/91/92.0commonweeks/0overlaprecords;allunmatchedretained. Matched-weeksourcecontrastblocked/notcomputed;weeklabelsnotcalendarcertification.10original+18otherkeyswith2forecasts,max2,allplacementsconsistent;tiers/countsconserve.5newtestspass,tonight30;0performancemetrics/bootstrapreplays. Freshroot38/latestDec30reviewunchanged;DecemberP7 15/18/1/Active15/15/1unchanged.Noinputneeded.
- [ ] NEXTpredeclaredN30-2cwithin2024eachgroupdropEACHstoredweekonce,all9scenarios(3original/6other),fixedprobabilities/originalprices/equalkeyBrier-logloss,reportcounts/ranges/signchangesvs2AMbaseline;nobootstrap/refit/causalsourceclaim. No unsupportedmatched-weekcontrast. Originalreceipts/newsourceworkindependent.


## December30 night ·04:00ChicagoDecember31 — N30-2c
[Within-group week stability](PROVENANCE_WEEK_STABILITY_20261231_0400.md) resumes040a051;predeclaredall9omissionscomplete,samefrozen2024386/358subset. OriginalBrierdelta−.001814573to+.000937464,signreversalwhen11or12omitted;other−.006223031to−.004742451,0of6signreversals. Loglosssamedirectionpattern. RangesnotCIs,no sourcecausality/superiority;0bootstrap/0fits,matched-weeksourcecontraststillunsupported.5newtestspass,tonight35. Freshroot38/latestDec30reviewunchanged;DecemberP7 15/18/1/Active15/15/1unchanged. NewSep11betting2023metadata/reconstructedmarketlayer/controlweekconventionleadsunverified,nofitmembershipclaim.Noinputneeded.
- [ ] NEXTN30-1c inspectexactSept11betting_2023.csv/reconstructedgame-marketlayeroriginals/hash/version/derivedfields/executionreceipts,keeplatercontrolweekdictionaryseparate;originaltiming/newDecemberworkindependent;prepare06:00once-countedclosewithoutperformance replays.


## December 30 night · 5 AM Chicago December 31 — N30-1c
[Original 2023 source audit](SOURCE_2023_AUDIT_20261231_0500.md) resumes f3545686; same opening plan. Three saved September 11 originals recovered and SHA-256 pinned. Raw market 911 unique IDs; reconstructed layer 910, all joined. Omitted 401551470 is Howard–Florida A&M FCS–FCS in saved schedule; all 42 week1→90 rows are postseason. 881/881 comparable spread sign and total values agree. All 910 rows explicitly reconstructed; 374 notes use final-2023 SRS; moneyline prices, slope pairs and predicted probabilities absent throughout. This resolves file lineage, not original executed fit/calibration membership or pregame possession. No modeldata import or performance rerun. Five focused tests pass, 0 skips; 40 distinct tonight. Fresh NCAAFB root 38 entries/latest Dec30 review, no new pointer or admission. P6/P7 15/18/1 and Active 15/15/1 unchanged. B1–B5/B8 Partial, B6/B7 Pending. No user input required.
- [ ] NEXT N30-4 at 6 AM: reconcile eight earlier slots once; verify final source/coverage/numerical invariants without replaying performance experiments; inventory 40 distinct new test methods once, publish close and update/read back same Page with this night's accomplishments and prior close link. Carry original August producer/index/calibrator, exact 415 P7 training tuples, independent feature/training/quote/forecast clocks and receipt-bound new December evidence forward.


## December 30 night closed · 6 AM Chicago December 31 — N30-4
[Verified overnight close](OVERNIGHT_CLOSE_20261231.md) resumes 9d782f6; all eight earlier reports and sixteen evidence/test files read from current HEAD. Closing hash/coverage/summary arithmetic invariants pass, maximum difference 3.552713678800501e-15. Nine slots accounted for, no failed/missing/unverified report slot; 40 distinct unit methods counted once, 0 new unit methods and 0 performance/bootstrap replays at close. Overnight five new December finals: P6/P7 10→15 admitted,23→18 pending,1 quarantine; Active 10→15,15pending/1quarantine in separate31-game cohort. All updated paired intervals span zero. Frozen historical1075/963unchanged; six-tier/year diagnostics and all9week omissions complete,zero2024sharedweeks blocks matched-week provenance contrast. Three 2023 originals pinned;911→910FBS-involved population and42postseason labels reconcile,not original executed membership. FreshNCAAFBroot38/latestDec30review,no newclosepointer/admission. B1–B5/B8Partial,B6/B7Pending;noauthoritychange/inputneeded. Previousclose OVERNIGHT_CLOSE_20261230.md retained.
- [ ] NEXT N30-1d: pursue original August 30 producer/fit-test-calibration indexes/calibrator/execution receipts through Gambling NCAAFB Model and NCAAFB Data Clean; follow exact betting_2023(1).csv and connected betting_2023.parquet leads as separate source versions before any equivalence claim. Keep 415 P7 training tuples and independent clocks open; new receipt-bound December evidence is independent eligible work. No refit/import/promotion or repeated completed experiment.


## December31 night opening ·22:00Chicago — N31-1/N31-3
[Source-version parity](OPENING_SOURCE_VERSIONS_20261231.md) follows preanalysis f14e57d88536da635ef00a9087900c4495055d98. Exact betting_2023(1).csv recovered byte-identical to prior unnumbered CSV; Library Parquet recoveredSHA7e6276f6…f20d. All911uniqueIDs/9fields/8199cells agree including29missingline/total rows. All29haveavailable=True andsummary_pickcenter;flagalonecannotvalidatequote. No originalexecution/independenttimingreceipt. Fourdistinctfocusedmethodspass,0skips,countonceafterResourceWarningfix;prior40excluded,noexperimentreplay. Freshsource41entries/2laterreviewfolderswith3fileseach;reviewfetchesreturn7332bytefile references/noinlinetext,unverifiedbytes/noadmission. SeparateDriveParquetbyteparityunverified. P6/P7 15/18/1andActive15/15/1unchanged. B1–B5/B8Partial,B6/B7Pending.Noinputornewauthorityneeded.
- [ ] NEXT N31-3a materialize exact laterreview references 1o6xQ4BaHas99Rx2koq9gYyRJt1QwO7kx and1UNSdnQa_KZKeZCYPqkzkxaU6pPNVtGrd fromfolders12PAGu0kcUKK-aNgBVMHJQ4vFGMny4fys/15IHp3PlZq2y6hrOMApi6LEUCOHF0G0KU;pinbytes/receipt/sourcechain andcomparefrozen34/31eventsets/prior15admissionsbeforenewscoring. Originalproducer/index/calibrator/415P7tupleandindependentclockworkcontinues;N31-2jointcompletenessindependentfallback.No completedparity/performancereplay.


## December31 night ·23:00Chicago — N31-3a
[New source crosswalk](DEC31_SOURCE_CROSSWALK_20261231_2300.md) resumes057d76b,sameopeningplan. Bothlaterreviews/identicalgames-grades bytesrecoveredandpinned;oneevidenceset. Review→receipt064038c0…→manifest→794865byteESPNbodyfa5554b7…chainmatches,observedDec31 01:07:56.070223UTC. All34frozenparticipantspresent/match,33starts;ASUquarantineretained.31reviewIDs subset34;3omittedremainpending.15priorfinalscoresunchanged,22grademarginsmatch. Sourcecoverage22final/11pending/1quarantine,7newcandidates401874423/424/425/426/427/428/401915453;0admissions/0scoringuntilcontractchecks. AdmittedP6/P7 15/18/1andActive15/15/1unchanged.4newfocusedtests passafterrepeated-rowidentityguardfix,8distincttonight/prior40excluded. OriginalAugustsearchstillbuildreferencesonly,nofit/clockreceipt.Noinputneeded.
- [ ] NEXT N31-3b at00:00January1 verifyoriginal7-gamefrozenlock/forwardvectors/side/line/manualquote/clocks;admiteligibleonly,score21newcanonicalrecordscombine45savedpriorwithoutoldrescore. Predeclared10000game-leveldescriptivebootstrapseed20270101,allmarkets/differences/pushesretained. Activeownpriceincrementseparateafterward. Originalexecution/chronologyandjointcompletenessworkindependent.Noauthoritychange.


## December31 night ·00:00ChicagoJanuary1 — N31-3b
[Seven-final increment](SEVEN_FINAL_INCREMENT_20270101_0000.md) resumese307c2e,samepredeclaredplan. Original7-game lock/forward/source/vector/side/line/manualquote/declaredclock checks pass;7newgames/21canonicalrecords/42sides.45priorrecordsreusedunchanged,0oldprobabilitiesrescored. Coverage22admitted/11pending/1quarantine. Combined22P6/P7/marketBrier ML.218333/.217400/.192370,spread.301783/.304271/.245853,total.234162/.237161/.249129. NewspreadP7−marketBrier+.058418nominal95%[+.004647,+.117372],logloss+.127551[+.010740,+.259298],marketfavored;pointwisesmall-samplerepeated-interimlimits,nooperationalclaim. AllP7−P6intervalsspan0. P7n15→22Brierchanges−.015382/−.010797/−.026218,nofits.5newtestspass,13distincttonight/prior40excluded. Activeownpricen15unchanged;incrementnext. Originalexecution/independentclocksstillopen.Noinputornewauthorityneeded.
- [ ] NEXT N31-3c at01:00January1 originalActiveforward/receipt/own-pricequotechecksandsevennew-onlyscores,combine15savedoldrecords. OriginalDec20 13:45:26UTCprices,nosubstitution. Predeclared10000pairedgamedrawsseed20270101,allreferences/Brier/logloss/marginMAE/descriptivelimits. Thenoriginalexecution/chronology/jointcompletenesswork;no P6/P7experimentreplay.


## December31 night ·01:00ChicagoJanuary1 — N31-3c
[Own-price Active seven-game increment](ACTIVE_SEVEN_INCREMENT_20270101_0100.md) resumesfae152b,samepredeclaredplan. OriginalActive receipt/forward/quote pins pass;7newgames/14ML+14spreadquotesides atDec20 13:45:26UTC.15oldscoresunchanged,0oldrescore;Active22final/8pending/1quarantine,overlapsP6/P7's22/11/1notadditive. Combined22BrierR1.219104322/strength.219391222/Active.213016766/market.191913610. Active−market+.021103156[-.019680520,+.061974735];all9pairedintervalsspan0. ActiveBrierchangevsn15−.013509570,LL−.029174417,MAE−.123873957,samplechangesnotmodelchange.5newtestspass,18distincttonight/prior40excluded. Freshroot41/samelatestpointers,noadditionalsource;originalexecutionsearchstillstatementsonly.Noinputornewauthorityneeded.
- [ ] NEXT N31-2a predeclared refinement within existing fallback: exact910-rowSep11reconstructed2023layerjointcompleteness masks: AwayLine+SpreadDiff+AwaySRS+HomeSRS;plusAwaySlope+HomeSlope;TotalOFF+OverUnder. All4originalnote/bothdivisionstrata,missing-field intersections,safeSourceGameIDmembership;hashpin,nomissingfills/derivedfeatures/fits/probabilities/outcome-selection. Candidate availability only,not new modeldefinition/415P7executedtuplecertification. Originalreceipt/clocksworkindependent;no completedmarginalcoverage/pairedreplay.


## December31 night ·02:00ChicagoJanuary1 — N31-2a
[Joint input coverage](JOINT_INPUT_COVERAGE_20270101_0200.md) resumesf592a20,samepredeclaredplan. Exact910-rowSep11layerSHA36a17667…b26a;809spread4/0spread6/697total2complete. All697totalcomplete also spread4complete;112spread-onlyFCS;101neither. Final2023SRSnote contributes346/697(49.64%)jointcandidates,not pregame certification. All4notes/2divisions/8crossedcells/masks/safeIDsretained.5newtestspass,23distincttonight/prior40excluded;no fits/performance replay. Freshroot41/samepointers,originalexecutionsearchstillstatements,noreceipt. DecemberP6/P7 22/11/1andActive22/8/1unchanged.Noinputneeded.
- [ ] NEXT N31-2b exact saved NCAAFB_DB_MASTER_CURRENT_AUTHORITATIVE.csv / NCAAFB_DB_MASTER_WITH_2023_RECONSTRUCTED.csv: recover/pin versions then2023SourceGameID/eightfield crosswalk vs pinnedlayer,allnotes/duplicates/conflicts/missingretained. Propagated reconstruction is not independent originalproducer/415executedtuple evidence. No fills/fits/forecastrepair;receipt/newDecemberworkindependent.


## December31 night ·03:00ChicagoJanuary1 — N31-2b
[Original master propagation crosswalk](MASTER_2023_CROSSWALK_20270101_0300.md) resumes54f3d7b,samepredeclaredplan. Two saved September11masters recovered/hashpinned,both6888rows/53columns/910unique2023IDs. Earliermaster all7280eightinputcells exact;later293Decimaldifferences/265IDs,max6e-15,0missingness/labelchanges,all910IDstringsdecimalformat. All4notes/divisions preserved;finalSRSreconstructionpropagates,nofit/clockcertification.5newtestspassafterindependentoracleIDformatcorrection,28distincttonight/prior40excluded. Driveexact/broadenedsearchesempty;Librarybytesrecovered;root41/samepointers. Decemberunchanged,noreplay.Noinputneeded.
- [ ] NEXT N31-2c originalsavedNCAAFB_ML_MODEL_FINAL_2023_INCLUDED.xlsx:pinversion,inventorymodel/training/calibration/holdoutsheets/producerreceiptsand2023membership/source links. Separate originalexecutedmembershipfromreconstruction/modelsummary/proposed/replayedsplits;norescore/refit/pfills/415P7inference. Originalreceipt/newDecemberworkindependent.


## December31 night ·04:00ChicagoJanuary1 — N31-2c
[Original ML workbook inventory](ML_WORKBOOK_RECEIPTS_20270101_0400.md) resumesb596115,samepredeclaredplan. Exact9629byteexportSHAe523c7f4…0223recovered;6visible sheets/303nonblankcells/0formulas/names/externallinks/VBA/embeddings/gamelevelmembership. Pooled90/32minusobserved77/29=reconstructed2023 13/3,summaryarithmeticnotexecution. Referencedmaster910rows has0MLodds/probabilityfields;producer/samplegapremains. RawZIPnocoreproperties;readerdefaulttimestampdiscarded,noconflictclaim.5newtestspass,33distincttonight/prior40excluded. Root41/samepointers,Decemberunchanged,noperformancereplay.Noinputneeded.
- [ ] NEXT N31-2d originalNCAAFB_VALIDATION_TRACKER.xlsx:pinversion,inventoryactualGameIDs/splitlabels/duplicates/years/sourceproducerlinks;compare2023IDswithpinnedlayer/notes. Labelsarenotexecutedmembership/clockcertification. Norescore/refit/pfills/415P7inference;receipt/newDecemberworkindependent.


## December31 night ·05:00ChicagoJanuary1 — N31-2d
[Original validation tracker membership](VALIDATION_TRACKER_MEMBERSHIP_20270101_0500.md) resumes18ff2e8,samepredeclaredplan. Exact13920byteSHA4427cfe9…6785recovered;4sheets/35formulastextonly. History41uniqueIDs:2023Trainingbaseline15,2024Yes16,2025Yes10;0duplicates/labeloverlap. All15baselineIDsmaptofinal2023SRSnote/FBSFBS,notproofinputsconsumed. Register4NOverification/0capture,kickoff,featurecutoff,evidenceref;Reviewexplicitretrospectivereplay. No executedmembership/untouchedholdoutcertification.5newtestspass,38distincttonight/prior40excluded;root41/samepointers,Decemberunchanged,noperformancereplay.Noinputneeded.
- [ ] NEXT N31-4at06:00:verify8earlierreports/slots/hash/coverage/numericalinvariantsfrombranch,inventory38methods once,0performance/bootstrapreplays;reconcileopeningN31prioritiesand7uniquephysicalfinals,source/labelauditsseparate. Publishclose/updatePagecompletednightwithpriorcloselink/readback. Carryoriginalexecution/indexes/415P7tuples/clocksforward.


## December31 night closed ·06:00ChicagoJanuary1 — N31-4
[Verified overnight close](OVERNIGHT_CLOSE_20270101.md) resumes08685db;8earlierreports/8primaryevidence/8testsourcesfreshfromHEAD.38distinctmethods/0newclosemethods/prior40excluded;9slotsaccountedfor,no failed/missing/unverifiedreport slot. Sixsavedsourcepins pass;45oldP6/P7and15oldActiverecordsunchanged,7uniquefinals,21newcanonical+7Activescores. Savedmeansmaxdifference3.552713678800501e-15. Historical1075/963unchanged;originalCRLFSHAa93b…64e8vsGitLFSHA79bf…02cexactafterlineendingconversion,no valuechange. CoverageP6/P7 22/11/1,Active22/8/1. P7spread−marketBrier+.058418[+.004647,+.117372]nominalmarketfavored;allActive/allP7−P6intervalsspan0. Jointcoverage809/0/697,346jointfinalSRSnote;2masterspropagate;MLsummarylacks13gameinputs;tracker41labels/4unverifiedsnapshots—notexecution. Root41/samepointers,nocloseadmission;noauthoritychange/inputneeded.PreviouscloseOVERNIGHT_CLOSE_20261231.mdretained.
- [ ] NEXT originalAug30producer/index/calibratorreceipts/exact415P7featuretuples-order/independentclocks;followOct23trackerHistoryA47originalfinal_selected.csv/producerreceipts,notcompletedlabels/performanceaudits. Newreceipt-boundDecemberworkindependent. B1–B5/B8Partial,B6/B7Pending.


## January1 night opening ·22:00Chicago — N01-1/N01-3
[Original receipt search and later review inventory](OPENING_RECEIPT_SEARCH_20270101.md) follows preanalysis fc23057b051fa8997020e29588e5258a0a493973. Originalexecutableproducer/index/calibratorsearchstillblocked;exactfinal_selected/archivequeries0,knownnestedCSVonly,no newreceipt. Freshroot42/newDec31 14:05review,3originalsdownloaded/pinned;childhashespass,31matchups/22finalmarginsunchanged,0newgradeIDs/admissions/rescores. NewreportedDec31 05:14:24source receipt/bodychainunverified.4focusedtestspass,4tonight/prior38excluded. CoverageP6/P7 22/11/1andActive22/8/1unchanged. Noinput/authoritychangeneeded.
- [ ] NEXT N01-3a exact20261231T051418Z_693bd369 receipt/manifest/rawbody pins5f30…/e001… andfrozen34/31identity/start/quarantinecrosswalk;no same22rescore. Originalproducer/index/calibrator/415tuples/clocksworkindependent.


## January1 night ·23:00Chicago — N01-3a
[Later original source refresh](SOURCE_REFRESH_20270101_2300.md) resumes48b6ed8; same opening plan. Exact run20261231T051418Z_693bd369 receipt5f30…/manifest3b68…/808846bytebodye001… recovered and bound to review. ObservationDec31 05:14:24.762546UTC;47sourceevents,34/34participants,33starts,ASUquarantine retained.22priorfinalscores/22grademargins unchanged;3reviewomittedIDs pending. P6/P7 22/11/1,Active22/8/1;0newfinals/admissions/rescores/fits/bootstrap.5newfocusedmethods pass,9distincttonight/prior38excluded. Originalchat/executionsearch still no receipt/exactchataccess;no userinput needed.
- [ ] NEXT N01-1b locate original football feature-source package via build_features.py/build11.py/ratings_tail.py/LINEAGE.csv/FILE_SHA256.csv; pin recovered version and inspect original Aug/Oct producer/index/calibrator references, distinguish later reconstruction. Exact415tuples/ML13IDs/independentclocks and freshDecember evidence remain open. N01-4 midnight checkpoint keepsJanuary1night.


## January1 night ·00:00ChicagoJanuary2 — N01-1b
[Feature-package recovery/access checkpoint](FEATURE_PACKAGE_ACCESS_20270102_0000.md) resumesa13c0b8; sameopeningplan. ExactGAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip metadata version1/18786561bytes located; download failed beforetransfer HTTP401hostedapps tools/list. No bytes/hash/members/executionreceipts verified. Exact/broadenedDrivepackage searches0;freshcompleteNCAAFBroot42/samelatestreview. P6/P7 22/11/1andActive22/8/1unchanged;0admission/rescore/fits/bootstrap/newtests,9distincttonight/prior38excluded. Partialsourceaccess,not wholejobblock;noauthority/inputneeded.
- [ ] NEXT N01-1c exactGAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip lead: recover/pin original referencedNovember8footballauthority/buildermanifest and inspect previouslyunauditedfootballproducer/index/calibratorreceipts ifavailable. November12packagebytes remainpendingserviceaccess;no blindfailedtransferrepeat.415tuples/ML13IDs/clocks/newDecember workremainopen.


## January1 night ·01:00ChicagoJanuary2 — N01-1c
[Recovered football authority archive inventory](AUTHORITY_ARCHIVE_INVENTORY_20270102_0100.md) resumese26e1f8,sameplan. Savedfiletransfer succeeds;outer15115185bytesSHA6d1ad…/nestedfootball1606444bytesSHAd69c…44membersmatchmanifest.241uniqueweeklyfeatures(56/56/62/67),761uniqueschedule;74provenancerows/62IDs,12redundant/0scoreconflicts/62scheduleagreements. Originalbuild11missingupdated_schedule2026.csvandfeatures_weeks8_10.csv;laterclosure replaynotAugproducer/index/calibratorreceipt.4newtestspass,13distincttonight/prior38excluded. Root42/samelatestreview;December22/11/1andActive22/8/1unchanged;0admission/rescore/fits/bootstrap. Noinput/authoritychange.
- [ ] NEXT N01-1d freshsuccessfultransferestablishesaccessrecovery:one standardattempt exactNovember12feature-sourceZIP;pinbytes/membermanifests/footballproducerreferences/missingbuild11CSVsifpresent. No repeatedparity/performance/fit or blanketpregame/holdoutcertification. Original415tuples/ML13IDs/clocksopen.


## January1 night ·02:00ChicagoJanuary2 — N01-1d
[Feature-source package version crosswalk](FEATURE_PACKAGE_CROSSWALK_20270102_0200.md) resumescba92d5,sameplan. November12ZIPrecovered18786561bytesSHA77d763…/198members;70footballmembersmatchglobalmanifest. Nov2internalmanifest19/23match,4staleoutputhashesretained. Nov8vsprior44members43byteequal,1provenanceCSVsemanticequalexcludingSource/orderwithmultiplicity. TwooriginallymissingbuilderCSVsavailableascopiedNov2bytes:761schedule/174featureIDs;notoriginalexecutionreceipt.4newtestspass,17distincttonight/prior38excluded;0fits/rescore/admission/bootstrap. Root42/samelatestreview;December22/11/1andActive22/8/1unchanged. Noinput/authoritychange.
- [ ] NEXT N01-1e exactNov2feature-rebuildoriginalarchive/versionvia build_features.py/FILE_HASHES.json/fourrecordedexpectedhashes;recoverolderoutputbytesandcompareschema/IDs/values/nullsbeforeequivalence. No repeatedparity/producerexecution;originalAug/Octindexes/calibrator/415tuples/ML13IDs/clocksremainopen.


## January1 night ·03:00ChicagoJanuary2 — N01-1e
[Original November2 source-version reconciliation](NOV2_SOURCE_VERSIONS_20270102_0300.md) resumes222af02,sameplan. ExactdatedZIP414484bytesSHA4efdb…recovered/24members/23manifesthashespass. Fouroldhashesmatchoriginalbytes;20membersinclall3savedscoretablesbyteidenticaltorecovery. Keyedschema/IDs/nullsunchanged;SRS534cellsmax1.7e-13,174featuretable173SlopeDiff/173Zdifferencesmax5.8e-14/1.94e-14;112provenanceIDs110Sourcepathchangesonly. No byteidentity/independentclock claim;originalAugexecutionstillopen.4newtestspass,21distincttonight/prior38excluded;0fits/rescore/admission/bootstrap. Root42/samelatestreview/Decemberunchanged. Noinput/authoritychange.
- [ ] NEXT N01-1f exactNCAAFB_CONTINUOUS_SCORING_SUPPORT.zip recovery/pin/manifestandproducerreferencesfororiginalexecutedsplit/index/calibrator/Aug-Octlineage;no archivedscorer/performance/parityreplay.415tuples/ML13IDs/clocksremainopen.


## January1 night ·04:00ChicagoJanuary2 — N01-1f
[Continuous support source/posterior inventory](CONTINUOUS_SUPPORT_INVENTORY_20270102_0400.md) resumesd08ce2e,sameplan. Exact264233byteZIP/SHA021852…24memberspinned;3sourcehashesmatch/4immediateinputspresent. Static score.pycallsfullsamplefit120;notexecuted.14400unique120×120posteriorgridfinite/nonnegativeweights,sum.999999999999998,SHA2779…sameNov2posteriorartifact. Fourreferencedouteranalysisfilesabsent—notoriginalAugexecution/independentclockreceipt.4newtestspass,25distincttonight/prior38excluded;0fit/scorer/optimizer/rescore/bootstrap/admission. Root42/samelatestreview/Decemberunchanged. Noinput/authoritychange.
- [ ] NEXT N01-1g exactNCAAFB_SLOPE_CALIBRATION_SUPPORT.zip recovery/pin/sourcehashes/producer-indexevidenceforfourmissingannualfoldmembers;reuseexisting41/26membership/results,no fit/performance replay.06:00once-countedclosepending;415tuples/ML13IDs/clocksopen.


## January1 night ·05:00ChicagoJanuary2 — N01-1g
[Slope support dependency closure](SLOPE_SUPPORT_CLOSURE_20270102_0500.md) resumes585ff83,sameplan. Exact81890byteZIP/SHAd26ede…22memberspinned;4missingannualfoldfilesrecovered;4sharedcontinuousfilesbyteidentical. Upstream1141rowsourceSHA862d…matches;bothimmediateanalysisinputspresent. Archivedproducer/staticchronologicalrulesinspected,notexecuted;41/26resultsreused,noupstreamAug/final_selectedexecutionorclockcertification.4newtestspass,29distincttonight/prior38excluded;0fit/scoring/optimizer/bootstrap/admission. Root42/samelatestreview/Decemberunchanged. Noinput/authoritychange.
- [ ] NEXT N01-4at06:00verify8earlierbranchreports/evidence/testsources/sourcepins/coverage/numericalinvariants;count29methods once,0performance/bootstrapreplays;reconcileN01-1/2/3/4and0newfinals,sourceavailabilityvsoriginalexecution. Publishclose/Pagecompletednightwithpreviouscloselink/readback. OriginalAugproducer/index/calibrator/Octfinal_selected/exact415tuples/ML13IDs/clocksforward.


## January1 night closed ·06:00ChicagoJanuary2 — N01-4
[Verified overnight close](OVERNIGHT_CLOSE_20270102.md) resumes48c1cb8;8earlierreports/8evidence/7testsourcesfreshfromHEAD.29distinctmethods/0newclosemethods/prior38excluded;9slotsaccountedfor,0failed/missing/unverifiedreportslots. Originalsourcepins/coverage/versionbounds/posteriormass/sourceclosureinvariantspass. Canonicalhistorical/P6-P7/Activescoreartifactsbyteunchangedvsopening;0newfinals/scores/fits/bootstrap. Source-recoveryadvanced:5outerZIPs/1nestedfootball,70footballmanifestmembers,4Nov2hashversionsreconciled,maxnumericdifference1.7e-13/scoretablesbyteequal,2builderdependencies/4annualfoldfilesavailable;originalexecution/clocksnotcertified. MidnightHTTP401resolved2AM,historicalattemptretained. Root42/samepointer;P6/P7 22/11/1,Active22/8/1. PreviouscloseOVERNIGHT_CLOSE_20270101.mdretained;noauthority/inputchange.
- [ ] NEXT traceoriginalstrict_close_universe/final_selectedproducerandindependentclockreceiptsthroughNCAAFB_SEGMENTATION_SUPPORT.zip/manifests;reusecompletedcomparisons. CarryAugproducer/executedindexes/calibrator/exact415P7features-order/ML13IDs-inputs/clocksforward. B1–B5/B8Partial,B6/B7Pending.
