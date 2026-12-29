# Opening research — night beginning December 28, 2026

N28-1, 22:00 checkpoint. Baseline 6be74d57115beebe1dd315fc382cfa6baf1537c2; preanalysis plan recorded at 65e69eb42b13a6589a885da58907db47795666ea. Required four project instructions read before analysis. No plan changes or missed opening inferred.

## Objective, sources and method
Test whether the original 05:30 event audit explains the BYU–Georgia reference conflict, using receipt-pinned originals and no forecast rewrite. Original run 20261220T053024Z_ccbee9 declares selection December20 05:30:26.532462 UTC and source observation 05:30:19.212298 UTC.

Recovered original event_audit.json from Drive file 1C2gDXZsJABffiLFqs72DUdPb8R4iA2kr, 9299 bytes, SHA-256 e908984b60c2e831e9b60a89f19d99d110c07d06e536daec0c2ebe7e72f689d2. Exact hash equals original receipt files[event_audit.json]. Receipt 1d1VNPGd9f3oYXkAik8dpertOCxB38b3f retained from prior verified recovery, SHA 613e0d0b2abe427863593daaa0063e57c4aa0f282fb906feb456b308c81422a6.

Reused original board_input.json (Drive 1-NzDNavJ2p6KHKii4Eq1RMHinYh_QBJQ, 17627 bytes, SHA ad5b1760ea0a0a3c12587b5314770343f9521b14ec70b0f96a74df9b593b9c4c) and cohort.csv (Drive 1fcjH1lHw-616U3vQy7DcMt_DeJwa4Vot, 3595 bytes, SHA 1bc4d982f95745799913ecbc7204a13df23fd7005224804f9b47b7c17d9e958f). Rechecked all three hashes locally before joins.

Research auditor requires unique nonempty event/ESPN/reference IDs, exact listed participants, CONFIRMED statuses and equivalent event/ESPN/board start instants. Central standard time is explicit for this December–January board. Population is all 35 saved listed games, plus 13 unlisted cohort rows excluded from mapping comparison. Start agreement describes event identity and never establishes quote observation or pregame possession.

## New results
| Check | Result |
|---|---:|
| Original audit / board / cohort rows | 35 / 35 / 48 |
| Listed event-to-ESPN, participant and start matches | 35 / 35 |
| Board reference equals saved event ID | 34 / 35 |
| Unexplained reference aliases | 1 |
| Independent pregame certifications / new probabilities | 0 / 0 |
| Frozen roster or forecast changes | 0 |

BYU (#8) @ Georgia (#1) audit explicitly maps saved event_id 35146798 to ESPN 401874342 with January1 21:00 UTC start. Board reference 34935995 joins through the cohort's same participant description, but the audit contains no explanation of that reference substitution. This narrows the conflict to board-reference versus saved-event-ID lineage. It does not resolve the alias or justify rewriting the frozen cohort. No row was admitted from this mapping alone.

## New saved outcome discovery
Fresh daily-root listing 1SZk8SBfj3OB-SzwR3L951sm5m1Sd-RNk returned 33 entries, no next token, latest dated folder December27 (1h3-U-fR8uMim4bq9oiiJFhi5BB2cmwlt). Its one returned run is 20261227T133004Z_aaff41b1 (1tlXl84ibBrsDT6gVTzekxU8xBvlp8Qqw). This advances the previous close's latest dated folder December26 / 31 root entries.
The run listing returned only original_r13 (1m_iQ6aZ34v7_VvEgHl2ACb2BhjZV8nle) and daily_betsheet (1avjb9zo2-3G48Rj1WdMoJ4f-ZcRSt10x). Both child listings returned files=[] and no token. No source body or receipt was recovered for this newer run. Empty listings do not establish global source absence. No new final or score is asserted. N28-3 now has a concrete independent source-recovery lead.

## Baseline, coverage and limits
Fixed P7 cohort remains 34 postseason games / 204 side-market contracts, December21,2026–January3,2027. Performance requires exact frozen identity/participants/start and verified final, excludes outside-roster games, and holds Arizona State–Washington (401874411) for 01:30 versus 01:40 UTC discrepancy. 10 admitted / 23 pending / 1 quarantined, change zero.

P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 and P7 NCAAFB_P7_JOINT_TILT_20261219_V1 remain frozen. Declared feature cutoff December15 22:18:26 UTC, manual quote December20 03:41:49 UTC, P7 score04:48:28.347240 / seal04:48:29.002828. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 has separate quote13:45:26 / freeze17:56:59.454892. Later R13 receipt's05:27:39 quote and35-game scope remain separate. Independent feature/training/quote/forecast chronology remains unverified.

Prior n10 decisive Brier scores are reused unchanged, lower is better.
| Market | P6 | P7 | Same-quote market | Change |
|---|---:|---:|---:|---:|
| ML | 0.240552 | 0.241449 | 0.180895 | 0 |
| Spread | 0.338015 | 0.342881 | 0.246815 | 0 |
| Total | 0.225356 | 0.231722 | 0.248936 | 0 |

Prior P7-minus-market spread difference +0.096066, nominal95% interval [+0.006843,+0.195727]. All prior P7-minus-P6 Brier intervals span zero. These small retrospective results support no promotion. Mapping diagnostics produce no new uncertainty estimate, calibration metric, held-out/prospective advantage, ROI or actual cash P&L. Four synthetic validation methods are separate from physical games.

## Changes and tests
New research-only n28_event_mapping_audit.py and four focused unit methods. Command python3 -m unittest test_n28_event_mapping_audit.py -v passed 4/4, zero skips. Corruption cases cover hash mismatch, duplicate identity, participant/ESPN conflict and start conflict. Real-data auditor passes all35 listed joins and retains the one alias as unexplained. Prior31 tests not rerun or counted tonight. No operational source/model/tier/eligibility/sizing edits. No wagers or modeldata import.

## Current plan and next action
| Item | Status |
|---|---|
| N28-1 original event audit | Bounded inspection complete; alias still unexplained |
| N28-2 original quote/training/runtime evidence | Open |
| N28-3 new-only validation | New Dec27 run located; child listings empty, source bytes not yet recovered |
| N28-4 hourly checkpoints / close | Opening recorded, final close pending |
| B1 segmentation | Partial |
| B2 spread | Partial; tier work pending |
| B3 moneyline | Partial; price range/coherence/tier work pending |
| B4 totals | Partial; line/total/side/tier/calibration work pending |
| B5 validation | Partial |
| B6 portfolio/sizing | Pending |
| B7 promotion/release | Pending |
| B8 probability/eligibility | Partial |

Blockers remain original quote writer/digest input, three P6 runtime identities, original415 P7 year2023 tuples/feature availability, Active fit record, independent chronology, four Nov2 manifests, Week11 producer/finalized bundle, Texas–Wake and BYU–Georgia crosswalks, quarantined kickoff and new eligible outcomes. P6 support payload is recovered. No user input required.

NEXT N28-3a recover December27 run's original receipt and ESPN source from its empty-listed children using connected-source search/metadata and saved originals. Require exact receipt/source hashes and archive binding before evaluating new finals. If recovered, apply frozen eligibility and new-only validation. Independently follow original quote-writer/alias evidence where available. Do not infer outcomes from calendar date.
