# NBA Plan B checkpoint • December 26, 2026, 5 AM Central

Night 20261225. Continue unchanged [PLAN.md](PLAN.md) from 57ecb7b184c8bb89252116b02075a1253b9137d3. Both prior CI checks passed. Eight dated checkpoints now recorded from 10 PM through 5 AM. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## N25-02 objective and baseline

Test whether original NBA ESPN captures for October 30 through November 5 survive in retained source metadata or selected archive indexes. These seven daily captures could preserve event order and provenance lost from processed histories. Baseline is the failed original-input identity test at 4 AM, with zero matches among two declared serialization candidates.

The [receipt protocol](RECEIPT_PROTOCOL_0500.md), e87fb6fed3dc87fd2c8025f2c45156bf62abcd5d, was committed before discovery. No change to the nightly plan.

## Sources and selection

Private December 15 snapshot, 250,294,272 bytes, SHA-256 0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f. Read using SQLite mode=ro and query_only. Select source metadata with NBA, ESPN or scoreboard names, and every input reference joined to sport NBA runs. Read source names, parent-member paths, hashes, parent hashes, source Library pointers and sizes/counts only. Match exact basenames nba_espn_YYYYMMDD.json for seven days and nearby NBA+ESPN/scoreboard paths with the corresponding compact or dashed date. Require a complete date token to reject longer numeric identifiers.

Inspect member names in the three already pinned archives and keys from the November 7 SOURCE_MANIFEST file_sha256 mapping and original R4 MANIFEST_SHA256 mapping. These are hash indexes. No other manifest details, accounts, non-NBA file bodies, provider payloads, historical scores, probabilities or candidate outcomes were read. An initial exploratory manifest-shape inspection encountered a list where a mapping was expected; the final audit explicitly restricts parsing to the two verified hash mappings.

| Pinned archive | Bytes | SHA-256 |
|---|---:|---|
| November 6 snapshot | 1,860,793 | 09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef |
| November 7 snapshot | 1,648,827 | 058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c |
| Original R4 package | 6,394,350 | 41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6 |

## Findings

| Search surface | Metadata records inspected | Exact receipt matches | Nearby NBA receipt matches |
|---|---:|---:|---:|
| Modeldata source metadata | 33 | 0 | 0 |
| Legacy source metadata | 16 | 0 | 0 |
| NBA run-input references | 447 | 0 | 0 |
| Three archive member inventories | Three archives | 0 | 0 |
| Selected hash-manifest key indexes | Two manifests | 0 | 0 |

Every requested date, October 30, October 31 and November 1–5, has zero exact and nearby matches on all inspected surfaces. Original receipt coverage established is 0/7 dates. No source hash qualified for retention inspection, so no provider payload bytes were read. The counts refer to references and metadata rows, not distinct physical games or independent forecasts.

This is bounded absence evidence. It cannot rule out an unnamed, differently named or uninspected source, including generic payload names or nested archives outside the selected indexes. No current ESPN response was substituted for an original capture.

## Decision, blockers and next task

Original provider order and capture provenance remain unavailable on the inspected surfaces. The original November 6 input is still unauthenticated. Target original-input hash ff540ad573c71f04d05a7d18a32b8dd00747959080349522f53a4f4d9afe0700 belongs to the November 7 manifests, not an independently verified November 6 input receipt.

Next safe independent step is a separately preregistered descriptive early-season coverage audit for the nine November 6 candidate matchups, using the retained processed R4/R3 histories with explicit provenance labels. Count strictly prior same-season team games from history keys, requiring unique keys and exact matchup identity. Do not use this to certify OOS, original as-of availability or promote a model. This can establish whether these processed references describe first-ten-game coverage while original-input recovery remains blocked. At 6 AM, also reconcile all nine nightly slots against verified GitHub checkpoints and count unique findings once.

No user input is required for that descriptive step. Original receipt recovery would require the actual seven saved payloads or an original history/capture package with traceable provenance. No request to produce files is made without exhausting the identified independent work.

## Model evidence and unavailable metrics

Protected identities remain NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122. Archived stored labels are NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030; cores, coefficients and master hashes were verified at 1 AM. Original feature cutoffs remain uncertified.

November 6 recorded quote captures span 21:57:05.950647–22:04:41.160960 UTC, R4/R3 freezes 22:11:50.257752/22:11:53.081143. Forecast quote sources are USER_BOVADA_UNTIMESTAMPED. These recorded times do not establish original source availability.

The nine November 6 candidate games and 54 forecast rows remain unevaluated. New admitted games 0, new reproduced forecasts 0, new certified OOS games 0. Prior retrospective totals remain 56 games in separate 17/28/11-game samples, 336 reproduced forecast values and 3,136 features. December 14 n=11 R3/R4 margin MAE remains 10.7453/10.8561 and Brier 0.19660/0.22421.

No new error, calibration, Brier/log loss, uncertainty intervals, simulated returns, portfolio/Kelly, prospective validation or actual cash-P&L estimates. Certified untouched OOS remains zero. The new evidence is a reproducible receipt-discovery result and a narrowed blocker, not a performance result.

## Reproduction, tests and publication

Call validate(snapshot_path, archives), where archives maps base, nov06 and nov07 to their exact pinned private ZIP paths. Serialize sorted keys with indent 2 and a final newline.

Function scripts/research/nba_nov06_receipt_discovery.py, SHA-256 e54f34078b3ce00b3c754546b17c238edab462b1d699695e1c4b4f8edaf29c09.
Aggregate RECEIPT_DISCOVERY_0500.json, SHA-256 4787e79cb775006e574adb2fbc7e5159f7c733de1e9733140ae946adaab025a1.

Deterministic replay, unchanged database and three archive fingerprints, three positive filename fixtures and six negative fixtures passed. Tests cover case/separator handling, dashed dates, wrong sport/day, longer numeric tokens, non-receipt history paths and exact-basename prefix rejection. All publication readbacks passed. Final research-only diff and CI checked separately.

## Full plan status

N25-01 catalog complete. N25-02 partial and blocked on original history/receipt provenance after this bounded recovery search. N25-03 independent descriptive coverage next, with feature replay and eligibility certification pending. N25-04 ledger-discovery step complete. N25-05 pending the 6 AM close.

Formal Plan B remains MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 formal tasks complete, one in progress, one partial, 37 pending. Blockers also include final-fit/selection provenance, historical clock authentication, representative first-ten validation, 33 bridge exact-key gaps and original receipts for 47 bridge inputs.

No promotion, merge, Plan A scoring, role, tier, sizing, runtime, account or database changes. Only docs/research and scripts/research writes. Raw/private data remain outside public Git. The standing detailed reporting requirement persists in docs/engineering-policy.md.
