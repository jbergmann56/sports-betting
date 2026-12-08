# Attached-source reconciliation — 2026-12-04

**Result:** The newly supplied files improve source identity for the partial 2023 reconstruction and confirm the early-season feature gap, but they do not recover the missing Shadow V3 frozen parameter, feature, or output artifacts. They therefore do not unblock the identical chronological out-of-sample model comparison.

## Sources inspected

The raw files remain outside Git. This report records only hashes and aggregate findings.

| Local source | Rows × columns | SHA-256 |
|---|---:|---|
| `NCAAFB_2026_WEEK1_MODEL_INPUT_CORRECTED_COMPLETE(1).csv` | 40 × 45 | `cc74aae6b9b4d04985a6bfcbdaae2c1c4992059e65d55fc688cfc4a66e520302` |
| `NCAAFB_DB_CLEAN(3).csv` | 4,572 × 45 | `271b7290340747a5501a18728620de9485873a2922579852f944ecdef7272d23` |
| `NCAAFB_MASTER_RECONSTRUCTION_STAGING(2).csv` | 6,079 × 56 | `28f8e165afd35560ac9e32ad4e0919bea35f6f2c061e98c65f49d32e6d627784` |
| `betting_2023(1).csv` | 911 × 9 | `cfed792e461bc619c466cef8033beb2f37e9b6af7e64f8f26efecfb1d7f93a54` |
| `betting_2023(1).parquet` | binary companion | `7e6276f6c6a1cdff26c58c22d838f2ffff6594f856b58892085d4abe8880f20d` |
| `cfb_schedules_2023.txt` | 3,734 × 31 | `7ffc245da1242fc44c021dae724029074aece78544ba498937cc7703417f0dff` |

The Parquet companion was hashed but not decoded in this environment, so semantic CSV/Parquet equality is not claimed.

## 2023 game-identity recovery

The 911-row 2023 betting table joins one-to-one to the supplied schedule on `game_id + season + week`: 911/911 rows matched. It contains 882 rows with numeric spread and total values from `core_odds_api`; 29 `summary_pickcenter` rows have no numeric spread/total.

The staging master contains 101 rows explicitly labeled `2023 reconstruction`, all in weeks 1–3. Their `Source Game ID` field is blank. A deterministic matchup join recovers a unique schedule game ID for all 101 rows:

- 84 rows match exact week/away/home names.
- The remaining 17 match after a small explicit alias table (for example `UT Martin`, `UAlbany`, `VMI`, `App State`, `UL Monroe`, `Hawai'i`, and `San José State`).
- The final mapping is one-to-one: 101 staging rows, 101 distinct schedule IDs, and no duplicate match.
- Every matched row points to a `core_odds_api` entry.

This is source-identity recovery only. It does not establish that the staging line and the core-odds line are the same quote. Comparing absolute spread values gives 19/101 exact matches, median absolute difference 0.5 point and maximum 7.5 points. Totals give 35/101 exact matches, median absolute difference 0.5 point and maximum 4.0 points. The staging source describes Winsipedia closing-line reconstruction, while the attached table describes a core odds API. Neither file supplies a verified Bovada capture timestamp or both side prices. The core-odds values must not overwrite the staging values or be treated as operational Bovada quotes.

The staging reconstruction also remains feature-limited: all 101 rows have final scores and away SRS, 100 have home SRS, none has either slope field, and none has the derived away-estimate probability. The recovered IDs improve lineage but do not create point-in-time model inputs.

## Master-file reconciliation

The clean master has 4,572 rows and the staging master has 6,079. Their season counts differ materially: staging adds 101 reconstructed 2023 rows and expands 2025 from 190 to 1,596 rows. Of 3,018 unique clean-master `season + week + away + home` keys, 3,017 occur in staging, but only 310 complete 45-column rows are byte-equivalent after normalized comparison. This is consistent with repairs and expansion; it proves the staging file is not a drop-in byte-preserving copy of the clean master. Promotion or replacement requires a field-level change ledger and duplicate-resolution audit.

## Corrected 2026 Week 1 input

The corrected Week 1 file contains 40 pregame rows. All 40 have away/home SRS, spread and total; 39 have the derived away-estimate probability; none has away/home slope or final scores. It has no matching 2026 Week 1 rows in the staging master.

This strengthens the existing early-season conclusion: the available Week 1 scorer input can support an SRS-based pregame calculation, but not a slope-based model without an explicit missing-feature policy. It is not a realized-outcome evaluation cohort yet.

## Effect on Plan B

- Source identity for the 101-row partial 2023 reconstruction can be advanced from missing to recoverable, subject to preserving the explicit alias map and one-to-one validation.
- Historical lines remain source-distinct and untimestamped; no quote provenance, probability validation, ROI, or cash P&L conclusion is authorized.
- The Week 1 file confirms the early-season slope gap rather than resolving it.
- None of the six sources is the manifest-referenced Shadow V3 frozen parameter/features/output bundle.
- B8 priority 8 remains Pending. The next safe gate is still recovery of the exact frozen Shadow artifacts, followed by an identical chronological cohort comparison with exact quote and result settlement.
