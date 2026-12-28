# Provider revision audit — December 28, 2026, 03:00 CST

Night identity: **December 27**, unchanged across midnight. Item **N27-2b**; baseline [0d313c6](https://github.com/jbergmann56/sports-betting/commit/0d313c6de261f6e69393e39ff7ad1abb44b6cb43). Opening plan [b53e0ba](https://github.com/jbergmann56/sports-betting/commit/b53e0baa48a9183d8d52476576e7534a5d7c8ee0) remains in force. Checkpoint prepared December28 03:09 CST; provider reads bounded by 09:06:27–09:08:45UTC.

## Objective, hypothesis and method

Test whether provider revision evidence can independently bind the first P7 source/review/lock bytes to pregame timestamps, beyond the internally consistent declarations established at 02:00. Baseline: three known original SHA-256 pins, zero independent historical revision bindings. Compare current raw bytes with known pins and provider SHA-256/MD5/size; list revisions; attempt each reported current revision; compare reported times to existing declared times. Do not infer historical byte identity from a matching current checksum, size or a current revision listing.

Population is exactly three research artifacts. Exclude unrelated files, author identities, account/wagering payloads, frozen forecast rescoring, and model changes. Source provenance: Google Drive current raw fetch, files.get metadata with explicit checksum fields, revisions.list(pageSize1000), and fetch_file_revision for each listed revision ID. The connector does not expose a revision checksum, raw revision media or a pagination continuation field in its revision-list schema. One returned revision per file is not a claim that no other version ever existed.

## Exact sources and findings

All dates/times below are **December20,2026 UTC**. Full IDs, pins, revision IDs, errors and read window are in [safe provider input](evidence/provider_revision_input_20261228.json) and [computed audit](evidence/provider_revision_audit_20261228.json).

| Artifact / Drive file ID | Current bytes | Creation time | File/revision modification time | Revision minus embedded time |
|---|---:|---|---|---:|
| P7 lock / 1DaGabTDtC3g8j2z2WozeSlbL0iy-vWyh | 1,494 | 04:48:29.125 | 04:48:29.125 | +122.172ms |
| First ESPN body / 1WG5d_DuldB0fO0fi1LQ-OkBYYKggXaKY | 801,418 | 04:52:09.430 | 04:52:09.431 | +1.949ms |
| First review / 1SbqaxniYiS34B3g2bfaE1dkxMLX2hAkw | 852 | 04:52:33.900 | 04:52:33.901 | +10.819ms |

Current raw SHA-256 pins, each matching provider SHA-256 and the recovered original:

- Lock: c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b.
- Body: 21909974720059987df107d6dcf44e9c84ccac969d0b02269ee45fc1bf219bd2.
- Review: 6caed8e0339d9e7b3864119c97d57417a0837c6b0041692931f50f1deacc1d52.

**3/3** current SHA-256, MD5 and size comparisons match. **3 revisions** returned total; each is reported current, previousRevisionId null and keepForever false. **3/3 revision-content reads fail** with INVALID_ARGUMENT, “No supported mimetype returned for revision,” including the actual revision ID in each evidence row. No revision media bytes or revision checksum were returned. Thus **0/3 historical revision hash bindings** and **0 newly certified independent pregame possession bounds**.

Reported times follow lock → source → review and lie 35.124–35.192 hours before the earliest locked start December21 16:00UTC. These are timestamp comparisons, not proof that current bytes existed then. Google documents file modifiedTime as settable, revision modifiedTime as output-only, potentially incomplete API revision history, and retention/download constraints for blob revisions. We did not change keepForever or any Drive artifact. The observed connector error does not establish its underlying cause or that revisions are absent.

Primary API references, retrieved December28:
[files resource](https://developers.google.com/workspace/drive/api/reference/rest/v3/files),
[revisions resource](https://developers.google.com/workspace/drive/api/reference/rest/v3/revisions),
[revision management](https://developers.google.com/workspace/drive/api/guides/manage-revisions),
[v2/v3 timestamp comparison](https://developers.google.com/workspace/drive/api/guides/v2-to-v3-reference).
Current-checksum and revision-metadata evidence is stronger than embedded clocks alone, but does not close byte-bound independent timing under this plan.

## Model identity, coverage and performance baseline

P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 and P7 NCAAFB_P7_JOINT_TILT_20261219_V1 remain frozen. Declared feature cutoff December15 22:18:26UTC; manual quote December20 03:41:49UTC; P7 forecast04:48:28.347240/seal04:48:29.002828UTC. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains its separate13:45:26UTC quote and17:56:59.454892UTC freeze. Historical feature/training/quote availability is not certified by these three file checks.

New-only source screen: complete daily-root page **31 entries**; latest dated folder December26 contains the **same two known runs**, latest20261226T133003Z_a75c6d95. Neither listing has a next-page token. No December27/28 dated child, no new run to admit and no old outcome replay.

Frozen postseason population34games: **10 admitted /23 pending /1 quarantined**, unchanged. Prior source47events/20finals included11roster final observations, of which1quarantined; outside-roster finals excluded. Exact IDs/participants/start and frozen forecast/quote contract remain required for admission. ArizonaState–Washington401874411 retains locked01:30 versus later01:40UTC start conflict; an earlier01:30 body cannot establish when01:40 became known.

Prior ten-game decisive Brier scores, **reused; not recomputed here**:

| Market | P6 | P7 | Same-quote market reference |
|---|---:|---:|---:|
| Moneyline | 0.240552 | 0.241449 | 0.180895 |
| Spread | 0.338015 | 0.342881 | 0.246815 |
| Total | 0.225356 | 0.231722 | 0.248936 |

Prior P7 minus market spreadBrier +0.096066, nominal95%interval[+0.006843,+0.195727], n10; all P7-minus-P6Brier intervals include0. No new calibration, error, return, ROI or cash metrics are available from this metadata audit. Current evidence is source/chronology analysis; prior outcomes remain retrospective recorded-lock diagnostics with independent timing gaps, not newly validated held-out or prospective evidence. Synthetic auditor tests are not model-performance observations. Actual cash evidence is not analyzed.

## Changes, validation and decision

Added a research-only provider-revision auditor and four focused unit methods: identity without historical certification; SHA/MD5/size/known-pin corruption rejection; revision ID/size/time inconsistency rejection; and unexpected successful content response/naive-clock rejection. **4/4 pass, zero skips**; full three-artifact real-data audit succeeds with explicit failed-download states. Prior result bytes exactly match the Git checkpoint. Night total **23 unique focused methods** (prior19 not rerun); previous night's43 excluded. No numerical probability, eligibility, tier, sizing, model or operational file changed.

Publication verifies exact seven-file readback, branch HEAD and available push/PR workflow and combined-status responses after commit. The run report records their actual result; empty lists are not CI passing. A transient orchestration btoa helper error occurred before any test ran; it was corrected by writing the exact Git text locally, then byte comparison and all four tests passed. It is not counted as a failed research experiment.

N27-2b bounded provider inspection is complete; independent historical timing remains open. This supports recording external metadata consistency and an exact access limitation, not upgrading pregame validity or promoting a model. Probability estimation remains separate from eligibility under PROBABILITY_OUTPUT_CONTRACT.md.

## Full plan and carry-forward

| Plan item | Status after this checkpoint |
|---|---|
| N27-1 original415year2023P7tuples | Open; named-tree/targeted archive/earlier-receipt searches completed, original trainingSHA e20882892f823d816dcc6ccc2fb3926d162bacc5cd9ab6abe7fb55d527ce6891 unreproduced; no feature regeneration |
| N27-2 chronology/runtime | Partial; first source binding and provider metadata inspected; historical revision bytes, independent captures and runtime/feature/quote proof remain missing |
| N27-3 new-only validation | Partial; later saved source verified at23:00, no new eligible final in this run;10/23/1 unchanged |
| N27-4 checkpoints/close | Ongoing;22/23/00/01/02 checkpoints already recorded,03 checkpoint publication checked separately;December28 06:00 close pending |
| B1 segmentation | Partial |
| B2 spread | Partial; model-specific tier optimization pending |
| B3 moneyline | Partial; odds-range/coherence/tier optimization pending |
| B4 totals | Partial; over/under, projected-total/line-range/tier work pending |
| B5 validation | Partial; independent multiweek/prospective timing evidence incomplete |
| B6 portfolio/sizing | Pending |
| B7 promotion/release | Pending; no authority change |
| B8 probability vs eligibility | Partial; fixed projections complete, broader coverage/backfill open |

Other exact blockers carry forward: original manual-line writer;3historicalP6runtime identities; originalP7tuples and feature availability; Active fit identity; independent feature/training/quote/forecast chronology;4November2manifest variants;Week11producer/status/finalized bundle;Texas–Wake crosswalk;quarantine/later eligible finals. Original2851P6support payload is recovered, not missing.

**Next N27-2c:** inspect new original05:30UTC run folder1WCcGdfuVYRAxDPZ8jq85zMY5LTTevc78 under December19local folder. Recover receipt/manifest/body pins and compare the previously uninspected snapshot's34-game participant/start fields to the bound04:52body, focusing on401874411. Report any bounded declared observation window without independent-time or quarantine-clearance claims. Screen newly saved outcomes separately. No model fit, feature generation, probability filling, rescoring or policy change. No user input currently required. This is continuation under the existing plan, not a scope change.
