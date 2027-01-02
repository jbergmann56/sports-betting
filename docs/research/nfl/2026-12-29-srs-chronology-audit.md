# NFL Plan B | 11 PM follow-up: 2025 SRS chronology audit | December 28–29, 2026

This 11 PM follow-up advances B11 and B13 after the December 28 11 PM comparison, before the next midnight slot. It is research-only. Frozen production releases and tiers remain unchanged.

## Sources accessed

I searched the original Gambling project evidence associated with the NFL Model and NFL Data Clean conversations, including:

- The September 11 cleanup workbook, **NFL_DB_CLEAN_REBUILT_FINAL.xlsx**, originating from the NFL Data Clean thread.
- The September 17 frozen rule file, **NFL_MODEL_RULES_FROZEN_PRE_2025.csv**, originating from the NFL Model thread.
- The September 29 **NFL v1.1 Authoritative Production Model** workbook, originating from the NFL Model thread.
- The contemporaneous NFL Model decision memo, which identifies **NFL_2025_FULL_SEASON_SRS_COMPLETE_CORRECTED.csv** as the authoritative leakage-free 2025 SRS source.
- The October 28 joint calibration archive and its prior paired-policy checks.

The exact full transcripts and exact original chat titles were not available through the current files surface. The file origins and recovered excerpts were available and are identified above. Private Library IDs and links are intentionally excluded from this GitHub record.

## Rule reconstructed

The frozen rule file and the NFL Model memo agree on the following chronology.

- Weeks 1–7 use prior-season SRS.
- Week 8 and later use current-season SRS calculated only through the previous week.
- Home margin is home SRS minus away SRS plus 1.5.
- The corrected 2025 SRS file is authoritative for the SRS sequence.
- Stored spread-difference and ATS fields must be recalculated from primitive inputs.

The contemporaneous SRS leakage audit reports an independent least-squares reconstruction for Weeks 8–18. Stored Model SRS values matched ratings generated from games through the previous week to approximately 10^-14 to 10^-13. That source audit found no future-game leakage. This run preserves that result as recovered contemporaneous evidence. It does not claim to have rerun the private corrected CSV.

## Direct workbook consistency check

The recovered cleanup workbook reports 107 2025 rows, 106 unique game keys, one repeated key, zero scores, 98 spread values and 107 SRS entries. The 2025 section is marked Current/input.

I independently read the workbook's 2025 rows through Week 7.

| Check | Result |
|---|---:|
| Populated 2025 rows through Week 7 | 107 |
| Distinct teams with a nonblank SRS value | 31 |
| Teams whose nonblank SRS changed across Weeks 1–7 | 0 |
| Rows with at least one missing SRS value | 17 |
| Rows with recorded scores | 0 |
| SRS source label on populated rows | Original SRS field |

The constant team ratings across Weeks 1–7 are consistent with a prior-season rating handoff. They do not independently prove the source vintage or the later Week 8–18 calculation. The workbook has no 2025 score history for a full regrade.

## Decision

The 2025 chronology rule is supported by the recovered contemporaneous audit and is consistent with the direct Week 1–7 workbook check. Keep the leakage-free SRS convention and the corrected 2025 source designation. Keep the spread-orientation repair separate from SRS chronology.

This does not complete B01, B02, B12, B13 or B14. It does not establish original training membership, quote timing, independent post-freeze forecast pairs or profitability. No model, probability, tier, sizing or production change is authorized.

## Tests and next step

The direct consistency checks passed. The source-version distinction was preserved. The next eligible NFL step is to locate the original 2024 selection and line ledger, then check whether any newly admitted same-contract pair has both original probabilities and authenticated pregame clocks. If no such pair is available, carry the exact blocker to the next scheduled slot and advance only a disjoint Plan B task.
