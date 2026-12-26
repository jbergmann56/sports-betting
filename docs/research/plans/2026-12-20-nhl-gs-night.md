# NHL Grand Salami | Night of December 20, 2026 CT

## 22:00 opening through 06:00 December 21

Night identity is the December 20, 2026 America/Chicago 22:00 start. This plan remains fixed through midnight and the 06:00 close. The authoritative work sequence is [the committed PR #39 plan](2026-12-03-nhl-grand-salami.md), continued on draft PR #94. Scope rules in `docs/research/JOB_SCOPE_RULES.md` apply.

The latest verified checkpoint is PR #94 commit `bdaa58120e08c91be51d7d367db4bd9c3d90284a`. Research path guard, repository contracts, golden replay and modeldata checks passed. The prior night has a verified 05:00 checkpoint. A separate 06:00 close commit is absent at the current branch head and is recorded as missing.

## Restrictions

Research records, small results and read-only research scripts only. Preserve frozen V11 scoring and every release, role, tier and authorization. Do not import account data, touch runtime SQLite, change application or betsheet code, place wagers, infer cash P&L, promote a model, or claim operational modeldata synchronization without an actual store receipt and independent readback. Direct-price EV, ROI and Kelly remain unavailable without eligible quote evidence.

## Completed before this night

- Original V14 formula and 1,077-date package recovered. The positive half-line equality probability remains an audit defect.
- 728-slate season-forward proxy and 536-slate V15-clone cohorts completed as separate retrospective evidence.
- Original V13 rollout and October 25 Day-0 Grand Salami spread artifact recovered and byte-replayed.
- October 25 source and tracker files were saved before scheduled play. Five official outcomes match the frozen games, with 14 away and 17 home goals.
- October 25 book coverage is confirmed for 0 of 5 games. Original quote time, direct market coverage and settlement remain unverified, so the ledger stays PENDING.
- December 11–13 descriptive fallback covers 3 dates and 21 games. V15 minus market-sum Brier is -0.004382 with nominal date-bootstrap 95% interval [-0.063327, +0.039253]. Log loss difference is -0.004223 [-0.063579, +0.039872].
- Four-date sensitivity through December 19 covers 30 games. Brier difference is -0.016083 [-0.057257, +0.025090]. Log loss difference is -0.016673 [-0.058801, +0.025455].
- Zero dates satisfy the registered prospective same-book paired protocol. No model advantage or authority change is supported.

## Tonight's analysis plan

### 1. P0 operational-store receipt and independent readback

**Hypothesis.** Operational synchronization can be verified only if the actual shared `gambling/modeldata` SQLite receipt and an independent readback of the same records are available.

**Baseline.** `operational_shared_modeldata_import_readback_verified=false`.

**Eligible data.** An actual private operational-store path, staged import receipt, immutable source/member digests, row and deduplication counts, and an independent post-import query. Isolated tests, repository metadata and title matches are excluded.

**Validation method.** Compare receipt source hashes and inserted identities with independent readback. Confirm account tables and private wagering data are outside the research import.

**Decision criteria.** Both receipt and independent readback must pass. Otherwise P0 remains BLOCKED.

**Expected deliverable.** Receipt/readback reconciliation or a precise missing-evidence record. No import will be attempted in this job.

### 2. P1 exact historical V15 ledger and October 25 checkpoint provenance

**Hypothesis.** An exact issued V15 ledger or original book receipt may resolve the remaining historical comparison gate without substituting retrospective replay.

**Baseline.** Exact historical issued V15 forecasts remain unavailable. The October 25 five-game spread artifact and official outcomes are recovered, while book coverage is 0/5 and quote timing is unverified.

**Eligible data.** Original immutable forecast bytes, release ID, issue time, feature cutoff, event IDs, scorer parity and original sportsbook receipt. Retrospective V15 clones, reconstructed probabilities and post-outcome artifacts are excluded.

**Validation method.** Hash and schema verification, event joins, cutoff chronology, byte replay and independent receipt comparison.

**Decision criteria.** Mark recovered only with exact issued bytes and chronology. Keep settlement PENDING until direct book coverage and rule evidence are verified.

**Expected deliverable.** Candidate classification and parity receipt, or an unchanged blocker with exact missing evidence.

### 3. P2 prospective paired-cohort readiness

**Hypothesis.** A saved December 20 research artifact can enter the paired cohort only if it contains a complete same-book slate, both direct Grand Salami sides, constituent totals, original observation times within the registered five-minute window, stable official IDs, settlement rule and a pre-outcome freeze.

**Baseline.** 0 eligible prospective dates. Four latest archived dates and 30 games fail the primary protocol.

**Eligible data.** User-pasted or certified same-book quotes preserved before outcomes. Include both positive and negative sides. Exclude missing direct GS contracts, incomplete schedules, absent original quote times, mismatched books, at-puck captures, revisions selected after results and account fields.

**Validation method.** Pin the source hash, inspect only non-account forecast and quote fields, verify completeness, IDs, timestamps and contract rules, then apply the inclusive 300-second boundary tests.

**Decision criteria.** Every gate must pass. Missing direct GS quote or original time fails closed. Failed readiness does not enter P3 scores.

**Expected deliverable.** Aggregate-only readiness JSON, read-only audit script and tests. Do not commit raw private or account content.

### 4. P3 matched probability comparison

**Hypothesis.** Integer split must lower mean three-state Brier against market-sum Poisson on identical eligible prospective regular-season slates.

**Baseline.** The three-date and four-date descriptive differences above have intervals spanning zero and are not prospective evidence.

**Eligible data.** P2-passing dates only. Compare market-sum Poisson, integer split, parity secondary, V14 audit only and exact V15 only if P1 passes.

**Validation method.** Both sides, legal Over/Under/Push settlement, paired Brier and log loss, calibration, coverage and uncertainty clustered by date and season.

**Decision criteria.** No tuning on the holdout. A candidate requires lower loss with a predeclared uncertainty gate and stable season/date behavior. Otherwise retain the research control.

**Expected deliverable.** Market-comparison table and uncertainty report when eligible data exist.

### 5. P4 recency and robustness

**Hypothesis.** Any candidate improvement must persist under locked train-only recency settings and season-forward tests.

**Baseline.** Prior 68-date leave-one-season-out challenger minus control ranges from -0.003636 to +0.029603 Brier and -0.004055 to +0.030413 log loss. Direction reverses when 2023 or 2025 is omitted.

**Eligible data and method.** Training seasons only for tuning. Prospective P2 dates remain untouched. Use the registered 10,000-draw date bootstrap with seed 20261204 and report effective date and season counts.

**Decision criteria.** Directional instability keeps the model research-only.

**Expected deliverable.** Locked sensitivity output only after new eligible data exist.

### 6. P5 decision and handoff

Publish a decision record only after the preceding evidence gates. Promotion requires a separate approved implementation and authorization. No operational change is within this plan.

## Opening status

- Completed this run: PR #94 checkpoint, scope rules, committed plan and current CI state were read. This dated plan was recorded before inspecting the December 20 candidate.
- Remaining: P0, P1 and P2 are open. P3 and P4 depend on eligible P2 evidence. P5 remains future.
- Current blockers: actual operational SQLite receipt/readback, exact issued V15 ledger, October 25 original book receipt, and at least one complete timestamped same-book direct-GS/constituent slate.
- First action: audit the December 20 saved artifact against P2 using only aggregate non-account fields. If direct GS or original times are absent, record the failure and advance independent P1 evidence search without grading or importing private records.

## Hourly reporting contract

Every run will show the objective, hypothesis, exact source and hash, coverage, inclusion/exclusion, model and cutoff identity, method, baseline, numerical result, uncertainty, evidence class, change since the prior checkpoint, tests, links, full plan status, blockers and exact next task. Unavailable metrics are marked unavailable. The 06:00 report reconciles every item and counts verified work once.


## 22:00 CST checkpoint | P2 readiness

### Objective and hypothesis

Test whether the saved December 20 artifact can enter the registered same-book prospective Grand Salami cohort. It must contain the complete official slate, direct Grand Salami and constituent quotes, original observation times, stable official game IDs, a settlement rule and a pre-outcome freeze. The baseline is zero eligible dates.

### Sources, population, chronology and exclusions

- Source: `NHL_Betsheet_2026-12-20_Updated.json`, 208,470 bytes, SHA-256 `1a769229851dd560602973bb02cf755a6e1b6d900c5e718a87625242b43fe927`.
- Library preservation time: 2026-12-20 13:55:25.918674 UTC. Earliest represented start: 18:00 UTC, a 14,674-second lead.
- The document declares 8 games, 144 model-market-side rows and 112 supported probability rows. It contains 48 ML, 48 PL and 48 individual OU rows. Each of Day-0, Week 8 and V15 has 48 rows, with unsupported V15 non-total rows retained.
- NHL's official December 20 schedule lists 9 games. OTT at CHI is absent from the artifact.
- Excluded from output and analysis: all account, cash, wager, balance, stake and row-level quote values. No outcomes were joined and no model was graded.

### Method and result

The aggregate-only audit verifies the source hash, preservation lead, schedule count, market inventory, release labels, direct-GS presence, quote-time presence, official-ID shape and settlement-rule presence. It applies the registered inclusive 300-second window only when source timestamps exist.

| Gate | Result |
|---|---|
| Preserved before first represented start | Pass, 14,674 seconds |
| Complete official slate | Fail, 8/9 games |
| Direct Grand Salami sides | Fail, 0 |
| Original quote timestamps | Fail, 0 |
| Stable numeric NHL game IDs | Fail, 0/8 |
| Direct-GS settlement rule | Fail, absent |
| Same-book five-minute window | Not assessable |
| Dates admitted | 0 |

The result is `FAIL_CLOSED`. Two synthetic unit tests pass, including a private-field redaction case and a complete-shape positive control. Script SHA-256 is `f795490161d0e61a11237e719d5d5cdc789732b8a88605c7410ff5533631a527`. Test SHA-256 is `bff05030dffe3da32bbc2da15d575e263675adc2f26f205206ce3824bec0de75`. Result SHA-256 is `c674060246ee42df699f205f467ed93d3a6177da8e431dbc35ec4dd27881fc84`.

### Uncertainty, evidence class and decision impact

This is a capture-readiness diagnostic. No Brier score, log loss, calibration, EV, ROI, CLV, Kelly or cash metric is available. File preservation before play does not establish original quote timing. The missing official game and direct GS market independently prevent cohort admission. P3 and P4 are unchanged. Frozen V11 scoring and all authorities remain unchanged.

### Status and next action

- Completed: P2 aggregate readiness for the December 20 candidate.
- Blocked: P0 actual operational receipt/readback, P1 exact issued V15 ledger and original October 25 book receipt, P2 complete timestamped same-book capture.
- Next: search for a December 20 direct GS receipt or immutable manifest that was preserved pre-outcome. If none exists, resume P1 original-receipt and exact-ledger recovery without repeating prior artifact audits.

## 23:00 CST checkpoint | P2 direct-receipt candidate search

### Objective, hypothesis and baseline

Search every distinct December 20 export already preserved before its represented play for a current direct Grand Salami receipt. The hypothesis was that the earlier export might contain a direct market object absent from the updated export. Baseline was zero eligible prospective paired dates and zero direct Grand Salami sides in the 22:00 audit.

### Sources, population and chronology

| Candidate | SHA-256 | Bytes | Preserved UTC | Games / official | Active rows | Direct GS rows | Original quote times | Eligible |
|---|---|---:|---|---:|---:|---:|---:|---:|
| NHL_Betsheet_2026-12-20.json | `484d92555199698b9c28766ab110bd9db158290904d23c8e8acc1cd85d3083cb` | 59,781 | 2026-12-20 00:32:49.280492 | 1 / 9 | 18 | 0 | 0 | No |
| NHL_Betsheet_2026-12-20_Updated.json | `1a769229851dd560602973bb02cf755a6e1b6d900c5e718a87625242b43fe927` | 208,470 | 2026-12-20 13:55:25.918674 | 8 / 9 | 144 | 0 | 0 | No |

Both artifacts were preserved before their first represented starts (44,831 and 14,674 seconds respectively). Inclusion required a current direct GS side, complete official-slate identity and original quote chronology. Four Grand Salami-labelled historical recent-segment summaries in the early export were excluded because they are retrospective summaries, not current sportsbook quotes. Private row-level quote and account/cash fields were not emitted.

### Method, baseline comparison and result

The audit recursively inspected current market-shaped objects, kept historical summaries separate, counted original quote timestamps and stable numeric official IDs, and applied the registered fail-closed capture gate. Compared with the 22:00 baseline, one additional distinct pre-outcome export was tested; direct GS coverage remained 0, eligible exports remained 0/2, and eligible dates remained 0. Decision: `NO_DIRECT_GS_RECEIPT_FOUND`.

This is a capture-readiness provenance audit, not model grading. No Brier score, log loss, calibration, error, return, EV, ROI, CLV, Kelly, tier or cash-P&L metric is available or supported. The two exports are snapshots of the same pipeline, not independent sportsbook observations. Frozen V11 scoring, release authorities and operational behavior remain unchanged.

### Tests and evidence

Two unit tests pass: historical segment summaries cannot be admitted as current GS quotes, and a synthetic complete current shape can pass. Script SHA-256 is `b02fe3d6b398112982577209c84a8aef4a3c091c17aeba402457bf6f81985a06`; test SHA-256 is `6dc898939129f47be614d8b905c00af1832b017d7eec2568edd6fe03bde33a54`; result SHA-256 is `9b0ce38b39030bdc0f529254e53c20d2f363acd04b5e3fc2cf2a8a7f62a54609`.

### Status and next action

- Completed: P2 search of both distinct December 20 pre-outcome candidate exports; no direct receipt found.
- Blocked: P0 operational-store receipt/readback; P1 exact issued V15 ledger and original October 25 book receipt; P2 timestamped complete same-book paired capture.
- Unchanged: P3 fallback diagnostics, P4 robustness and P5 decision remain evidence-limited.
- Next: resume P1 exact issued V15-ledger/original-receipt recovery without repeating completed artifact audits. Admit a new candidate only with immutable provenance; otherwise perform an independent source-index/PR consistency check.

## 00:00 CST checkpoint | P1/P2 evidence-index consistency

### Objective, hypothesis and baseline

Verify that the authoritative source index, this fixed December 20 night plan and the committed research tree agree on blockers, prospective admissions and referenced artifacts. The hypothesis was that all evidence gates remained fail-closed and every indexed research artifact was present, with no positive admission claim. Baseline remained P0 false, exact historical V15 ledger unavailable, original October 25 spread checkpoint available but quote-ineligible, and zero prospective paired dates.

### Sources, method and result

The audit read only PR #94 parent commit `a43a25c90db78c085bc63115d6adf5d962b3d7b4`: `docs/research/nhl-grand-salami-source-index.json`, this night plan and the recursive committed tree. It did not read private archives, SQLite, quote rows, account data, wagers or model forecasts. It checked required blocker flags, P0-P5 presence, protocol-path presence, every checkpoint SHA-256 reference for committed path presence and digest syntax, every prospective-admission field, and top-level review chronology.

| Check | Result |
|---|---:|
| GS checkpoint objects before repair | 8 |
| Timestamped checkpoints before repair | 3 |
| Indexed artifact references | 26 |
| Unique referenced paths | 24 |
| Missing referenced paths | 0 |
| Malformed SHA-256 values | 0 |
| Positive prospective-admission claims | 0 |
| Plan items present | 6/6 |
| Metadata defects | 1 |

The single defect was administrative: `reviewed_on` remained `2026-12-20T05:00:00-06:00` while the latest indexed checkpoint was 23:00. It is advanced to this 00:00 checkpoint and this audit is registered. No source, result, model, blocker or decision value changed.

### Validation, limitations and decision impact

Three synthetic unit tests pass: a consistent fixture, stale-review/missing-path rejection and positive-admission-conflict rejection. Script SHA-256 is `9338475858d75fef292d28da06690e545e25d3fbda86bf121060d4d356825a97`; test SHA-256 is `ad3d48c6b073a16b6371a6f8b8b5253f26db3cbc339473dcb00fe4f40c4e500c`; result SHA-256 is `72925f87b025830214e462dea255053d5f4b7c8d393d02c6f51a02a0ecfe5608`.

This is a research-record consistency audit, not probability or model grading. Path presence and digest syntax do not independently rehash every historical source byte. Calibration, Brier/log loss, EV, ROI, CLV, Kelly, tier and cash-P&L metrics are unavailable for this task. Decision: `INDEX_METADATA_REPAIRED_NO_EVIDENCE_GATE_CHANGE`.

### Status and next action

- Completed: independent source-index/plan/tree consistency check and timestamp repair.
- Blocked: P0 operational-store receipt/readback; P1 exact issued V15 ledger and original October 25 book receipt; P2 eligible timestamped same-book capture.
- Unchanged: P3 fallback diagnostics, P4 robustness and P5 decision.
- Next: resume P1 exact-ledger/original-receipt recovery only when immutable new evidence is available; otherwise advance a different independent blocker/provenance check without repeating completed searches.


## 01:00 CST checkpoint | P1 current-main evidence boundary

### Objective, hypothesis and baseline

Determine whether the newly advanced `main` tree contains an exact issued V15 historical forecast ledger, an original Grand Salami spread checkpoint receipt, or an operational modeldata synchronization receipt with independent readback. The hypothesis was that the newly visible GS/V15-named files were research documentation, clone/reproduction code, tests or a blocked implementation receipt rather than the missing primary evidence. Baseline remained P0 false, exact issued historical V15 forecasts unavailable, the recovered October 25 spread artifact quote-ineligible, and zero eligible prospective paired dates.

### Sources, population, chronology and method

The read-only audit pinned current `main` commit `1c3f89b141a2367a383e0f66af3eea3edea7163e` and compared its complete recursive tree (1,368 entries; not truncated) with the prior indexed `main` commit `734d44c7dd7b53d16e43cccc682628e4361a6f34` (240 entries). A predeclared filename filter found all 25 current-main Grand Salami/V15 candidates and zero at the earlier snapshot. Other sports, generic account-ledger files, private archives, runtime SQLite and account data were excluded.

Four boundary-defining files were inspected directly by Git blob SHA: the matched V15 scorer `873910d0add2ac06029c128f1c020b679e4db4a4`, recovery record `3a0a36b637d1e4742f51928b2491ccb778b667f9`, omitted-spread test `8c92827b4425a399c558d38dcc8abdc208c7e545`, and V15 implementation receipt `8fd00cc96aebe0f0657dbee3317037f4fdd81e71`. Classification is by immutable tree path/blob, explicit identity/provenance language and receipt state. This is a repository-provenance audit, not a forecast reconstruction or model comparison.

| Candidate class | Files |
|---|---:|
| Research decisions / plans / index / recovery document | 7 |
| Research reproduction code | 3 |
| Explicit V15 prior-season clone code | 1 |
| Runtime capture parser code | 1 |
| Synthetic or validation tests | 12 |
| Blocked implementation receipt | 1 |
| **Total** | **25** |

### Numerical findings and interpretation

| Evidence gate | Result | Reason |
|---|---:|---|
| Exact issued V15 historical forecast rows | 0 | The scorer explicitly identifies a prior-season clone and requires private pinned inputs; its 2,680-record assertion is clone evaluation coverage, not issued forecasts. |
| Original spread checkpoint receipts | 0 | The recovery record says the independent original spread checkpoint remains missing; the spread test uses a synthetic 2026-11-29 fixture. |
| Operational sync receipts with independent readback | 0 | The lone V15 receipt is `BLOCKED`, parity `NOT_RUN`, artifacts missing and “no role change.” |
| Unsupported positive admission claims | 0 | Fail-closed validator passed. |

No new calibration, Brier, log-loss, EV, ROI, CLV, Kelly, tier, prospective or cash-P&L metric is available from this provenance task. The most important finding is negative but decision-relevant: current `main` does not close P0 or P1 and the clone must not be relabeled as frozen V15.

### Validation, uncertainty and decision impact

Four unit tests pass: committed manifest acceptance, rejection of a positive ledger claim, duplicate-candidate rejection and rejection of an unverified receipt state. Script SHA-256 is `0796498859b588831a816fa994e4fcc1c7a581d059b20f5534f51fff5f9ed533`; test SHA-256 is `08eb9dd2109c62e71753cd49348b5fa137fac94498e49787775c3257d4f8ad0c`; result SHA-256 is `ed87966014cdb75f1fdbf3822c8cfa912623165229dda5e44ebe0846420400bc`.

This classification covers the complete pinned tree under the stated filename boundary, plus a broader NHL ledger/spread/checkpoint/V15 path check. It does not inspect private archive bytes, prove the absence of obliquely named external artifacts, or authenticate any market quote. Evidence class is retrospective repository provenance only. Decision: `CURRENT_MAIN_BOUNDARY_AUDITED_NO_GATE_CHANGE`. No model, frozen V11 scoring, authorization, runtime behavior or operational roadmap changed.

### Status and next action

- Completed: delta-only current-main GS/V15 boundary audit; 25 candidates pinned and classified; false-positive clone, fixture and blocked-receipt interpretations rejected.
- Blocked: P0 operational-store receipt/readback; P1 exact issued V15 ledger and original October 25 book receipt; P2 eligible timestamped same-book capture.
- Unchanged: P3 fallback diagnostics, P4 robustness and P5 decision.
- Next: resume P1 only when an immutable exact issued V15 ledger or original spread receipt candidate is available; otherwise advance another independent safe gate without repeating completed archive or repository searches.


## 02:00 CST checkpoint | P0-P5 research-path boundary

### Objective, hypothesis and baseline

Verify that the full continuation from authoritative plan PR #39 to draft PR #94 remains confined to permitted research records and scripts. The hypothesis was that every PR #94 change remains under `docs/research/` or `scripts/research/`, with no frozen V11, runtime, application, account-store, daily betsheet or operational-roadmap path. Baseline after 01:00 remained P0 false, P1 exact issued V15 ledger/original book receipt unavailable, P2 zero eligible paired dates, and no promotion decision.

### Sources, population and method

The audit used GitHub's complete all-page changed-file listing for PR #94 at head `8b102616d3c89881931d6db32ca4aa2ad0c35e68`, base `8a35d1e74473fd8210cc200f069231e45b000f74`. The authoritative PR #39 plan head is `64fdbce059c4434024304c5911db089a96a080b2`. Population is every one of the 54 changed paths; no file contents, private archives, SQLite, account data, wager records, prices or forecasts were consumed.

The validator admits only `docs/research/` and `scripts/research/`; it rejects `ROADMAP.md`, runtime/application/test-suite/legacy paths and any nonzero prohibited classification.

| Boundary class | Files |
|---|---:|
| Permitted research paths | 54 |
| Runtime/model paths | 0 |
| Application paths | 0 |
| Repository test-suite paths | 0 |
| Operational ROADMAP paths | 0 |
| Frozen V11 paths | 0 |
| Operational store/import paths | 0 |
| **Total** | **54** |

### Findings, limitations and decision impact

All 54 changed files are confined to permitted research paths. No frozen V11 scoring, production authorization, runtime SQLite, account import, wager, daily betsheet application or operational `ROADMAP.md` path is changed. This verifies repository path scope, not the semantic correctness of every historical research claim and not the absence of private off-repository state.

No model population, forecast, outcome or quote row was evaluated. Calibration, Brier, log loss, EV, ROI, CLV, Kelly, tier, prospective-validation and cash-P&L metrics are unavailable for this task. Evidence class is synthetic governance validation plus repository provenance; it is not model performance evidence. Decision: `PR94_RESEARCH_PATH_BOUNDARY_VERIFIED`. P0-P5 evidence gates are unchanged.

### Validation and artifacts

Four tests pass: current 54-path manifest acceptance, runtime-path rejection, `ROADMAP.md` rejection and rejection of a nonzero frozen-V11 classification. Script SHA-256 is `684d87ec52d66f538953b7cc08484dc7d3db3f843296dd5ef8e7edf9ae719fd2`; test SHA-256 is `f5986b493fd5ceaddfc5b29a20c3e1e5e12e3e95e7967165d7d903899c21ef37`; result SHA-256 is `aa5b7a9b7f72cb1b882ae7c8396a2c0441d617888716430ec465c9e7a89cd9d5`.

### Status and next action

- Completed: complete final 54-path PR #94 changed-path scope proof; no prohibited path changes.
- Blocked: P0 actual operational receipt/readback; P1 exact issued V15 ledger and original October 25 book receipt; P2 timestamped complete same-book paired capture.
- Unchanged: P3 fallback diagnostics, P4 robustness and P5 decision.
- Next: continue P1 only with immutable new exact-ledger or original-receipt evidence; otherwise advance another independent safe gate without repeating the archive, current-main or PR-scope audits.


## 03:00 CST checkpoint | P1 indexed-artifact byte verification

### Objective, hypothesis and baseline

Close the limitation left by the 00:00 consistency check: independently rehash every committed research artifact referenced by the Grand Salami source index rather than validating only path presence and digest syntax. The hypothesis was that all current committed bytes match their latest indexed SHA-256 values and any repeated path digest represents an explicit checkpoint-specific version history. Baseline remained P0 false, P1 exact issued V15 ledger/original book receipt unavailable, P2 zero eligible paired dates, and no model/promotion decision.

### Sources, population and method

The audit pinned PR #94 head `666b655ac2be61b5db78ded3a7790517015c6a01` and source-index Git blob `ac3f55746c6583df57727ad8293df7b41c4a0d31`. It recursively collected every SHA-256 mapping whose path is under `docs/research/` or `scripts/research/`, fetched each current file at the pinned head and independently hashed its UTF-8 bytes. Private archive/member digests, off-repository paths, SQLite, account data and wagers were excluded.

The pinned base index contains 47 references to 44 unique files. This checkpoint adds its own three hash-verified research artifacts, producing a final indexed population of 50 references and 47 unique files.

| Rehash result | Count |
|---|---:|
| Final indexed references | 50 |
| Unique committed paths | 47 |
| Current files matching latest indexed digest | 47 |
| Missing paths | 0 |
| Unresolved current-byte mismatches | 0 |
| Paths with checkpoint-specific version history | 2 |
| Preserved historical digest variants | 2 |

### Version-history interpretation

Two paired-cohort audit paths carry both their original 23:00 December 19 digest and their later 03:00 December 20 digest. Current bytes match the later indexed digest exactly:

- `scripts/research/nhl_gs_paired_cohort_audit_20261219.py`: historical `61d3a4...`; current/latest `7b46e8...`.
- `scripts/research/test_nhl_gs_paired_cohort_audit_20261219.py`: historical `172f5c...`; current/latest `6b0b2f...`.

These are explicit historical versions, not unresolved corruption. The other 45 final paths have one indexed digest and match it.

### Validation, limitations and decision impact

Four tests pass: final manifest acceptance, missing-path rejection, latest-version mismatch rejection and collapsed-version-history rejection. Script SHA-256 is `2cfb003364359f8eb2afeee7ea4a9eadbec9cba2b627b8dbea7c7349695b9597`; test SHA-256 is `a29547a03bf09a08706c740690b5eb1ed8ff228361aa49a03f06508b564d757b`; result SHA-256 is `1a6fd0bfafd7126bc1976f8efdb53c06b1109bc32dab70c7f1261ca45f7ed5e2`.

This verifies committed artifact bytes only. It does not rehash private archives, authenticate book quotes, recover the exact issued V15 ledger, or establish model performance. Calibration, Brier/log loss, EV, ROI, CLV, Kelly, tier, prospective and cash-P&L metrics are unavailable. Evidence class is repository provenance plus synthetic validation. Decision: `INDEX_REFERENCED_BYTES_VERIFIED_VERSIONED_HISTORY_PRESERVED`; P0-P5 evidence gates do not change.

### Status and next action

- Completed: full version-aware byte rehash of every indexed committed research artifact, including this checkpoint's three artifacts.
- Blocked: P0 operational receipt/readback; P1 exact issued V15 ledger and original October 25 book receipt; P2 eligible timestamped same-book capture.
- Unchanged: P3 fallback diagnostics, P4 robustness and P5 decision.
- Next: continue P1 only with immutable new exact-ledger or original-receipt evidence; otherwise advance another independent safe gate without repeating the archive, current-main, PR-scope, index-consistency or byte-rehash audits.

## 04:00 CST December 21 | P1 October 25 coverage sensitivity

The December 20 plan remains fixed. At parent af74c351fbf0d56176177f8fcda85d97e73f0b12, test whether a missing game could reverse the October 25 Home +2.5 threshold classification. Use the original five-game spread checkpoint GS_SPREAD_DAY0_V1_RESEARCH (authority note NHL-GS-SPREAD-DAY0-V1-PRODUCTION-2026-10-25), trained on 2,621 paired ML games in seasons ending 2023 and 2024. No refit. The source and tracker predate the 14:00 CDT schedule. Original feature snapshot time, book IDs, quote time and settlement rules remain unverified.

The [inputs](../results/2026-12-20-nhl-gs-oct25-inputs.json) and [prior result](../results/2026-12-20-nhl-gs-oct25.json) are SHA-256 pinned in the [sensitivity result](../results/2026-12-21-nhl-gs-coverage.json). Rechecked NHL final reports 2026020180–184 using the five linked URLs. All 31 goals were in periods 1–3. Away minus home margins were +1, −3, +1, −4, +2. Full baseline 14−17 = −3. Enumerate every nonempty subset at the unchanged threshold, excluding outside games, prices and account data. Away exceeds +2.5 in 0/5 singles, 2/10 pairs, 1/10 triples, 0/5 four-game sets and 0/1 full slate. The only reversals combine MIN–VAN with FLA–CHI, MTL–WPG or both. The maximum four-game margin is +1. Any set containing NYI–DAL or COL–NSH stays below the threshold.

This bounds outcome sensitivity for one date. Subsets overlap and have no probability weights. The book may void incomplete slates. Confirmed book coverage stays 0/5 and settlement PENDING. No new forecast, calibration, proper score, return, sizing or prospective observation. No gate or authority changes. P0 receipt/readback and P1 issued V15 remain missing. P2 has zero eligible dates. P3–P5 unchanged.

Three tests passed with `python -m unittest discover -s scripts/research -p test_nhl_gs_coverage_20261221.py -v`. A separate bitmask enumeration confirmed the three reversals and the result reproduced exactly. Artifact hashes in source index gs_20261221_0400. Next recover the dated book coverage and void terms or, absent fresh P1 evidence, test P2 identity and time checks against the registered protocol.

## 05:00 CST checkpoint | P2 prospective manifest gate

**Objective and hypothesis.** Verify that the registered paired-cohort intake rejects incomplete identity, slate coverage, book, side-pair, rule, capture-time and feature-cutoff evidence, while retaining concurrent blockers. The real-data baseline remains zero admitted prospective dates.

**Eligible data and method.** Synthetic protocol validation only: one complete three-game control plus 12 single/compound mutations. No real quote, outcome, model probability, account row or wager was used. The existing inclusive 300-second timing test was not repeated as a new empirical result; this adds complete-manifest and multi-gate reason-retention checks.

| Check | Result |
|---|---:|
| Synthetic manifests | 13 |
| Complete controls admitted | 1/1 |
| Mutants rejected | 12/12 |
| Mutants retaining all expected blockers | 12/12 |
| Real prices / outcomes / prospective dates added | 0 / 0 / 0 |

**Decision and limitations.** P2 intake controls advance, but the prospective cohort remains empty. The compound manifest retained incomplete official membership, book mismatch and invalid feature cutoff together. This is deterministic synthetic validation, not calibration, out-of-sample performance or cash evidence. Missing real evidence is unchanged: complete stable official IDs, authenticated same-book direct and constituent pairs, original per-quote times inside the registered window, explicit settlement terms, and an immutable pre-outcome feature/score manifest. No release, V11 score, tier, Kelly, stake, wager, account, production or operational-sync conclusion.

Four focused tests pass and normalized JSON exactly matches the generator. See [decision](../decisions/2026-12-21-nhl-gs-protocol-manifest-gate.md), [result](../results/2026-12-21-nhl-gs-protocol-manifest-gate.json) and the source index. Next: obtain a real complete paired capture; if unavailable, continue P1 receipt/V15 recovery without repeating completed audits.

## 06:00 CST December 21 | P2/P5 overnight close

The December 20 plan closes without a plan change. The latest archived run for each of December 11, 12, 13 and 19 covers four dates, 30 games, eight direct-total sides and 60 constituent-total sides. All four have a direct pair, strictly prior features and a run start before first puck. Each nevertheless fails all eight registered primary gates: complete official membership, stable IDs, authenticated direct quote, explicit settlement rule, original direct timestamps, original constituent timestamps, independent same-book identity and the verified five-minute pre-puck window. Every gate passes 0/4 dates; the prospective cohort remains 0.

This is retrospective evidence-coverage reconciliation, not model scoring. The four-date descriptive fallback is unchanged: V15 minus market-sum Brier -0.0160831432, interval [-0.0572565350,+0.0250902486]; log loss -0.0166731575, interval [-0.0588011151,+0.0254548002]; V15 lower on 2/4 dates. The intervals cross zero. Calibration of the prospective cohort, EV, ROI, CLV, Kelly, tier, stake and actual cash P&L remain unavailable.

Four tests pass and the normalized result reproduces exactly. See [close decision](../decisions/2026-12-21-nhl-gs-overnight-close.md), [coverage result](../results/2026-12-21-nhl-gs-blocker-coverage.json) and source-index checkpoint `gs_20261221_0600`. P0 remains blocked; P1 is partial with exact issued V15 and original book receipt missing; P2 controls are verified but the real cohort is empty; P3 fallback is complete and descriptive; P4 remains unstable; P5 is not eligible. Next capture one complete future paired slate, or resume P1 only on immutable new exact-ledger or original-receipt evidence.

