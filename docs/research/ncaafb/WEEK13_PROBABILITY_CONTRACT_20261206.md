# Week13 research probability-contract projection — 2026-12-06

## Objective and hypothesis
Resume draft PR #26 at `76c30b62a024a5dc93e0e32dfbbf16fcbfefc604`, after reading VERIFICATION_LEDGER_EVALUATOR.md, latest PLAN_B.md and PROBABILITY_OUTPUT_CONTRACT.md. The next unblocked B8 task is to represent the entire saved69-game Week13 roster without equating probability support with betting eligibility.

Hypothesis: existing archived outputs can be represented exactly, with both sides, missing inputs, release identity and timing uncertainty explicit, without rerunning a model or expanding selective gates. **Result:**828 unique game/side/label records;103 supported archived vectors,725 unsupported records including one retained conditional-only total, zero authorization. This completes a representation subtask, not calibration or multiweek validation.

## Exact sources, population and inclusion
The original saved project files remain available locally. Four exact inputs are checksum-gated before workbook parsing:

| Input | SHA-256 |
|---|---|
|NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx |0e873d78adaa29db99759b6bb7419aaf9234fd69bb740df47c7b341ae085ddd4 |
|NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv |54820950c4680281e0ff34db20d3125b5b81503839b0a4e50a2cf3c1ea553d6c |
|NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv |8a414740a10765fc44a6862bf9d7d2eb864d575b434ca7684569e993e74fefba |
|NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json |85a745eb7fc6a7e4975a747b5f0965ac3a24ecaac835e36130327655e99645b8 |

Persistent original file IDs and prior recovery/parity evidence are in the [Week13 source audit](WEEK13_SOURCE_AUDIT_20261204.md). No source search or original numerical replay is repeated; no final/outcome is joined. Raw source artifacts stay outside Git. The separate40-game quote board is not used.

Include all690 original All Model Sides rows, five source labels ×138 sides over69 games. Add138 explicit missing-Challenger2 placeholders, one per spread side, because no distinct release has been recovered. The placeholders have no source row, tier, probability or source model EV. They inherit contract coordinates only. There are828 records, not828 independent games.

Include all50 saved quoted games and their100 Shadow vectors, including95 nonpositive-EV sides. Keep19 missing-quote games separate (38 sides per label). Four of these games have null archived provider IDs; distinct derived roster keys preserve physical matchups without accepting the secondary numeric candidates from the [identity audit](WEEK13_IDENTITY_AUDIT_20261206.md). Quote keys and roster keys are explicitly derived, not native bookmaker/provider IDs. No missing probability becomes0.50, a loss or a pass probability.

## Model family, release and cutoffs

| Saved label | Family / identity | Supported three-way sides | Conditional-only | Unsupported |
|---|---|---:|---:|---:|
|Key-aware Shadow v3 |NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119 |100 |0 |38 |
|W8+ Spread Champion v2 |NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 |1 |0 |137 |
|Frozen Continuous v1 |FROZEN-CONTINUOUS-v1-20261023; prior provisional source mapping |1 |0 |137 |
|Shared W8+ ML |EXISTING-W8PLUS-ML-UNCHANGED; shared component |1 |0 |137 |
|Existing OU Research |EXISTING-OU-RESEARCH-UNCHANGED; shared component |0 |1 |138 |
|Challenger2 |No distinct recovered release; null ID |0 |0 |138 |
|Total |69 physical games |103 |1 |725 |

Conditional-only totals are included in unsupported counts; do not add that column to get an extra row. Champion/Continuous estimates remain the saved LSU–Arkansas home side at+14.5; the opposite sides remain unsupported. The ML estimate remains Buffalo–Akron home at+250. Temple–Memphis Under66 retains0.5454545454545454 only as P(win|decisive), with all unconditional win/push/loss fields null. No push distribution is borrowed.

The manifest identifies the November19 frozen V3 release; it is not a Week13 execution receipt. All828 exact quote_as_of_utc, feature_cutoff_utc and score_as_of_utc fields remain null with explicit timing reasons. Original source tiers and scoring-status strings are retained. Every eligibility output is BLOCKED for research-only authorization; this does not replace the original policy status or imply absence of a supported vector.

## Method and comparison baseline
[The adapter](../../../scripts/research/ncaafb_week13_probability_contract.py) is a read-only snapshot projection. It copies source probabilities and validates both sides, vector sums, side/line/price identity, exact feature ID joins and source authorization. It calls no scorer, mathematical freeze definitions, optimizer, fit, settlement or source writer.

Shadow's three-category vectors copy exactly. Supported ML and selected half-point spread scalars become p_push=0 and p_loss=1-p_win; this complement is representation, not a new model. An unqualified integer-line scalar is rejected. The source already explicitly identifies the totals value as conditional; it stays separate.

Six existing exact quote aliases are retained. Six additional exact feature-label aliases are required: App State/Appalachian State; San José State/San Jose State; Hawai'i/Hawaii; Miami/Miami(FL) in the Boston College matchup; UConn/Connecticut; Southern Miss/Southern Mississippi. The code lists full matchup pairs and checks event IDs, rather than using fuzzy name matching. Duplicate model sides, reused provider IDs, incomplete source side/label sets, price conflicts, invalid vectors and unexpected source authorization fail closed.

