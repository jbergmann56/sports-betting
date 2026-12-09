# Week13 raw workbook and schedule clock lineage — 2026-12-06

## Objective and hypothesis
Resume PR #26 at `8bd1a51592f518a954953f783213326ffe1a27c7`, after reading VERIFICATION_LEDGER_EVALUATOR.md, current PLAN_B.md and the probability contract. The next chronology task is the source-level explanation of50 workbook six-hour conflicts and31 feature/board clock discrepancies. Do not repeat completed numerical replays, finals verification, ledger integration or broad export searches.

Hypothesis: the workbook discrepancy is a raw numeric date/time versus column-label problem, while feature clocks retain older schedule values. **Result:** all50 quoted workbook serials match the board's UTC numeric instant; interpreting them as the header-labeled CT creates the6-hour offset. All65 feature clocks exactly equal the retained schedule strings. Of31 quoted feature discrepancies,29 are explicitly TBD schedule values and2 remain non-TBD conflicts. This narrows lineage and representation issues; zero quote/feature observation timing gates clear.

## Exact data sources, population and inclusion
Read four retained original project artifacts; their checksum gates run before parsing:
| Original artifact | SHA-256 |
|---|---|
|NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx |0e873d78adaa29db99759b6bb7419aaf9234fd69bb740df47c7b341ae085ddd4 |
|NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv |54820950c4680281e0ff34db20d3125b5b81503839b0a4e50a2cf3c1ea553d6c |
|NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv |8a414740a10765fc44a6862bf9d7d2eb864d575b434ca7684569e993e74fefba |
|GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip |d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf |

The rolling archive's exact member is `NCAAFB_20261117_134423Z_WEEK12_RESEARCH/research_features/schedule_with_archived_finals.csv`, SHA-256 `b2e2cb51870c897894c29ffe2cfe09b63d61a333b472cdf824c361f9228f068d`. The member hash is checked independently after archive verification. Persistent source IDs and original recovery context remain in [Week13 source audit](WEEK13_SOURCE_AUDIT_20261204.md) and [Week12 shared projection](SHARED_COMPONENT_CONTRACT_20261205.md). The files were available as saved artifacts; no Git-only absence conclusion is made.

Include All Model Sides' entire69-matchup/690-row roster, but read only its kickoff, matchup and Event ID cells. Analyze all50 quoted games; use all65 feature/schedule IDs for exact lineage checks. Retain19 roster games without this quote and4 without archived provider IDs/features. The quoted comparison is50 games, not500 repeated model-side clock cells. Read only schedule identity/time/TBD fields for the analysis; no score/outcome, probability, wager or account fields enter the result.

The bounded Nov24 recovery package and source-reproduction archive were inspected only to locate the retained schedule lineage already referenced by the recovery implementation. No original source script, model entry point or feature fitting routine was executed. No broad filename/source search was repeated.

## Model identity, release and cutoffs
This run executes no model. Frozen Shadow remains NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119; Champion V2, provisional Challenger1 mapping and shared ML/totals identifiers remain unchanged. Challenger2 remains unidentified.

Exact Week13 quote_as_of_utc, score_as_of_utc and feature_cutoff_utc remain unknown. The saved board's kickoff and feature CSV's KickoffUTC are event-schedule fields, not observation clocks. Dated filenames, workbook ZIP metadata, cell styles and agreement between derived outputs cannot certify capture-to-feature chronology.

Historical762 training/142 holdout row generation and feature timestamps remain unresolved after earlier saved-source recovery. No raw event-clock interpretation makes those rows independently chronological or turns Week13 into a prospective holdout.

## Method and comparison baseline
[The standard-library audit](../../../scripts/research/ncaafb_week13_clock_lineage.py):
1. verifies four complete-file hashes and the schedule member hash;
2. resolves the All Model Sides worksheet through workbook relationships;
3. reads raw OOXML cell type, value, style index and number-format reference for columnA, retaining exact original row positions and immutable clock-member hashes;
4. groups the10 source rows per physical matchup, requiring identical raw clocks and provider IDs within each group;
5. compares each quoted serial under two explicit hypotheses, UTC versus America/Chicago, without choosing a repaired authoritative kickoff;
6. matches feature KickoffUTC to the retained schedule start_date by exact archived ID/string and classifies quoted differences using the schedule's actual start_time_tbd flag.

The six previously documented exact quote aliases are reused. No fuzzy match or secondary ID candidate is adopted. The comparison baseline is raw source representation and retained schedule metadata, not prediction accuracy. Original workbooks, adapters, probability vectors and earlier evidence remain unchanged.

Microsoft's [NumberingFormat reference](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.spreadsheet.numberingformat?view=openxml-3.0.1) identifies built-in numFmtId0 as General; the [Date1904 property](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.spreadsheet.workbookproperties.date1904?view=openxml-3.0.1) is the workbook's date-system control. The inspected workbook omits workbookPr/date1904; the audit uses the modern-date1900 epoch and rejects an explicit1904 system. This representation review provides no timezone annotation missing from the original numeric cell.

## Quantitative results

### Raw workbook serialization
| Raw inspection | Result |
|---|---:|
|Roster games / model-side rows |69 /690 |
|Quoted-game clock cells |500 numeric cells across50 games |
|Missing-board clock cells |190 text cells across19 games |
|Clock number-format ID |0 for all690 data cells |
|Clock formulas |0 |
|Quoted serial-as-UTC candidate equals board UTC |50/50 |
|Quoted serial interpreted as CT differs by+21600 seconds |50/50 |

