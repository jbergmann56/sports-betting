# How much did capture time change the NHL comparison?

December 29, 2026, from 4:53:37 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head c8d1cc2c242be4aaadf25fad2247b6385c2c4675. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**On 21 moneylines from 2024–25, the original forecast trailed the earlier market by 0.00222 in mean log loss and led the later market by 0.00211.** Sixteen games belonged to one linked group. Removing that group left the model behind at both captures. Neither seasonal adjustment beat the market on these 21 games at either time. Keep the original study and the current Day-0 authority unchanged.

## Reconciliation with Gambling

Revisited [Cleanup NHL Dataset Modeling and Continue NHL Model Progress in Gambling, and the separately archived NHL Model](2026-12-29-nhl-original-training-sources.md). The exact title NHL Data Clean remains unconfirmed. The cleanup archive is NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip, SHA-256 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2. Its historical master, SHA-256 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8, contains 6,551 unique games.

After locking the comparison, [cross-checked all 326 original contracts](../reproduction/nhl-2026-12-04/capture_sensitivity_cleanup.csv) on 174 games against the master. All matched by ID, ordered teams, season, date, UTC start, original validation role, exclusive feature cutoff and final-score outcome for the specified side and line. Checked that the annual fit ended before the season and that any populated team history ended before game day. This corroborates saved labels and outcomes. It does not independently establish when a model ran.

- The master attributes all 163 ML entries to SportsbookReview multi-book pages. Three carry the opening fallback label. None of those three had an eligible earlier pair.
- All 95 PL entries lacked a source label there. Of 68 OU entries, seven have a workbook source with unknown capture time and 61 lack a source label. All seven workbook entries also have separate matching Bovada observations.
- No cleanup price entered any score. Preserve the [original build](2026-12-29-nhl-structural-anchor-results.md), October package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96, and [seasonal fit chronology](2026-12-29-nhl-anchor-season-results.md). The 2022–23 selection period is excluded. Use 2023–24 as historical forward validation and 2024–25 as an already inspected test.

## Selection before joining scores

Applied the [published protocol](2026-12-29-nhl-capture-sensitivity-protocol.md), SHA-256 6f245df79e517ddd8f356388fa625d3ddc22f1562546ddc3c0c25e1b3c54b686. Rechecked 39 archived responses and their separate receipts, 792 paired observations on 218 games, original two-sided terms, event and selection IDs, official and book deadlines, and [linked calendar groups](2026-12-29-nhl-edition-blocks.md). The market ledger digest is c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb. Clock ledger 1bf487a5f28667941b57c42d213ccc1642e2ae3c983f1fb219c4a60d7646eedf. Receipt ledger 950094f7bea951f62347f3d0ac6e14dfb4d32624f488cb65bd3a1aa6285ad550.

There were 138 earlier observations on 32 games. Across all identities, 10 had different lines, 74 had changed prices on the same lines and 54 had unchanged terms. In order of exclusion, 12 changed event ID, eight more changed lines, 50 lay outside the matched population, two failed team timing and four failed league timing. Totals require team history only for the structural features. Additional calibration inputs had to precede each capture by strictly more than 24 hours. No additional failures. Kept the earliest eligible receipt on each contract, dropping 17 later alternatives.

Of the original 326 contracts, 277 had no earlier observation and four more had none eligible. The remaining **45 contracts on 25 games across nine dates** include 33 with changed prices and 12 with unchanged prices. The first stage wrote the key list at 10:56:23 UTC. The second stage verified its digest before joining the [original scored ledger](2026-12-29-nhl-anchor-market-results.md), SHA-256 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419. First scored output at 10:57:30 UTC. Prior research had already inspected these historical results.

## Fixed forecasts and changing benchmarks

Normalize both implied probabilities by their sum. Changes are selected minus earlier. Movement is in percentage points. Loss is binary natural log loss, lower is better. Groups link Monday weeks sharing a game, response body or UTC capture day, including alternate editions. Each row uses unique physical games. Crossings count strict changes in the sign of forecast minus fair probability for the original Anchor_probability, NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1 respectively. No equalities.

