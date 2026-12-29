# December 28 night · 3 AM checkpoint, December 29, 2026

Resumed branch HEAD 7a2c666371a5a64f709604599d2a6cf77337e76b. Read the required evaluator, latest PLAN_B and final pending task, probability contract and reporting instructions first. PR #26 remains closed and unmerged. The opening plan continues across midnight. Preanalysis was recorded before work in evidence/primary_preanalysis_20261229_0300.md.

## Objective, plan and decision criteria

1. N28-2e diagnose the one team-pair match without an exact October audit week/line match. Then check the primary sources for the eleven reference-only forecasts left at 2 AM.
2. N28-3a retain the Dec 27 receipt/ESPN snapshot recovery task. Earlier searches and folder retrievals returned no bytes. No new pointer justified repeating those attempts here.
3. N28-4 publish safe evidence, verify GitHub and refresh the existing Page. The final close remains pending at 6 AM.

The hypothesis was that different archived quote versions explain the mismatch and that cited school sources support the stored scores. Baseline coverage was 1,796 stored-score/fixture records plus 13 October reference/audit records, including two primary checks completed at 2 AM. Another 130 forecasts were unlinked.

Require the original forecast’s identity and line for grading. A primary source must name both teams and their final scores. Keep audit line differences visible and leave quote observation times unverified. Expected deliverables were a mismatch decision, source-specific verification receipt, this report and the updated Page.

## Sources, population and method

Reused immutable original Gambling masters, FINAL_LATE_PROSPECTIVE_AUDIT.csv and the October/November research archives recovered in prior runs. Their exact hashes remain pinned in the 2 AM receipt and baseline commit. The original historical chats and attachments were prioritized during earlier recovery. Exact originating chat titles, fit membership and preprocessing remain unverified.

Selected eleven forecast records across nine game keys, excluding the two reversals checked at 2 AM. Two keys have multiple distinct forecasts. Original dates are blank on eight of these eleven records. The other three retain November 23 or November 30 dates. A unique blank date in an earlier join is not independent date evidence. Publication dates and URL dates do not establish quote observations.

Read nine official school sources. The JSON receipt records archived and checked URLs, scores, retrieval outcomes and the additional original-line record. Web source bodies were not persisted and no byte hashes are claimed for them.

## UTSA–Army mismatch

The original 2024 week-15 source contains UTSA +6.5 and +7, both dated November 30, 2024, with blank scores. The October source features and both audit methods retain +6.5. The unmatched forecast uses +7 away.

Army’s official box score for event 15156 confirms UTSA 24–Army 29. The original +7 forecast therefore has margin 24 − 29 + 7 = +2 and remains a win. This creates a separate retrospective primary-score link using the original line. Its exact October audit-line match remains absent. Neither quote was changed or substituted.

Source https://goarmywestpoint.com/sports/football/stats/2024/utsa/boxscore/15156.

## New primary checks

| Original game key | Primary away–home score | Forecast records checked now |
|---|---:|---:|
| 2024 week 13 North Texas–UTSA | 27–48 | 1 |
| 2024 week 13 Hawaii–Utah State | 10–55 | 1 |
| 2024 week 13 Syracuse–California | 33–25 | 1 |
| 2024 week 13 Oregon State–Air Force | 0–28 | 1 |
| 2024 week 13 Arizona State–Kansas State | 24–14 | 2 |
| 2024 week 13 Washington State–New Mexico | 35–38 | 2 |
| 2024 week 14 Air Force–Nevada | 22–19 | 1 |
| 2024 week 15 UTSA–Army | 24–29 | 2, including the additional +7 forecast |
| 2024 week 15 Wyoming–Washington State | 15–14 | 1 |
| Total | 9 game keys | 12 forecast records |

All eleven previously reference-only forecasts agree with primary scores and retain win grades. The additional +7 UTSA forecast also remains a win. No new grade reversal or push was found. The two reversals checked at 2 AM remain prior work and were not rechecked.

All thirteen October reference/audit forecasts now have primary score checks across two runs. The additional original-line forecast raises records with some retrospective score evidence from 1,809 to 1,810 of 1,939, or 93.30% to 93.35%. Unlinked forecasts fall from 130 to 129. The earlier 1,796 records retain their individual evidence states. The entire 1,810-record population is not certified as primary-verified or untouched out-of-sample.