All Model Sides is raw `xl/worksheets/sheet3.xml`; its SHA-256 is `d134cc4539d52d92e019f2d0a53142971647a083fadf996745ca2e79cdd702f0`. Workbook and styles member hashes are also in the evidence. Numeric clock cells have type n and default style0; they carry no timezone suffix or date-specific format. The19 missing-board games retain literal CT text instead, so the column mixes representations.

For example, TCU–Texas Tech's raw A22 value46353.041666666664 decodes to naive November27 01:00. Treating that value as UTC matches the board's November26 19:00−06:00 exactly. Treating it as the header's CT time gives November27 07:00 UTC. This explains the arithmetic origin of the six-hour discrepancy. It is consistent with UTC serials under a misleading/mixed header; it does not recover the original writer's timezone conversion or certify a live-source kickoff.

The earlier research projection's unresolved start_time_utc fields remain null. This append-only audit supplies candidate interpretation evidence rather than silently relabeling old records.

### Feature clock versus retained schedule
| Population / classification | Games |
|---|---:|
|Feature KickoffUTC exactly equals archived schedule start_date |65/65 |
|Entire65-game schedule marked TBD / non-TBD |41 /24 |
|Quoted feature time agrees with board |19 |
|Quoted feature differs; schedule explicitly TBD |29 |
|Quoted feature differs; schedule explicitly non-TBD |2 |
|Feature-covered games without quote comparison |15 |

All29 quoted TBD discrepancies have retained schedule clock05:00:00 UTC. Their TBD flags make them placeholder-compatible;05:00 alone is not treated as a verified local kickoff. The19 agreeing quoted games are marked non-TBD. The15 unquoted feature games comprise12 TBD and3 non-TBD records.

Exact65/65 string equality is strong consistency evidence for retention of the older schedule clocks. It does not prove which writer executed or when the Nov25 feature values were observed. In particular, event metadata may remain stale while numerical features are rebuilt by game ID.

### Two non-TBD conflicts remain unresolved
| Game / provider ID | Retained schedule and feature UTC | Saved quote-board UTC | Difference |
|---|---|---|---|
|Air Force @ New Mexico /401864546 |Nov28 21:30 |Nov27 21:30 |Schedule is24 hours later |
|Massachusetts @ Bowling Green /401866475 |Nov28 17:00 |Nov28 20:30 |Schedule is3½ hours earlier |

Both original schedule flags are False, not TBD. Do not silently classify them with the29 placeholders, choose the quote board as verified truth, change the original source or merge different event dates. Independent official schedule evidence is needed to determine whether these represent schedule revisions or a board error.

[Machine-readable evidence](evidence/20261206_week13_clock_lineage/results.json) records all69 matchup groups, source rows, raw cell attributes/values, schedule flags, feature values, board clocks and interpretation deltas, with hashes. It contains no probability, cash or wager records.

## Uncertainty, calibration and limitations
This is deterministic source-lineage evidence, not validated OOS/prospective analysis. It estimates no Brier/log loss, calibration coefficient, probability error, confidence interval, ROI, cash P&L or model superiority. The existing Week12 results and uncertainty are unchanged.

All50 numeric serials are compatible with board UTC, but a file's arithmetic agreement is weaker than an independently reviewed writer/execution receipt. Raw OOXML does not restore the missing timezone intent. Feature/schedule clock equality is not proof of feature observation timing. The29 TBD flags explain a large share of event-clock disagreement; the two non-TBD cases remain genuine unresolved source conflicts.

The audit neither adopts external finals nor verifies future source availability. No raw historical wager/account data is included in committed evidence. No model, feature generator or original source file is modified.

## Decision impact and next task
The planned raw serialization/retained schedule investigation is complete at the available-artifact level. It refines31 feature discrepancies into29 explicit-TBD cases and2 non-TBD conflicts, and explains the50 six-hour offsets as a numeric-value/header interpretation issue. It clears zero native quote-capture, feature-cutoff, historical training chronology or prospective-validation gates. B2/B5/B8 remain Partial; B6 sizing and B7 promotion remain Pending.

Next safe task: verify independent official pregame schedule/game-note evidence for the Air Force–New Mexico and Massachusetts–Bowling Green date/time conflicts, avoiding outcomes/performance scoring. Record exact timezone, source publication and ambiguity; do not equate event scheduling with quote/feature observation timestamps. Keep the broader native capture/feature-execution receipts and four provider-ID crosswalks as separate blockers.

Frozen Champion/Challenger/Shadow releases, tiers, eligibility, sizing, betsheet authority and original probabilities remain unchanged. No wager, cash-P&L inference, modeldata import or receipt is claimed.

## Reproduction and acceptance
With the four pinned original files in SRC:
```sh
python3 scripts/research/ncaafb_week13_clock_lineage.py --source-dir SRC --out new_clock_lineage.json
python3 -m unittest discover -s tests -p 'test_ncaafb_*.py'
```
The CLI uses exclusive create. Ten new tests (99 combined local research tests) pass, covering numeric/text cells, default styles, relative worksheet relationships, formula/incomplete-group rejection, epoch conflicts, known serial/UTC-versus-CT arithmetic, TBD-versus-non-TBD classification, agreement/absent quote states, lineage/naive-time rejection and checksum rejection before parsing. Two complete real-source audits are byte-identical. Four independently altered original inputs reject before parsing; all source hashes remain unchanged. Raw counts reconcile690 cells/69 games,65 exact schedule matches and50 quoted comparisons. GitHub documentation/regression/frozen-history checks are inspected after synchronization.