| Season and side | Games / dates / groups | Median hours | Signed / absolute move | Fair unchanged | Crossings | Market loss change |
|---|---:|---:|---:|---:|---:|---:|
| 2023–24 home ML | 2 / 1 / 1 | 11.66 | −2.49 / 2.49 | 0 | 0 / 0 / 0 | −0.04671 |
| 2023–24 home −1.5 | 1 / 1 / 1 | 11.66 | −2.28 / 2.28 | 0 | 0 / 0 / 0 | −0.03791 |
| 2023–24 Over 6.5 | 2 / 1 / 1 | 24.16 | ≈0 / 1.09 | 0 | 0 / 0 / 0 | +0.00081 |
| 2024–25 home ML | 21 / 7 / 3 | 4.52 | −0.40 / 1.11 | 6 | 2 / 2 / 2 | +0.00433 |
| 2024–25 home −1.5 | 10 / 5 / 2 | 26.26 | +0.03 / 0.57 | 4 | 0 / 1 / 1 | −0.00274 |
| 2024–25 Over 6.5 | 9 / 5 / 2 | 4.52 | −0.51 / 0.89 | 2 | 2 / 0 / 0 | −0.00017 |

All three forecasts stayed fixed, so each change in model minus market loss exactly reverses the market change up to numerical precision. Only 2024–25 ML had at least three groups. Omitting one group at a time put the market loss change between −0.00184 and +0.00535. Dropping the largest group left five games and original model minus market values of +0.00029 and +0.00213. These are sensitivity ranges. The small, uneven sample cannot resolve superiority. No pooled seasons, new tests or multiplicity family. Observations at two times do not establish price availability between them.

## Reproduction

Run from docs/research/reproduction/nhl-2026-12-04 with the private receipts and archive intact. Both passes through each step returned identical digests. CSV digests use UTF-8 and LF.

```powershell
python capture_sensitivity_lock.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python capture_sensitivity.py
python capture_sensitivity_cleanup.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_capture_sensitivity -q
```

| Output | SHA-256 |
|---|---|
| [Inventory](../reproduction/nhl-2026-12-04/capture_sensitivity_inventory.csv) | 6a8e98df99b8b4648ad362cef4e0581690b9f04ac8f36581c4243a6fab0b20b6 |
| [Every eligibility decision](../reproduction/nhl-2026-12-04/capture_sensitivity_decisions.csv) | 1ddb8311ed36e89b88b4e5eda975368cfc77ec51c449d98b3f9d7328db0ddbcb |
| [Locked membership](../reproduction/nhl-2026-12-04/capture_sensitivity_lock.csv) | 6c90c15fc0b6f5995212f19f9e9b0676613775d6490eb38d33df8f1d4e5053a6 |
| [Paired scores](../reproduction/nhl-2026-12-04/capture_sensitivity_pairs.csv) | 31f603eeb2c4b150d1a6de1793f92f3a88e67efa6ca9fb2b714872f8bf6f82e6 |
| [Season results and omission ranges](../reproduction/nhl-2026-12-04/capture_sensitivity_summary.csv) | 2b05c9784d885d9fbf08fd5effbd2532114d4a2c10ac3d180d4b1680add3b05d |
| [Cleanup reconciliation](../reproduction/nhl-2026-12-04/capture_sensitivity_cleanup.csv) | c9c406eb9155c6f98699092ea4b5ca89dedc2d1287b197fdd524782c807600ca |

[Pregame check](2026-12-29-nhl-prospective-watch.md) at 4:53:52 a.m. Central found 0/11 Day-0 OU V1 and V15 Conditional Count V6 pairs. Five earlier pairs stay sealed. First start 6 p.m. Central. Next seek the dated historical game means behind seasonal fitting in the Gambling sources. The [October 7 v0.1 registry](2026-12-29-nhl-champion-registry-lineage.md), exact rule endpoints, missing-input behavior, dispatch order and pre-quote issuance remain unverified. Replay and dependent discovery stay blocked. No promotion, tier, sizing, wagering, P&L, probability or daily application change.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 258 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. An initial invocation of capture_sensitivity_lock.py without its required archive path stopped before reading inputs. Both runs with the path succeeded. The six focused tests passed, including strict timing, contract changes, original cohort and calculation checks. Verification completed at 5:01 a.m. Central.
