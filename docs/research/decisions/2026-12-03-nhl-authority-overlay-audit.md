# NHL authority overlay audit

December 3, 2026. The local project export contains a dated directional authority registry and several NHL research reports. These sources advance the evidence search, but they do not recover the frozen v0.1 segment registry.

The registry 08_GAMBLING_DIRECTIONAL_AUTHORITY_REGISTRY_2026_11_23_V2.json has SHA-256 248f7070fb1acb626c4702198b1741086a75057d0bfd76fc17ef89cff8309a9c. It identifies a later authority overlay with a November 10 actual-ticket cutoff and separate paper cutoff. Its NHL entries include:

- Total Under, 49 settled tickets and 48 decisive bets, with one push and positive net P&L. This is explicitly labeled current-model-proxy directional performance because original model attribution is absent.
- Puck line, 39 settled tickets across both directions, labeled a market watchlist. Mixed directions are not an atomic directional model segment.
- Total Over, 31 paper bets and 30 decisive outcomes for Week 8 Structural Lean. This is paper research authority only, with no actual stake or original positive-EV verification.

These entries are useful for locating source cohorts, but they cannot satisfy the unchanged v0.1 replay. The registry’s own fallback rule says that current-model labels must not be treated as frozen original recommendations. The paper row is not actual-ticket authority, and the mixed-side puck-line row cannot replace direction-specific segments.

The supporting reports preserve the model boundaries:

| Source | SHA-256 | Evidence |
| --- | --- | --- |
| 12_NHL_SRS_TRANSITION_REVIEW_2026-11-19.md | 78da7d18d61b6adfbc2a4f9dbc726779f026b03c33c311f2c01e67b871be302a | Legacy Structural Segment Champion uses previous-season weeks 1–7 and blended current-season week 8+ inputs. Day-0 is a distinct market-anchored scorer. |
| 15_NHL_PHASE1_2_EXECUTION_REPORT_20261119.md | ea49b49e55bd78cc3def39cf163d29665fc40f88e19794aac57cde44cf6d0d7 | Week 8 Structural remains research Challenger. Day-0 remains unchanged. V15 is a separate replay. |
| 17_NHL_OCT27_29_MATCHED_CHALLENGER_AUDIT_20261118.md | f2efa786a2ad0ad11c63a6d937d1e89cc47b658bcd456ec16ab729c2d5595bce | Day-0 narrowly beats V15 on a 25-game totals comparison. The sample is too small and quote times are unverified. |

## Decision

Use these records to seed a source-recovery checklist, not as the frozen registry. The next gate is exact v0.1 segment keys, score-row identifiers, and contemporaneous quote records. Preserve the later authority overlay separately. No model release, probability, tier, authorization, or daily betsheet changes.

Targeted local and connected-Drive searches for NHL_PROSPECTIVE_CHALLENGER_REGISTRY, PROSPECTIVE_CHALLENGER, and a Drive filename containing CHALLENGER returned no NHL registry artifact. The named registry remains a reference to missing evidence, not evidence that its contents are available.
