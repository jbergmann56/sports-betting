# NBA Plan B checkpoint • December 26, 2026, 1 AM Central

Night 20261225. Continue [PLAN.md](PLAN.md) unchanged from midnight commit 3207e31c3a3e13311d5baa4dd6243070279db378. Both midnight GitHub checks passed. Four checkpoints now recorded from the 10 PM opening. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60) remains the research review location.

## Objective and method

N25-02 tests whether the original package pointer in the November 6 forecast archive contains the frozen R3/R4 scorer cores, coefficients and original history. [Protocol](PACKAGE_PROTOCOL_0100.md), committed at e700f6f5a1b6e3f6e8bcd90a177d401c48507ca7, preceded member inspection.

Recovered NBA_PREVIOUS_PRODUCTION_R4_20261030.zip, Library libfile_dd03ce69b438819193f171717b4556c7 version 0, 6,394,350 bytes. Archive SHA-256 41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6. Nested R3 archive SHA-256 4c1463c7a38b93c40af031bfa4ae6f1b8221b3c5b4adba8f32d5e6280b50dbb2.

Include only named NBA core files, coefficients, corrected master, default history files, ACTIVE_RELEASE revision fields and the paired adapter as text. Hash each selected member, parse historical identity/date/score fields and compare exact keys without fuzzy matching. No historical rows excluded. No archived code executed. Do not read account or recommendation contents, evaluate the November 6 outcomes or infer early-season eligibility from base history.

## Identity findings

| Input | Expected hash match |
|---|---|
| R3 core | d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e |
| R4 core | 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864 |
| Coefficients in both lanes | df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771 |
| Corrected master in both lanes | 2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a |

All six comparisons match. Stored revisions are NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030. These verify package contents against established pins. They do not authenticate which files the November 6 process loaded.

| History | Rows | Range | Current-season rows | Duplicate keys |
|---|---:|---|---:|---:|
| R4 production default | 10,295 | 2018-10-16–2026-10-29 | 71 | 0 |
| Paired adapter R3 default | 10,295 | 2018-10-16–2026-10-29 | 71 | 0 |
| Nested R3 package default | 10,292 | 2018-10-16–2026-10-28 | 68 | 0 |

R4 and adapter R3 defaults share all 10,295 keys but differ on identity/score fields in 82 rows. The nested R3 default shares 10,292 R4 keys with the same 82 differing rows and lacks three October 29 records. These are historical input variants and must not be counted as additional evaluation games.

The paired adapter accepts explicit production and challenger history overrides. The previously recovered November 6 adapter supplied the same through-November-5 file to both lanes. Therefore none of these three defaults is established as that actual run input.

## Blocker and decision

The exact NBA_R4_history_through_20261105.csv extension is absent from both outer and nested archives. Its underlying result receipts and original clock are also unverified. A title search for that exact filename returned zero exact matches and only unrelated supplemental retrievals, whose contents were not read. This search does not establish absence inside other archives or retained modeldata sources.

The next task is to search the already recovered December 15 modeldata source/input metadata for this exact basename and NBA November 6 history references, inspect retained byte/chunk coverage and recover an exact original history if present. If absent, inspect the known November 7 archive for original November 6 history and source receipts. Any later reconstruction must have its own provenance and cannot silently replace original bytes.

Current finding supports advancing source recovery. It does not support early-season classification or performance evaluation. New forecasts reproduced 0, new evaluation games 0, new certified OOS games 0.

## Prior evidence and unavailable metrics

Midnight's nine November 6 games and 54 forecast rows remain the same candidates. Recorded quotes were November 6 21:57:05.950647–22:04:41.160960 UTC, R4 freeze 22:11:50.257752 and R3 freeze 22:11:53.081143. Both precede scheduled tip, but all 54 forecast quote-source fields say USER_BOVADA_UNTIMESTAMPED. Feature cutoffs, original process identity and exact quote consumption remain unauthenticated.

Previously evaluated samples remain separate at 17 November 22–23 games, 28 December 8–13 games and 11 December 14 games. Total retrospective evidence remains 56 games, 336 reproduced forecasts and 3,136 features. December 14 R3/R4 margin MAE remains 10.7453/10.8561 and Brier 0.19660/0.22421. This iteration adds no error, calibration, Brier, log-loss, return, Kelly, prospective or cash-P&L metrics. Confidence intervals and comparative significance are unavailable. Certified untouched OOS remains zero.

## Tests and artifacts

[Research function](../../../../scripts/research/nba_nov06_package_audit.py), commit 4908c92532ce634bdadfc15f75ee5897f508d835, SHA-256 e408b0cc817a9fd715e32a8ec03ec31a1360e26066c6dc32385a7e90c7af5b40.

[Safe aggregate](NOV06_PACKAGE_0100.json), commit 92b29c1863276506916981b35ba624a55b453c3f, SHA-256 b1f85c89f851ec20e5ee38e50c47ffc3732c1738105d9a4ff4b2d849cd5882d7.

Call validate(private_archive_path), then serialize with sorted keys, indent 2 and final newline. Deterministic replay, unchanged archive hash, three positive comparison fixtures and eight rejection fixtures passed. Rejections cover duplicate keys, invalid date, key mismatch, nonfinite/fractional/negative scores, wrong hash and missing member. All selected member hashes are in the aggregate. Public files were read back exactly. Branch path review and CI are checked after final publication.

## Full status

N25-01 complete for catalog inventory. N25-02 partial with both forecast exports and original package pinned; exact extended history remains open. N25-03 pending its prerequisite history and chronology checks. N25-04 ledger discovery step complete. N25-05 pending the 6 AM close.

Formal Plan B remains MOD-01 in progress and FEAT-01 partial. EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Across 39 formal tasks, none is complete, one is in progress, one partial and 37 pending. Other blockers remain original final-fit/selection records, authenticated historical availability, representative zero-day/first-ten coverage, 33 bridge exact-key gaps and original provider receipts for 47 inspected bridge records.

No promotion, merge or Plan A scoring change. Frozen R3, R4 and V3, release roles, tiers and sizing are preserved. Only research paths changed. Raw/private data remain outside public Git. The canonical detailed reporting instruction already persists in docs/engineering-policy.md.