Comparison baseline is the original saved source row, not market forecasting accuracy. Exact archived probability/tier/status equality is the relevant result. There are no Brier, log-loss, ROI or cash-P&L calculations.

## New event-time serialization findings
Joining rows by immutable matchup/ID reveals timing discrepancies that the earlier probability-math replay did not test:

| Event-time comparison, quoted games | Games | Treatment |
|---|---:|---|
|Workbook Excel serial interpreted as its column-labeled CT time versus explicit quote-board kickoff |50/50 differ by+6 hours |Retain both; resolved start_time_utc=null |
|Feature CSV KickoffUTC versus quote-board kickoff |31/50 differ |Retain raw feature event clock with CONFLICT |
|Feature CSV KickoffUTC versus quote-board kickoff |19/50 agree |AGREES; still not feature-observation timing |
|Missing-board roster games |19 |Retain saved textual CT conversion; not primary-certified kickoff |

For TCU–Texas Tech, workbook serial46353.041666666664 decodes to November27 01:00 as a naive Excel date/time. Interpreted using the header's CT label, that becomes07:00 UTC; the quote board explicitly gives November26 19:00−06:00, or01:00 UTC. Reading the serial as UTC would reconcile this six-hour offset, but the adapter does not silently relabel the source. The same offset occurs across all50 quoted games, affecting600 output records including placeholders.

For LSU–Arkansas, the feature file says November28 05:00 UTC while the quote board says November28 11:45 CT (17:45 UTC). Event-time values cannot establish when SRS/slope inputs were observed. The new fields preserve this conflict separately from feature_cutoff_utc=null. These findings do not invalidate the prior exact probability replay, which used saved event IDs/features/prices, but constrain timestamp-based claims and future chronology joins. An original writer/serialization receipt is needed to resolve the labeled-time ambiguity.

## Quantitative coverage, uncertainty and limitations

| Check | Result |
|---|---:|
|Physical games / unique contract records |69 /828 |
|Quoted games / missing-quote games |50 /19 |
|Shadow vectors copied exactly |100/100 |
|Positive / nonpositive Shadow sides retained |5 /95 |
|Original source rows with tier/status/scalar copied exactly |690/690 |
|Whole-missing-quote records across6 labels |228 |
|Additional missing ML-price sides within saved board |2 |
|Null-provider-ID matchups retained separately |4 |
|Authorized records / new verified prospective games |0 /0 |

For Challenger2, missing-release reason takes precedence, while input_status still retains its38 missing-quote states. Two ML sides lack prices within the board and remain MISSING_MARKET_SIDE_PRICE/UNSCORED. Conditional-only fields are not unconditional probabilities.

SUPPORTED means a representable archived probability, not independent validation, contemporaneous availability or eligibility. This is descriptive deterministic coverage evidence; no confidence interval for predictive performance is appropriate. Same-game opposite sides and duplicated model labels are not independent samples. Source release mapping does not certify new releases or broader model domains.

Historical762 training/142 holdout feature chronology and exact Week13 quote/native provenance/build cutoff evidence remain unresolved after earlier saved-artifact recovery. Zero newly timed games are admitted to OOS/prospective validation. Week12 metrics and uncertainty remain unchanged; this adapter adds no season stability or broad calibrated ML/totals model.

## Decision impact and next step
Complete the fixed Week13 B8 representation subtask while retaining B2/B5/B8 Partial, B6 sizing Pending and B7 promotion Pending. Champion, Challenger, Shadow, tiers, eligibility, sizing and operational betsheet authority remain frozen. No wager, account settlement, actual cash P&L inference or modeldata import/receipt.

Next unblocked task: compare the Week12 and Week13 contract projections on shared model/market support and timing-readiness gates, using physical-game denominators and explicit missing states. Identify the exact common supported populations and unresolved provenance required before any multiweek outcome comparison. Do not pool outcomes or claim prospective validation while the timing gate is open. Original writer/native capture evidence is needed to resolve clocks, not additional same-cohort threshold slicing.

## Reproduction, evidence and validation
With original inputs in SRC and openpyxl installed:
```sh
python3 scripts/research/ncaafb_week13_probability_contract.py --source-dir SRC --out new_week13_contract.json
python3 -m unittest discover -s tests -p 'test_ncaafb_week1*.py'
```

The CLI uses exclusive create. [Aggregate summary](evidence/20261206_week13_contract/summary.json) pins6 per-model CSV evidence files, source hashes and validation counts. CSV blank fields mean null, not zero. The full CLI JSON retains additional row provenance; compact CSV constants are documented in the summary.

Seventeen new unit tests (77 combined Week12/Week13 tests) pass. They cover exact vectors with Pass/nonpositive metadata, unsupported scalar states, conditional totals, missing Challenger2 identity, null-ID physical games, quote absence without borrowing old prices, separate unknown cutoffs, workbook/feature event-clock conflicts, duplicates/incomplete sides, corrupted prices, reversed feature identity, invalid/opposite vectors, source authorization, missing ML prices, no gate expansion and early hash rejection. Four independently altered original inputs fail their checksum gates before projection. Complete output replays are byte-identical; all100 Shadow vectors and690 source metadata/scalar rows compare exactly, all828 IDs are unique, and original source hashes remain unchanged. GitHub documentation/regression/frozen-history checks are inspected after synchronization.
