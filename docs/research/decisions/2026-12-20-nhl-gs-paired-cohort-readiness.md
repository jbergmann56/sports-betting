# NHL Grand Salami paired-cohort readiness checkpoint

**Night:** December 19, 2026 (America/Chicago, identified by the 22:00 start)  
**Checkpoint:** December 20, 2026 at 00:00 CST  
**Authority:** [Grand Salami research plan](../plans/2026-12-03-nhl-grand-salami.md) and [paired-cohort protocol](../plans/2026-12-04-nhl-grand-salami-paired-cohort.md)  
**Classification:** retrospective capture-readiness audit and descriptive settlement diagnostic; not prospective validation, price evidence, cash performance, promotion or sizing.

## Objective and hypothesis

Test whether the saved December 11–19 NHL runs contain even one slate that satisfies the preregistered primary-cohort gate: complete official slate IDs, authenticated same-book direct Grand Salami and constituent totals, explicit settlement rules, and original per-quote timestamps inside the inclusive five-minute window before first puck. The working hypothesis was that the newer December 19 nine-game run might close the evidence gap left by the December 11–13 archives.

It did not. The December 19 run supplies a complete model-side slate and a settled 57-goal outcome, but it repeats the missing quote-provenance fields. It therefore supports a retrospective probability diagnostic only.

## Sources, population and exclusions

The read-only audit checked five saved runs representing the latest saved run on four Central Time dates. It opened only named model, intake and receipt members; it did not read the account SQLite members bundled in one archive.

| Archive | SHA-256 | Dates / runs | Latest-date games |
|---|---|---:|---:|
| `NHL_RUN_EVIDENCE_2026-12-11_12.zip` | `edb3865a060a70d07014c72c202ee927b99c6367f91d133ff1b7104b71574de1` | Dec. 11 and an earlier Dec. 12 run | 4 / 11 |
| `NHL_RUN_EVIDENCE_2026-12-12_UPDATED.zip` | `0c453375630f7493179b942963522fc60e3ead68fe9b28a8c77dd635db23e5ba` | later Dec. 12 run | 13 |
| `NHL_RUN_EVIDENCE_2026-12-13.zip` | `31a4465b7202cde28f5ebd38f8bc65f524bd675aef575f6a10d2af627d912be3` | Dec. 13 | 4 |
| `NHL_Run_Evidence_2026-12-19.zip` | `c7f09b1c7a3645f9574e08ce1266ae2371556c23813838d3c2a9c56fe13d4c98` | Dec. 19 | 9 |

Population after selecting the latest run on each date: **4 dates, 30 games, 8 direct Grand Salami total sides and 60 constituent total sides**. Inclusion required a regular-season slate, feature history strictly before its slate date, a run start before first puck, and all preregistered quote fields. A date stayed in the coverage ledger when blocked. No row was backfilled from a later quote, another sportsbook, a proxy timestamp or an outcome.

For December 19, the official scores total 57 goals: the first eight finals sum to 54 and official NHL gamecenter reports San Jose 2, Vancouver 1 for game `2026020575`. The forecast run started `2026-12-19T15:47:44.187240Z`, 80.26 minutes before its archived first-puck time. The input receipt has `observed_utc=null`; its nine board rows have no original quote time or official ID.

## Model and chronology identity

- Frozen Day-0 scorer SHA-256: `ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579`.
- V15 artifact SHA-256: `88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff`.
- December 19 scored ledger SHA-256: `7352d04b5c78f46068518bad8ce183929e4de13cd4b98690bd3be9faaa1dcec7`.
- December 19 GS specification SHA-256: `1de7d224c69962dfb2e9cd6fa5aba4246a66f3bd25289d948e81807e906cd456`.
- December 19 direct total: 53.5, Over −122 / Under +102; source label `Bovada user pasted`, quote status `USER_PASTED_UNAUTHENTICATED`, no market rule or original observed time.
- V15 Grand Salami track: `V15-INDEPENDENT-POISSON`; constituent totals use `NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22`.

All four selected runs use feature histories strictly before the slate date and start before first puck. This validates feature chronology, not quote chronology. The exact historical issued V15 ledger remains unrecovered; this single saved slate is not a substitute.

## Method and baseline

The primary readiness test applies the registered five-minute rule exactly: every direct and constituent quote time must exist, every time must precede first puck, and the latest minus earliest capture must be at most 300 seconds. Six synthetic boundary tests cover 4:59, 5:00, 5:01, a time at first puck, a missing time, and the probability-score control.

Because December 19 is ineligible for the primary price-matched cohort, its outcome is reported separately. The descriptive comparison scores the saved V15 independent-Poisson Grand Salami probability against a Poisson control centered on the sum of the nine constituent game-total lines. The half-goal direct line has zero push probability. Brier is the summed three-category score and log loss uses natural logarithms; lower is better.

