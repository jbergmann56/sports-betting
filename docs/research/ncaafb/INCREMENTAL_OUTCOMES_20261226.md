# December 26 night — incremental postseason outcomes

N26-3a resumes the opening plan from commit9ac9ae3e35d8c02ac30660ea59f8625de969f298. The night identity remains December26 through the December27 close. Branch research/ncaafb-plan-b-20261129 is authoritative. PR26 is closed and unmerged, retained as historical context.

## Objective and hypothesis

Test whether two newly observed finals support additional scoring of unchanged frozen P6/P7 and Active forecasts. Compare the two new games with their same-quote market baselines, then update combined summaries using saved prior score records. This is a recorded-lock outcome diagnostic. Independent pregame feature/training/quote possession remains unestablished.

## Sources, population and chronology

The required evaluator, latest plan, probability contract and reporting instructions were read first. New source run20261226T063139Z_8e552d69 supplies the original receipt, source manifest and ESPN postseason body, observed December26 at06:31:40.852680UTC. Receipt/body/manifest hashes and observation ordering are checked. The body has47events and20finals. Its SHA256 is453ada717c85425caa1c7f73355bf8973ff7c946bf547d5800640b6758262660.

The original saved research ZIP SHA256723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5 supplies the pinned P7 lock,204side records for34games, Active receipt and31-game forward file. Their original pins are checked before use. Prior eight-game scores were freshly read from committed20261225_opening/outcomes.json, SHA256358fab9c7995cc1c471b9402a493d2139e138e05f0678ec94fb35baa76825cf6. Exactly24old market score records and8Active score records are reused unchanged.

Only two previously pending IDs are admitted. Require numeric event/participant IDs, explicit away/home orientation, unambiguous final state, integer scores, original start match and observation after start/seal. All six original quote sides, side symmetry, probability vectors, source hashes and declared forecast chronology pass.

| New final | Away–home | Original start UTC |
|---|---:|---|
|401874415 Wyoming–Tulane|34–26|Dec24 19:30|
|401874416 SanDiegoState–UNLV|25–47|Dec25 00:00|

Roster coverage changes from8final/25pending/1quarantined to10final/23pending/1quarantined. ArizonaState–Washington remains quarantined. Other source finals outside the frozen roster are excluded. Six new canonical market records and12quote sides represent only2games. Active uses these same2games and adds no independent sample.

P7NCAAFB_P7_JOINT_TILT_20261219_V1 and baseP6NCAAFB_JOINT_ANALOG_P6_20261219_V1 retain declared feature cutoff December15 at22:18:26UTC, manual quotes December20 at03:41:49UTC, receipt03:43:08.110644UTC, P7 score04:48:28.347240UTC and seal04:48:29.002828UTC. ActiveNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 and R1NCAAFB_BOWLS_SRS_PFPA_20261218_R1 retain separate13:45:26UTC quotes and17:56:59.454892UTC freeze. No new forecasts or odds were acquired.

## Method

Score one canonical Away ML/spread or Over total side per game. Signed lines use Decimal settlement arithmetic. Retain original win/push/loss vectors, their three-category half-Brier and log loss. For comparison with market, use decisive p_win/(1-p_push) and normalized two-sided American implied probabilities. Opposite sides validate coherence without enlarging sample size. No observed pushes occur in the two new games or combined10.

Only new forecasts are scored. Combined point estimates average the24saved old and6new score records. Combined intervals resample stored game score differences, not old forecasts. Bootstrap uses10000draws, seed20261226 and pointwise95% percentile intervals. Two-game intervals are especially unstable. No season, parameter, selection, multiple-comparison or interim-monitoring uncertainty is modeled.

## New and combined results

| New two-game Brier | P6 | P7 | Market |
|---|---:|---:|---:|
| Moneyline | 0.237605 | 0.236583 | 0.202811 |
| Spread | 0.278595 | 0.277411 | 0.247844 |
| Total | 0.206167 | 0.239150 | 0.247844 |

P7-minus-P6 on new games is-0.001021ML,-0.001183spread and+0.032983total. P7 has slightly lower ML/spread error than P6 on this increment, while totals error is higher. P7 trails the market on new ML/spread and has a small uncertain totals advantage.

| Combined Brier,10games per market | P6 | P7 | Market | P7 minus market |
|---|---:|---:|---:|---:|
| Moneyline | 0.240552 | 0.241449 | 0.180895 | +0.060553 |
| Spread | 0.338015 | 0.342881 | 0.246815 | +0.096066 |
| Total | 0.225356 | 0.231722 | 0.248936 | -0.017213 |

| Combined log loss | P6 | P7 | Market |
|---|---:|---:|---:|
| Moneyline | 0.675028 | 0.677629 | 0.540547 |
| Spread | 0.887530 | 0.900511 | 0.686776 |
| Total | 0.643555 | 0.656409 | 0.691018 |

Combined P7-minus-market Brier nominal95% intervals are ML[-0.008879,+0.133750],spread[+0.006843,+0.195727],total[-0.049716,+0.021198]. All P7-minus-P6 Brier intervals include zero. The spread interval now excludes zero in favor of market, within this small interim diagnostic. It does not establish a general prospective performance conclusion.

Separate Active binary Brier at its own frozen prices is0.236063 versus R10.238867, strength0.238709 and market0.179892, on the same10games. Active log loss is0.662480 versus R10.670786 and market0.538494. Margin MAE is19.040271points versus R119.034149 and market16.35. These point comparisons support no promotion or sizing change.

Relative to the earlier8-game P7 Brier, combined10-game values change from0.242665→0.241449ML,0.359249→0.342881spread and0.229866→0.231722total. Those changes reflect additional outcomes, not a model modification. Historical November2evaluation and completed61/111/119studies remain closed.

## Validation and limitations

python3 -m unittest test_n26_incremental_outcomes -v passes7tests,0skips. They cover final identity, changed starts, wrong participants, premature observations, incomplete finals, signed lines/pushes and aggregation of stored score records. Independent Decimal weighted-score checks pass within1e-14. Assertions confirm prior24market and8Active records remain exactly unchanged, sixnewmarket rows and10/23/1coverage. This night has13unique focused methods including6opening tests. Previous-night52were not rerun.

No old probability record was rescored. No archived scorer/fitter/fetcher was executed. No full-application-suite, frozen-regression or CI-success claim. Safe code/tests/results/docs are synchronized, with Git readback and available checks inspected after publication.

Independent historical possession, original manual writer, distinct P6 runtime/full ordered tuples, Active fit identity, four historical manifest variants, Week11 producer/status binding, Texas–Wake provider crosswalk and quarantine timing remain unresolved. Calibration, robust prospective validation, return/ROI, portfolio sizing and actual cash P&L are unavailable. No modeldata import receipt is claimed. Model/tier/eligibility/sizing/operational authority remains frozen.

## Full plan and next task

N26-1fixed-rule audit complete. N26-3a incremental two-game outcome validation complete. N26-2producer/status/chronology recovery remains open. N26-3further validation awaits new supported sources. N26-4checkpoint and sync ongoing, December27 close pending. BroadB1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial; B6portfolio/sizing and B7promotion Pending.

Fresh December26folder inventory still shows only this recovered run; no later saved outcome run was located there. NEXT N26-2a inspect its primary_receipt.json and run_archive.json for original producer/source pointers. Follow only exact pinned original-runtime/quote/feature receipt leads, keeping current implementation identity distinct from frozen P6/Active execution. Exclude account artifacts and do not acquire odds. Continue new-only saved-outcome screening independently. No user decision needed for this read-only recovery.