## Retrieval findings

All nine fixture checks completed through official school sources. Exact URLs are in evidence/primary_followup_20261229_0300.json.

- Syracuse’s saved text-schedule URL returned an unrelated Iowa State schedule. The official November 16 Syracuse recap confirmed 33–25.
- Army’s news URL initially opened, then became inaccessible during follow-up retrieval. Its official box score supplied the final.
- Air Force–Nevada’s URL slug says 21–19. The fetched headline and article report 22–19 and identify the Saturday, November 23 game. The article body supports the score.
- Wyoming’s saved .aspx URL redirected to its current recap, which confirms 15–14.
- North Texas, Utah State, Air Force, Kansas State and New Mexico article bodies also agreed with their archived scores.

These checks support retrospective source and grade consistency. Original bookmaker capture, training membership, preprocessing, feature availability and independent forecast clocks remain unverified. Repeated game keys and selected source availability prevent treating forecast records as independent trials. There is no sampling interval for these finite source checks. New Brier/log-loss changes, calibration gains, held-out or prospective advantages, actual cash P&L and modeldata import receipts remain unavailable.

## Frozen comparison and boundaries

The December cohort remains 34 games/204 contracts, December 21, 2026–January 3, 2027, with 10 admitted, 23 pending and one quarantined. No new December outcome or probability was added.

P6 is NCAAFB_JOINT_ANALOG_P6_20261219_V1 and P7 is NCAAFB_P7_JOINT_TILT_20261219_V1. Their declared feature cutoff is December 15 at 22:18:26 UTC and manual quote time December 20 at 03:41:49 UTC. P7 scoring/sealing times are 04:48:28.347240/04:48:29.002828 UTC. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains separate 13:45:26 quote and 17:56:59.454892 freeze times. Independent chronology remains unverified.

Prior n=10 decisive Brier scores are unchanged.

| Market | P6 | P7 | Same-quote market |
|---|---:|---:|---:|
| Moneyline | 0.240552 | 0.241449 | 0.180895 |
| Spread | 0.338015 | 0.342881 | 0.246815 |
| Totals | 0.225356 | 0.231722 | 0.248936 |

The prior P7-minus-market spread difference remains +0.096066 with nominal 95% interval [+0.006843, +0.195727]. All P7-minus-P6 intervals include zero. No promotion, model, tier, sizing, eligibility, operational betsheet, wager or import change occurred. Private account information was excluded.

## Tests, plan and next task

No research code change required new unit tests. Receipt checks passed for nine unique game keys, twelve newly checked forecasts, the original +7 margin and coverage arithmetic. Nine primary fixture checks were completed. Prior 24 nightly unit methods and six interactive tests were not rerun. The nightly unit-test total stays 24.

| Plan | Status and remaining work |
|---|---|
| N28-1 | Bounded audit complete, BYU board alias open |
| N28-2e | Mismatch diagnosis and nine primary fixture checks complete |
| N28-2 | Original fit, runtime, quote and chronology evidence open |
| N28-3a / N28-3 | Receipt/source unavailable, new-only validation pending |
| N28-4 | 3 AM checkpoint recorded, final close pending |
| B1 Segmentation | Partial, stage and identity work open |
| B2 Spread | Partial, score provenance advanced, tier validation open |
| B3 Moneyline | Partial, price, consistency and tier work open |
| B4 Totals | Partial, ranges and calibration open |
| B5 Validation | Partial, membership and independent timing open |
| B6 Portfolio and sizing | Pending |
| B7 Promotion and release | Pending |
| B8 Probability and eligibility | Partial, supported coverage open |

Blockers include 129 unlinked forecasts, blank original dates, unverified fit membership/clocks, the missing manifest Parquet, original postseason repair receipt, Dec 27 receipt/snapshot, manual quote writer/digest, three P6 runtime identities, ordered 415 P7 tuples, Active fit, four November 2 variants, Week 11 bundle, Texas–Wake/BYU crosswalks, quarantined kickoff and later eligible finals. No user input is needed.

Next N28-2f characterize the 129 remaining forecasts by week, game key and line multiplicity. Check whether named recovered masters retain exact score/event-ID evidence and prioritize new source pointers. Refresh December source pointers before close when warranted. Preserve the December 28 night and the previous completed-night summary.
