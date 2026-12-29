# What the 156-row NHL champion registry actually governs

December 29, 2026, PR #80, starting head ad9c207e050fc3045fb1c01fccabf3f61b26aa9d. **The same historical six-track registry is present in two packages. It describes a different model from the October 7 v0.1 proposal.** Its recorded group sizes explain 51 uses of broader groups across 4,302 archived records. This audit did not execute a scorer or apply proposed segment rules.

## Evidence

Revisited the [original Gambling and archived model conversations](2026-12-29-nhl-original-training-sources.md). The October 6 package delivery precedes the [October 7 composite proposal](2026-12-29-nhl-october-registry-delivery.md). Three distinct artifacts matter here.

- NHL_SEGMENT_CHAMPION_REGISTRY.csv is 21,175 bytes, SHA-256 828b7fb6b7cbf8af5f93e0e1fdb222cbe569ba3275dcbcb698ab6767f9d47ae3. It records nested groups and residual adjustments in six historical tracks, with a minimum of 50 games per group. All 156 entries are designated research only.
- The [12-row prospective challenger list](2026-12-22-nhl-registry-generator-lineage.md) has SHA-256 51a7152c44982ed2119e8e457994821b9c2b9c3c5950382f68cefe316c65d9c1. Each of those six tracks has two challengers.
- The [later v0.1 description](2026-12-22-nhl-original-chat-rule-evidence.md) refers to an early puck-line composite and a late Over consensus. Neither registry supplies their full dated definitions, range endpoints, treatment of missing features or dispatch order. Their replay and dependent discovery remain blocked.

The original segment package (cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96) and NHL_MODEL_CURRENT_AUTHORITATIVE.zip (4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255) contain byte-identical copies of all eight checked members. Verified the inner manifest's lengths and digests for both registry CSVs, generator, model manifest, original base history, schema selection and prediction ledger. These checks establish contents of the available packages. They cannot date an original download or prove pre-quote delivery.

## Training and recorded fallback

Reconciled 18 stored selection summaries from season ending 2023 against the six chosen schemas. All use 2021–22 end-year training labels. ML outcome chose schema 1, the other five chose schema 0. For the final fit, count unique earlier physical games within track and phase from the archived eligibility fields, excluding totals pushes for the price track. Compare each parent count with all direct children. The model uses weight 100 for shrinkage toward the parent. For each node, (n + 100) times its saved shift less 100 times its parent's shift must equal its children’s summed implied residuals. Checked this relation from the phase groups down, recovering the common root algebraically. Maximum discrepancy per game was 4.11 × 10⁻¹⁰ or less. Internal consistency does not establish the validity of original prices.

For season ending 2025, independently check the recorded field path, evidence count and group label against the deepest stored group with at least 50 training games. No tier or model probability was generated. Fallback means the archived model used a broader group because the most specific group had fewer than 50 games.

| Historical track | Training games through 2023–24 | Groups | Below 50 | Test records | Broader group |
|---|---:|---:|---:|---:|---:|
| ML outcome | 5,153 | 33 | 5 | 1,398 | 30 |
| PL outcome | 5,153 | 16 | 5 | 1,398 | 13 |
| OU outcome | 5,153 | 13 | 2 | 1,398 | 0 |
| ML price | 2,644 | 30 | 9 | 37 | 1 |
| PL price | 2,641 | 29 | 8 | 12 | 1 |
| OU price | 1,570 | 35 | 23 | 59 | 6 |
| Total across tracks | Separate populations | 156 | 52 | 4,302 | 51 |

No price track added any independent validation game in 2023–24. The historical 50-game rule belongs to this model. Its agreement with the ledger provides no profitability test or validation of a proposed minimum for the next registry.

Two broader-group records intersect the [verified historical contract inventory](2026-12-29-nhl-edition-blocks.md). The selected November 14, 2024 San Jose–New York Rangers PL outcome used 1,654 phase records instead of a group with 19. The October 10 Utah–New York Islanders OU price match, found only in an earlier capture, used 591 phase records instead of seven. The latter stays outside the original selected cohort. All four selected OU price matches used the most specific group. There were zero qualifying price-track matches in ML or PL. No forecast issuance was verified.

## Revision check and reproducibility

The December 29 Drive metadata check returned the same 17 revisions of NHL_DB_Gamble_2021, IDs 27021 through 27485, last modified January 11, 2023. The [later historical audit](2026-12-22-nhl-complete-slate-history-coverage.md) had already resolved the three prior rate-limited scans, so no duplicate downloads were needed. No new listed revision. First-sheet exports do not establish the contents of other historical tabs.

From docs/research/reproduction/nhl-2026-12-04 run [the verifier](../reproduction/nhl-2026-12-04/champion_registry_lineage.py) against the two private packages. Two final runs returned identical hashes. [Four tests](../reproduction/nhl-2026-12-04/test_champion_registry_lineage.py) passed, including synthetic 49/50 boundary, altered support, hierarchy and authorization rejection checks.

```powershell
python champion_registry_lineage.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED/NHL_MODEL_CURRENT_AUTHORITATIVE.zip"
python -m unittest test_champion_registry_lineage -v
```

| Evidence | SHA-256 |
|---|---|
| [Track inventory](../reproduction/nhl-2026-12-04/champion_registry_lineage_summary.csv) | 70c07afade329e3f4f94cda9bbcb2ad62b3ab71fe20d2ffe51a88ebb1f37ab83 |
| [Hierarchy levels](../reproduction/nhl-2026-12-04/champion_registry_lineage_levels.csv) | e9fdda9979abb0ffad38f00883e9d0b08b9e054b884a0c22b251b768fccb285c |
| [Selected and alternate coverage](../reproduction/nhl-2026-12-04/champion_registry_lineage_matches.csv) | f057a3ff1fedc8234c1244c1ce47ded698a8053ee69dd353c82746f1b02a0612 |
| [Two matched exceptions](../reproduction/nhl-2026-12-04/champion_registry_lineage_exceptions.csv) | a1336ec768656f5f4d333791c6a3988dbfd6cfca5351a5ebe6dd568df61170a2 |

This is an identity and recordkeeping audit, with no new inference or financial calculation. See [the independent market comparison](2026-12-29-nhl-anchor-market-results.md).