## Quantitative results

### Cohort readiness

| Measure | Result |
|---|---:|
| Latest saved dates audited | 4 |
| Games | 30 |
| Direct GS total sides | 8 |
| Constituent total sides | 60 |
| Direct sides with original quote times | 0 / 8 |
| Constituent sides with original quote times | 0 / 60 |
| Eligible primary-cohort dates | **0 / 4** |
| Prospective scored rows added | **0** |

December 19 fails seven gates: official slate certification, stable official IDs, authenticated direct quote, explicit settlement rule, original direct capture times, original constituent capture times, and independently verified same-book identity. December 11 and 13 have the same seven failures; the updated December 12 run has the same failures. The earlier December 12 run additionally lacks the direct total pair.

### December 19 descriptive settlement

Observed: **57 goals, Over 53.5**.

| Probability model | Mean / center | P(Over) | Brier | Log loss |
|---|---:|---:|---:|---:|
| V15 independent Poisson | 56.152407 | .630936 | .272416 | .460550 |
| Sum-of-lines Poisson control | 55.500000 | .597755 | .323602 | .514574 |
| V15 minus control | +.652407 goals | +.033181 | **−.051186** | **−.054024** |

This is one retrospective slate. It is not a qualified prospective row, a calibrated edge, a price-relative EV comparison, or proof of improvement. The direct price exists in the saved input, but its original timestamp and authentication do not.

## Uncertainty, calibration and limitations

No interval or calibration curve is estimable for the primary cohort because its eligible sample remains zero. A one-slate retrospective score difference has no useful sampling uncertainty and cannot support superiority. The archive verifies hash identity and model-side chronology but not sportsbook observation time, same-book simultaneity, market rule or full-slate official identity. The official outcome does not repair those pregame evidence gaps. No actual cash wager, stake, settlement, account P&L, tier, Kelly or authorization was read or inferred.

## Decision impact and changes since the previous checkpoint

- New: December 19 was added to the readiness ledger; the audited population moved from 3 dates / 21 games to 4 dates / 30 games.
- New: the December 19 GS total was settled descriptively at 57 goals and scored against the frozen V15 and market-sum control.
- Unchanged: qualifying prospective slates remain 0; exact historical V15 issuance remains blocked; operational shared-store synchronization remains unverified; no model or sizing decision is supported.
- Frozen V11 scoring, release roles, tiers, daily behavior, account data and the operational roadmap were not changed.

## Verification and evidence

```text
python -m unittest -v test_nhl_gs_paired_cohort_audit_20261219.py
6 tests passed
```

| Artifact | SHA-256 |
|---|---|
| `scripts/research/nhl_gs_paired_cohort_audit_20261219.py` | `5b80723dc62d292eed37b9c0ec73acf0ae91413b0db2b5bdeb0b88fa9fd5e837` |
| `scripts/research/test_nhl_gs_paired_cohort_audit_20261219.py` | `3fb29051307fa63cac4be0a3b5dd6647a979580eaae2a9c5cdcb389cd73e4c1c` |
| `docs/research/results/2026-12-20-nhl-gs-paired-cohort-readiness.json` | `51fe3c7a2bf3efc5a2aa6e4b5e5b794e3732d84e5b3f84d0c70325282de80a97` |

## Full current research plan

| ID | Gate | Status after this checkpoint | Next evidence |
|---|---|---|---|
| GS-0 | Verify Git and actual shared `modeldata` synchronization | **Blocked** | Actual operational SQLite receipt plus independent readback; isolated/test-store evidence is insufficient. |
| GS-1 | Recover exact frozen comparisons | **Partial / blocked** | Original spread checkpoint is recovered within its documented limits; exact issued historical V15 ledger remains unavailable. |
| GS-2 | Freeze and populate paired cohort | **Protocol complete; data gate blocked** | 0/4 audited dates qualify. Capture official IDs, rule, authenticated same-book direct/constituent quotes and original timestamps inside five minutes. |
| GS-3 | Compare probability models on common eligible dates | **Blocked for primary evidence** | Requires GS-2 rows. Historical V14/lattice/V15-clone comparisons remain descriptive and separate. |
| GS-4 | Fixed recency sensitivity and prospective collection | **Protocol/code ready; 0 prospective scores** | Score only a future qualifying pre-outcome manifest; no tuning on observed outcomes. |
| GS-5 | Decision and application handoff | **Blocked** | Sufficient eligible evidence, paired uncertainty, decision record, independent implementation, parity, CI and explicit approval. |

**Next priority:** preserve every future date in the coverage ledger, but count no primary result without original per-quote timestamps, official slate IDs, explicit rules and authenticated same-book direct/constituent quotes. In parallel, continue the exact historical V15 issued-ledger search without substituting retrospective clones.
