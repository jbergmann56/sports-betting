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

## Additional source inventory (December 4, 2026)

The search was extended to the synchronized repository history and the two prior NHL research chats. A name/path scan of every reachable branch and tag, plus every unreachable commit still present in the local object database, found no registry file or tree entry matching `NHL_PROSPECTIVE_CHALLENGER_REGISTRY`, `PROSPECTIVE_CHALLENGER_REGISTRY`, or an NHL segment-registry artifact. The unreachable commits contained only the already-known Day-0 adapter, model registry migrations, and NHL betsheet fixtures. This scan is an evidence inventory, not a claim that GitHub or local object retention is permanent.

The referenced ChatGPT chats `6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f` (NHL Bet Model Old) and `6adfd6ea-a168-83ea-97ca-49b504cbeaa4` (NHL Model Work) were read with bounded output. They preserve the 2022–25 price-reconstruction plan and small-sample Day-0/V15/MomentumNHL/PuckCast comparisons, but no exact v0.1 registry keys, row IDs, quote IDs, or frozen segment export. The chat records therefore remain prior discussion and research context, not executable authority.

The frozen replay gate is unchanged. Do not infer segment membership, prices, probabilities, tiers, or P&L from the workbook, overlay, chat text, or a reconstructed quote source. Continue with independent official-results and market-coverage audits while the exact registry and provenance-complete quote cohort remain unavailable.

## SQLite authority boundary

The synchronized `data/history.sqlite` was audited as the source of truth for observed quote and model records. Its SHA-256 is `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`. The NHL rows contain 60 events, 59 pregame physical games, and seven quote cohorts spanning `2026-11-06T21:57:04.862622Z` through `2026-11-11T06:34:56.673313Z`. `market_quotes` contains 118 rows per Moneyline, Spread, and Total market, including two `SPECIAL_NON_GAME` rows per market. The model ledger contains current NHL Day-0, ML V3, PL V1, and V15 records, with 64 spread rows lacking a quote ID because they are unquoted compatibility rows.

This database is therefore provenance-complete for the archived November 6–11, 2026 operational cohort, but it has no historical 2022–23, 2023–24, or 2024–25 quote records. It can validate frozen operational-row linkage and missing-input states, but it cannot fill the historical market slate or prove the v0.1 segment definitions. No historical quote, probability, tier, or P&L field was synthesized from it.
