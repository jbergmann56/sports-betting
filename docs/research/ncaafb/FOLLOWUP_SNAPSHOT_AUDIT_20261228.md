# Follow-up original snapshot — December 28, 2026

Night beginning December27; item N27-2c. Reads and analysis December28 03:56–03:58CST. Baseline [9b57ecf](https://github.com/jbergmann56/sports-betting/commit/9b57ecf54838504a38a26086a83937fd87cbdbfb); opening plan b53e0baa48a9183d8d52476576e7534a5d7c8ee0 unchanged. PR26 closed/unmerged, historical only. Required evaluator, latest PLAN_B, probability contract and reporting instructions read before analysis.

## Objective and method
Hypothesis: the previously uninspected05:30UTC saved source narrows the recorded window for401874411's kickoff change, or supplies a new eligible outcome. Baseline is the hash-bound04:52source and frozen34-game P7roster. Verify original receipt→manifest→body SHA-256 references, compare exact participant IDs and event/competition/startDate fields across all34games, and count finals separately inside/outside that roster. No forecast replay, feature regeneration, fit, missing-probability filling or new line retrieval.

Population:47source events in each snapshot; fixed34games/204side-market contract rows, December21,2026–January3,2027. Six contracts per physical game are collapsed only after all frozen identity fields agree. Do not use receipt35scheduledgames/350modelrows as the P7population. Outside-roster events are excluded from validation even when final. No account payload, wager or cash amount was accessed.

## Sources and new findings
Original saved folder1WCcGdfuVYRAxDPZ8jq85zMY5LTTevc78 has32entries, complete single page; run_archive.json not listed. No archive-index binding claimed. Only three new original payloads recovered:

| Artifact | Drive ID | Bytes | SHA-256 |
|---|---|---:|---|
| run_receipt.json | 1d1VNPGd9f3oYXkAik8dpertOCxB38b3f | 4732 | 613e0d0b2abe427863593daaa0063e57c4aa0f282fb906feb456b308c81422a6 |
| sources.json | 1IkOOq3gs7amFwJIlVZ6S6GRmIhTT9MFD | 1253 | 729e212ec75a29db3a8bb1b0b67cf30eb3f9e137c5f98c2ae751a78942d4d639 |
| espn_bowls.json | 1XHNQTuhxYX3koaIF3qvS6JdSPP99AoB_ | 819291 | 3221a460b83b0cbecb1febb94f0e9b82c9985cd6b49010613e3f873652c404fb |

The receipt pin is newly recorded from recovered bytes; it is not an independently timestamped original receipt pin. Manifest and body references agree exactly. Earlier body21909974720059987df107d6dcf44e9c84ccac969d0b02269ee45fc1bf219bd2 and original package723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5 were reused with pin checks, without repeating previous performance analyses.

Source URL preserved in evidence: ESPN2026postseason week1 groups80 scoreboard. Capture20261220T053024Z_ccbee9; source-observedDecember20 05:30:19.212298UTC; selection05:30:26.532462; score05:30:31.354565. Receipt previous_score exactly references prior04:52:20.880832. These are source declarations, not independent temporal attestation.

| Measure | Earlier04:52source | New05:30source | Interpretation |
|---|---:|---:|---|
| Source events | 47 | 47 | Same count |
| All source finals | 8 | 9 | One additional final |
| Frozen-roster participant/start matches | 34 | 34 | No change |
| Frozen-roster finals | 0 | 0 | No eligible outcome |
| Quarantine401874411 scheduledUTC | December23 01:30 | December23 01:30 | Later01:40 change still unresolved |

All34roster comparison records unchanged. New outside-roster final401874298 is excluded; all9finals are outside the fixed roster. Event/competition/startDate still match locked01:30 for401874411. The declared01:30 history extends38minutes9.783247seconds beyond the earlier04:52observation, but does not locate first knowledge of01:40 or clear quarantine.

A distinct scope issue is now explicit: this receipt labels R13_2026_BOWL_RESEARCH_V1,35scheduledgames/350modelrows and a new declared quote05:27:39UTC. These are not the frozen P7release's34games/204contracts or03:41:49quote. The05:27manual provenance and actual board/cohort payloads have not been inspected; do not adopt those probabilities or expand P7coverage.

## Frozen identities and unchanged performance
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1; P7 NCAAFB_P7_JOINT_TILT_20261219_V1. Declared feature cutoffDecember15 22:18:26UTC, frozen manual quoteDecember20 03:41:49UTC, P7score04:48:28.347240/seal04:48:29.002828UTC. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains separate13:45:26quote/17:56:59.454892freeze. Independent feature/training/quote/forecast availability remains unverified. The follow-up receipt is source provenance, not model execution certification.

Fresh source screen:31daily-root entries, latestdatedDecember26, same two known runs063139/133003, no next-page tokens and noDecember27/28datedchild. Thus0new outcome admissions, no old forecast rescoring, and current10admitted/23pending/1quarantined unchanged.

Earlier n10 decisive Brier scores, reused unchanged, lower better:

| Market | P6 | P7 | Same-quote market |
|---|---:|---:|---:|
| ML | 0.240552 | 0.241449 | 0.180895 |
| Spread | 0.338015 | 0.342881 | 0.246815 |
| Total | 0.225356 | 0.231722 | 0.248936 |

Prior P7minusmarket spread+0.096066, nominal95%interval[+0.006843,+0.195727]; all P7minusP6Brier intervals span0. New calibration/error/return metrics unavailable because no new eligible observation or probability analysis ran. This is retrospective source chronology analysis; prior recorded-lock outcome comparisons are not newly certified held-out/prospective validation. Synthetic auditor tests are not model evidence. Actual cash P&L not analyzed/inferred.

## Validation and changes
Added research-only follow-up auditor and4focused test methods: unchanged identity, duplicate/missing IDs, participant conflict/all3start fields, and outside-roster final exclusion. Final4/4pass,0skips; realdata audit passes exactpins and34joins. Initial full-data execution rejected an unnecessary one-market deduplication because each market has two sides; removed that unused line and retained explicit six-contract identity consistency checks, then reran4tests and full audit successfully. Count4distinctmethods once, not8. Night total27unique methods; prior23notrerun, previousnight43excluded.

Safe code/result/inventory/docs synchronized to the authoritative branch. Exact seven-file readback, branch HEAD and push/PR workflow/status checks are inspected after publication and reported in the user-facing checkpoint; no CI pass inferred from empty lists. All operational files and frozen roles/tiers/eligibility/sizing unchanged. Probability estimates remain separate from eligibility; no modeldata import claimed.

## Full plan, blockers and next task
N27-1original415year2023P7tuple export/hash still missing after bounded named-tree/archive/receipt searches; no reconstruction. N27-2partial: first/follow-up source bindings and provider metadata complete; independent timing/historical revision media/runtime proof open. N27-3partial: later source verified, new-onlyvalidation awaits eligible new source. N27-4ongoing: dated checkpoints retained,December28 06:00close pending. Opening plan unchanged.

| Broad plan | Status and remaining work |
|---|---|
| B1segmentation | Partial |
| B2spread | Partial; tier optimization pending |
| B3moneyline | Partial; odds-range/coherence/tier work pending |
| B4totals | Partial; over-under/projected-total/line-range/tier work pending |
| B5validation | Partial; independent multiweek/held-out/prospective support incomplete |
| B6portfolio/sizing | Pending |
| B7promotion/release | Pending |
| B8probability/eligibility | Partial; broader coverage/backfill open |

Blockers carry forward: original manual writer;3historicalP6runtime identities; originalP7tuples/feature availability;Activefitidentity; independent feature/training/quote/forecast timing;4November2manifest variants;Week11producer/status/finalizedbundle;Texas–Wakecrosswalk;401874411/later eligible finals. Original2851P6support payload is recovered, not missing. Three prior revision-content reads failed unsupported MIME; no repeated failing reads here.

Next **N27-2d**: recover this run's board_input.json1-NzDNavJ2p6KHKii4Eq1RMHinYh_QBJQ andcohort.csv1fcjH1lHw-616U3vQy7DcMt_DeJwa4Vot. Check receiptpins ad5b1760ea0a0a3c12587b5314770343f9521b14ec70b0f96a74df9b593b9c4c and1bc4d982f95745799913ecbc7204a13df23fd7005224804f9b47b7c17d9e958f; inspect35vs34population and05:27:39quote/manual-source declarations without adopting new quotes or probabilities. No operational modifications, refit or scope expansion. Independently screen newly saved outcomes. No user input currently required.
