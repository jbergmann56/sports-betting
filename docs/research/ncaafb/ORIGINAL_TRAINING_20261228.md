# Original football training records and 2025 label audit

December 28, 2026 Chicago time · B2/B3/B5 · User-directed follow-up to N28-2 at 9fa976f03edd1cbabdf1f314404f9ac1bd7a1d5c. Separate from scheduled checkpoints. No change to N28-3a or the frozen research plan.

**Decision.** Exclude the original August 2025-season spread validation from reliable performance baselines. The September cleanup discussion had already identified invalid labels. This audit quantifies their impact on the exact saved validation keys. The September reconstruction also covers 415 of 415 later 2023 P6 event IDs. It does not establish the original P7 input values, order or timing.

## Sources and question

Searched Gambling for NCAAFB Model and NCAAFB Data Clean, then followed dated conversation records, file origins and the entire Aug 29–Sep 3 UTC Gambling file listing (65 entries), including exports with no NCAAFB prefix. Individual files have originating thread IDs. Search did not independently establish the titles of those threads. Times below are 2026 UTC metadata or dated discussion references, never observation times. No account data, source rows or private conversation identifiers are included.

Hypothesis: the apparent 2025 spread holdout could reflect stale outcome fields. Compare its saved grade signs with stored lines and repaired score margins, keeping identical keys and counting each game once. Check whether later historical files also establish the December P7 calibration inputs. See [input hashes and aggregate counts](evidence/original_training_20261228.json) for the ten exact inputs to the [audit](../../../scripts/research/ncaafb_original_training_audit.py).

## Initial construction and split evidence

- Aug 30 02:39. NCAAFB_DB_CLEAN.csv has 4,572 observations and 3,018 distinct season/week/away/home keys. Repeats were intentional. Seasons are 2018, 2020, 2021, 2022, 2024 and 2025. The 2025 portion covers weeks 1 and 4 only. Both scores were blank on all 190 rows, yet Away SWin was populated. The 06:23 score update filled 190 rows but retained those spread flags. NCAAFB_DB_MASTER_2025_REPAIRED.csv (Sep 10 23:23) supplies the independent calculation check on margin using the same scores and lines. It is a later repair, not an independently observed game feed.
- Aug 30 04:33–05:16. SPREAD_MODEL_EARLY_NESTED.csv, SPREAD_MODEL_WEEK8_NESTED.csv and FINAL_PROSPECTIVE_SPREAD_FRAMEWORK.csv distinguish model exploration from the final early and late specifications. Earlier seasons were described as training folds. Early inputs were away line, spread difference, previous-season SRS difference and missing/sentinel flags. Week 8+ switched to current SRS and added slope difference. The separate 4-week slope rule and the intended prior-season cutoff through week 7 appear in the Aug 30–31 discussions. Actual historical feature availability remains unverified.
- The files FINAL_EARLY_PROSPECTIVE_AUDIT.csv and FINAL_LATE_PROSPECTIVE_AUDIT.csv contain historical test outputs. Their names do not establish prospective timing. The late file includes 90–92 week codes. No silent regular-season restriction was imposed.

| Archived spread test | 2021 rows / keys | 2022 | 2024 | 2025 |
|---|---:|---:|---:|---:|
| Early | — | 741 / 470 | 573 / 307 | 166 / 83 |
| Late | 371 / 333 | 562 / 285 | 754 / 377 | — |

Aug 30 06:29 discussion described a separate away-win logistic model trained through 2024 using away line, spread difference and SRS difference. The 2025 file supports 176 complete candidate observations / 88 keys and 164 with both moneylines / 82 keys. This matches reported counts only. The discussion reported same-sample log loss 0.5620 versus 0.5571 no-vig market (difference +0.0049). Predictions, training membership, coefficients and execution receipt have not been verified. Do not compare the broader reported 0.5262 to the narrower market sample. The later Oct 3 UTC V1.1 spread eligibility export contains 1,541 rows including 310 from 2023. It is a different calibration population.

## Label check

EARLY_2025_GAME_LEVEL_VALIDATION.csv (04:57) and the 2025 early audit (05:16) agree on the same 166 away-side records. From 95 keys, seven have no away line and five more lack an away line price. The 83 retained keys each occur twice. Both records agree on line, repaired scores and grade sign. Saved signs agree with both the stale flag and the sign of the away line on every key. Use away score minus home score plus the archived away line, with zero a push. Every computed margin agrees with the September repair. Return magnitude is ignored.

| Fixed population | Archived W–L–P | Score-based W–L–P | Nonpush win rate change |
|---|---:|---:|---:|
| All 83 | 55–28–0 | 47–34–2 | 66.27% to 58.02% (−8.24 pp) |
| Archived 5% to below 10% band, 62 of 83 | 43–19–0 | 34–27–1 | 69.35% to 55.74% (−13.62 pp) |

Of 55 apparent wins, 24 become losses and two become pushes. Of 28 losses, 18 become wins. The subset is nested. These are exact file differences over two weeks, without an assumption of independent observations or any inference to future performance. No new accuracy estimate for a current model, prospective score or cash return follows. The original fitting code and earlier labels would still need verification even after correcting holdout grades.

## December training evidence

The [previous staging audit](ARCHIVE_POINTER_AUDIT_20261228.md) stopped at a partial 101-row 2023 layer without usable source IDs. The Sep 11 17:44 NCAAFB_2023_RECONSTRUCTED_GAME_MARKET_LAYER.csv has 910 unique IDs. Exact Source Game ID joins cover all 415 P6 validation IDs in the 2023 season from the pinned Plan B archive. 374 weeks match directly. All 41 postseason matches use 90 versus 16. Only 84 of 415 positions agree in filtered source order. As a control, P6 and P7 ordered event lists agree for 443 games in 2024 and 448 in 2025. This does not prove P7 used the P6 list for 2023.

374 matched rows explicitly cite final 2023 SRS. Slope fields are empty, Total OFF exists on 385, and neither original strength nor points is stored. The subsequent 2023 ML master marks all 415 matched moneylines as reconstructed. Do not substitute these inputs for original features or quotes. The exact seven-field 415-row P7 export with training SHA-256 e20882892f823d816dcc6ccc2fb3926d162bacc5cd9ab6abe7fb55d527ce6891, build receipt and independent clocks remain outstanding.

## Reproduction and next step

Run `python scripts/research/ncaafb_original_training_audit.py PRIVATE_INPUT_DIRECTORY` with the ten originals named in the JSON, then compare the entire output including hashes. Six synthetic checks passed with `python -m unittest discover -s tests -p test_ncaafb_original_training_audit.py -v`. A second pandas check reproduced both score counts. Repeated output matched byte for byte. No fitting, wager, modeldata import, probability fill, release, sizing or operational change. Next historical work should target original grouped fit indexes, preprocessing and prediction exports plus the ordered P7 source. The scheduled next item remains N28-3a.
