# Opening checkpoint for the night beginning December 25, 2026

Recorded at 10 PM Central for night ID 20261225. The opening plan was committed before analysis at `eccddb5714eb067579c7af4d9e6ce8a00104adbc`. The plan remains unchanged.

The latest verified prior checkpoint is the December 21 night close at `5229b2748b0d38245ad44048a7250acb265a627c`. Both GitHub checks at that head now pass. PR #60 remains open, draft and on `research/nba-oos-metadata-20261208`. GitHub has no later research head or night directories for December 22–24. Those intervening nights have no verified checkpoint evidence here and are not counted as completed work. Tonight's opening is present and did not require reconstruction.

## Objective and hypothesis

N25-01 asks whether the recovered modeldata catalog contains saved NBA model runs earlier than the November 22–23 forecast archive already studied. Such records could lead to real zero-day or first-ten-game evidence.

The baseline consolidated archive contains 17 unique saved November games with 14–18 prior games per team and zero early-regime candidates. This iteration inventories metadata only. It does not treat catalog cutoffs as actual game dates or count references as admitted forecasts.

## Exact source and population

The private December 15 model snapshot has 250,294,272 bytes and SHA-256 `0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f`. It was previously recovered from Drive `gambling.sqlite.xz`, ID `1dLBO7tecsyMvcvbOZM8fcxBTW3_z-1aP`. The local snapshot exists and its complete fingerprint was checked before and after analysis.

Include every `md_model_runs` row with sport NBA, without filtering on outcomes, model errors or returns. Query only run ID, recorded kind, input cutoff and registration timestamp. For inputs, allow only original R3/R4 forecast and feature filenames, manifest.json and exact history paths. Context, account, ticket, betsheet and environment data are excluded from the reproducible audit.

The source-retention check queries registered byte/chunk metadata and stored chunk lengths for whitelisted hashes only. It does not independently rehash source contents and does not establish original availability. Read-only SQLite URI and query_only are enabled. No database or original source changes were made.

## Method and numerical findings

Require aware timestamps and unique run/path identities. Classify recorded cutoffs before November 22 UTC as earlier discovery leads. Verify one history reference and the four R3/R4 forecast/feature references separately. Preserve missing evidence explicitly.

| Finding | Count |
|---|---:|
| NBA catalog runs | 21 |
| Recorded LIVE kind | 21 |
| Recorded cutoffs before November 22 | 0 |
| Runs with paired R3/R4 forecast and feature references | 16 |
| Runs with exactly one history reference | 21 |
| Runs with retained byte/chunk lengths matching registered metadata | 21 |
| Unique whitelisted source hashes | 85 |
| Newly admitted candidate or evaluation games | 0 |
| Newly certified OOS games | 0 |

Recorded cutoffs span **November 28 at 04:30:35 UTC through December 13 at 13:02:22 UTC**, or November 27 at 10:30:35 PM through December 13 at 7:02:22 AM Central.

| Recorded cutoff date, UTC | Runs |
|---|---:|
| November 28 | 5 |
| December 8 | 7 |
| December 9 | 2 |
| December 10 | 4 |
| December 11 | 1 |
| December 12 | 1 |
| December 13 | 1 |

Catalog registration spans December 10 at 23:53:27.433590 UTC through December 13 at 13:03:16.305918 UTC. Registration lag from recorded cutoff ranges from approximately 54 seconds to 12.8076 days. These are metadata differences, not independent clock authentication or evidence that original forecasts were absent earlier.

The earliest run is `NBA_LIVE_20261128T043919Z_2026-11-28`. The first run with the complete paired-reference set is `NBA_LIVE_20261208T155541Z_2026-12-08`, a previously known December source. No earlier-than-November-22 group qualifies from this catalog. The LIVE label is a recorded classification and provides no prospective certification.

History references end on November 27, December 7, 9, 10, 11 or 12. The audit did not read forecast rows, validate feature cutoffs, extract quotes or count actual prior games. Those checks remain necessary for any later source admission.

## Interpretation and limitations

This source does not extend the retained archive toward season opening. It confirms that 21 catalog records and 85 model-input references remain recoverable, but zero metadata leads meet the earlier-date criterion. This is a bounded source result and does not establish global absence.

Original fit/selection provenance, input-availability and clock authentication remain unresolved. Model release identity and actual quote/scoring time must be verified from original source material before admission. Protected releases remain NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122.

No new performance, calibration, confidence interval, return, portfolio/Kelly or actual cash metric was calculated. These metrics are unavailable for this metadata population. Existing retrospective totals remain 56 game identities, 336 reproduced forecast values and 3,136 feature values. Certified untouched OOS remains zero.

Earlier December 14 results remain unchanged, with R3/R4 margin MAE 10.7453/10.8561, RMSE 13.7484/13.8718, Brier 0.19660/0.22421 and log loss 0.57735/0.63490 on 11 games. R3's moneyline ranking survived all eleven single-game deletions; margin rankings reversed under three MAE and two RMSE deletions. These are earlier retrospective findings, separate from today's catalog counts.

## Tests, artifacts and reproduction

The function is `scripts/research/nba_saved_run_catalog.py`, SHA-256 `887d041f8347e6ffa6cb62e3a3efbb4c95f6e188b31ecb2d3e04e96dbaa883d9`, committed at `62f9a6681d244335595b4787c781b4ac95983208`.

The aggregate is `SAVED_RUN_CATALOG_2200.json`, SHA-256 `4afd095101793d266942d224ef2c21ed23de1d935416f0776a458b28dc6e3313`, committed at `78296d24dc20da844cbb17b3efb908e595c05fbc`. It contains model-run metadata, source fingerprints and retention classifications. It contains no account records or raw forecast/history rows.

Deterministic repeat passed. One timezone-equivalence check, two allowed-path checks, four nonmodel-path rejections and two invalid-timestamp rejections passed. The private snapshot fingerprint remained unchanged. No operational scoring suite was run because application code did not change.

Reproduce by calling `validate(database_path)` with the exact pinned snapshot, then serialize with sorted keys, indentation of two and a final newline. The function performs its own fingerprint and query boundaries. Public artifact readback, allowed-path comparison and new-head CI are checked after publication separately.

## Plan, blockers and next action

1. **N25-01 completed** as a bounded catalog inventory.
2. **N25-02 pending.** This catalog has no earlier qualifying run. Recovering the already studied December pair would duplicate evidence.
3. **N25-03 pending** until a genuine earlier forecast/history cohort is located.
4. **N25-04 next independent step.** Inspect model-only metadata in the older observed-score ledger for record date ranges and source pointers. Exclude accounts and outcome-based selection. If earlier records exist, record source recovery requirements before reading original forecast/history contents.
5. **N25-05 pending** for the December 26 closing reconciliation.

This follows the opening plan's independent-source provision. No earlier-source admission or scope expansion is claimed. No user action is needed now.

Formal Plan B remains **MOD-01 in progress; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending**. Remaining blockers are original final-fit/selection provenance, 33 bridge exact-key gaps and original receipts missing for the 47 inspected bridge inputs, historical timing/input authentication and real early-season coverage.

Canonical detailed reporting remains preserved in `docs/engineering-policy.md`, unchanged blob `730b27d89aff1a7b4d5c8f6143f56fd3c1e13f40`. No promotion, merge or change to Plan A scoring, frozen releases, roles, tiers, sizing or original authorization. Public changes remain in permitted research paths. Raw/private/account data remain outside Git.
