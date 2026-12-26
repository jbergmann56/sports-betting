# Historical raw-to-normalized quote audit — N25-1e

December25 night, December26 03:00 Central checkpoint. Baseline 1a7a77bd8b8141d09cde9d8980b32490c1d9f82d, research/ncaafb-plan-b-20261129. PR26 closed/unmerged, historical only.

## Objective and hypothesis
Test whether the129 archived November2/November8 events preserve source event identity, home/away orientation, full-game market/side, quoted line, American price and listed start after normalization. Hypothesis: source-to-normalized parity can support explicitly retrospective use of unchanged forecasts without resolving independent pregame possession. No new quote acquisition, model fitting or outcome performance scoring.

## Sources, dates and inclusion
Pinned migration and nested feature-package identities are inherited from ARCHIVE_RECOVERY_20261226.md and HISTORICAL_CHRONOLOGY_20261226.md. Original private copies remain in n25e_inputs. Only two archived raw responses and their quoted_lines.csv files are read; four exact hashes/sizes are recorded in evidence/20261226_quote_parity/result.json.

November2 raw SHA e75585d7471dbe453a67abe09b927274d7171c8ed63e4503bde2d26b60c4c1c9 and normalized0e77a87655d353cf35fc5e88cc2d7f9ab3ca27b58f2f83977f9da2bb857818d0 contain62events. November8 raw dc62c4272066b752525ac2dd95988fe233dce7cdb2b4aed9c208274510c95226 and normalized18a9fa4069249314aa844ed0a1bc2a5bd14fc43494d562a39ae84d7576126a6c contain67events.

Only original open main Game markets with live=false are compared. Alternative periods are excluded. Raw competitors' explicit home flags and outcome competitor IDs establish orientation. No inference from display order. Exact names are compared after only whitespace and (#rank) suffix removal. Dates are converted to America/Chicago for equality of listed starts. A listed start is not an observation clock. Decimal comparisons normalize EVEN to+100; missing prices remain missing.

## Results
| Audit quantity | November2 | November8 | Combined |
|---|---:|---:|---:|
| Exact event IDs / matching events | 62/62 | 67/67 | 129/129 |
| Available main-market side contracts | 372 | 400 | 772 |
| American-price comparisons / mismatches | 372/0 | 400/0 | 772/0 |
| Side-line comparisons / mismatches | 248/0 | 268/0 | 516/0 |
| Team-name comparisons / mismatches | 124/0 | 134/0 | 258/0 |
| Listed-start comparisons / mismatches | 62/0 | 67/0 | 129/0 |
| Missing side contracts preserved | 0 | 2 | 2 |

BostonCollege–NotreDame event33386565 has no raw ML market and two blank normalized ML fields. The archive supports400of402potential side contracts forNovember8. The first strict completeness check stopped on this event; the final auditor records missing source contracts explicitly and checks for any fabricated normalized price. This is coverage handling, not a source repair.

All available source prices and lines match, including signs and side orientation. Contract event/market/outcome/price ID digests are stored for reproducibility. This validates these specific normalized quote values, not the missing December P6 manual writer or any broader normalization implementation.

## Model identity, clocks and limitations
Historical spread release NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 and frozen challenger FROZEN-CONTINUOUS-v1-20261023 retain their original roles; ML and totals are shared components. Declared quote clocks2026-11-02T15:13:19.962243Z and2026-11-09T03:31:31Z, with completedWeek9/Oct31 andWeek10/Nov7 feature cutoffs. Independent response/forecast/feature possession receipts remain unavailable. No current-page or new odds substitution.

Prior audit's four November2 derived-file manifest mismatches and November8 all201-row Unscored status remain unresolved. Quote parity does not clear them. Stored probabilities are unchanged and missing values remain explicit. No accuracy, calibration, expected return, ROI, held-out/prospective performance or actual cash P&L estimated here.

Separate existing postseason P7 NCAAFB_P7_JOINT_TILT_20261219_V1/P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 retains declared Dec15 22:18:26Z feature cutoff,Dec20 03:41:49Z manual quote and P7score/seal04:48:28.347240Z/04:48:29.002828Z. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains separate13:45:26Z quote. The8admitted/25pending/1quarantinedpostseason count and earlier metrics remain unchanged.

## Independent retrospective lead — N25-3b preliminary coverage
A new bounded screen matched numeric target IDs and completed-final flags for all62 November2 target games in28archivedNovember8 source files (week10.json,nov7.json and26summaries). Repeated scores have0conflicts. Sources/hashes andcounts are in coverage_probe.json. This is preliminary ID/final-state coverage only; participant identity, original line settlement and valid probability-cohort joins remain pending. No new games admitted or scores recomputed. No repetition of the completed61Week12finals/111-game/119-game studies.

Fresh saved daily-root screen still24direct entries,dated folders throughDec24. No new postseason outcome evidence found.

## Tests, change and plan
Command python3 -m unittest test_n25f_quote_audit -v passes8tests,0skips. Synthetic tests verify exact parity/rank/time normalization, changed-price detection, competitor-side conflicts, duplicate contracts, missing ML preservation, fabricated missing ML detection, wrong-period exclusion and EVEN/missing/nonfinite handling. Night total39unique focused methods;earlier31notrerun. Auditor source run has0differences. Synthetic tests and archive parity do not establish prospective performance. No original scorer executed.

Safe audit code/tests/results/docs synchronized;Git readback and available workflows/statuses inspected after publish. No full-suite/frozen-regression/CI-success claim. Frozen releases,tiers,eligibility,sizing andoperationalbetsheet unchanged. No modeldata import claimed.

N25-1e complete. N25-3b preliminary62-IDfinal coverage complete,admission/settlement pending. N25-2independenttiming/laterobservations andN25-3remainingvalidation open. N25-4ongoing,06:00close pending. BroadB1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial;B6portfolio/sizing andB7promotion Pending.

NEXT N25-3b bind62target final identities and original quoted contracts to unchanged November2stored forecast rows. Score only nonmissing original probabilities after supported participant/score joins. Report paired model/market descriptive errors and missing/push coverage,with game-based uncertainty where supported. Keep declared-history/manifest/status/independenttiming limits explicit. Do not recompute model probabilities,fit,impute,changeoriginaleligibility,repeatcompletedpairedstudies orclaimprospectivevalidation. Continue new-onlysavedscoreboard screen independently. Existingmanual/P6runtime/fulltuples/Activefitidentity/Texas–Wake/start-changeblockers persist. No user decision required.
