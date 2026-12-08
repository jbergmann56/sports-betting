# Week13 official pregame schedule corroboration — 2026-12-06

## Objective and hypothesis
Continue draft PR #26 at `cf026900e20f22d7cbf96243bb1a1611e38d5495` after reading VERIFICATION_LEDGER_EVALUATOR.md, the latest PLAN_B.md and PROBABILITY_OUTPUT_CONTRACT.md. The next incomplete source task is the two non-TBD date/time conflicts identified by the raw clock audit.

Hypothesis: independent official pregame sources may corroborate either the retained feature/schedule clock or the saved board's scheduled kickoff. **Result:** school-dated pregame sources corroborate the saved board in both targeted cases. Air Force's source explicitly labels Mountain time; the Bowling Green/UMass HTML texts state local3:30PM, with Eastern conversion separately identified as geographic inference. No quote-capture, feature-observation or scoring-time receipt is recovered.

## Exact sources, population and inclusion/exclusion
Include **all2** records classified NON_TBD_SCHEDULE_CONFLICT_UNRESOLVED in the [prior raw clock evidence](evidence/20261206_week13_clock_lineage/results.json), SHA-256 `412e45db9341e699f42087fb3ad225af78f76fb8a3ab076d3af49eb4cfb13603`. The targets are archived IDs401864546 and401866475, two physical games with20 original model-side rows. No outcome or EV selection is used.

Retain the exact archived schedule/feature values, saved board clock, source-row positions and original flags from that committed evidence. Original workbook, feature CSV, quote board and rolling-archive hashes remain documented by [the clock audit](WEEK13_CLOCK_LINEAGE_20261206.md); no source recovery or full replay is repeated. The original saved artifacts remain available, rather than being declared missing after a Git search.

Read the following official pregame article bodies and, for Air Force, visually inspect page1 of the official game-notes PDF. Ignore current scoreboards, next-event widgets, final recaps and outcome search snippets. No outcome, settlement or actual kickoff is adopted.

| Publisher / source | Displayed source date | What it supports |
|---|---|---|
|[Air Force pregame preview](https://goairforcefalcons.com/news/2026/11/23/football-game-12-air-force-at-new-mexico) |Nov23,2026;10:40AM with publication timezone unstated |Air Force at New Mexico on Friday Nov27,2:30PM MT |
|[Air Force game-notes PDF, page1](https://goairforcefalcons.com/documents/download/2026/11/23/12._Air_Force_Game_Notes_at_New_Mexico.pdf) |Nov23 URL directory; no authenticated issuance timestamp |Visually corroborates the same scheduled date/time and explicit MT label |
|[Bowling Green kickoff-adjustment announcement](https://bgsufalcons.com/news/2026/11/16/bgsu-umass-football-moved-back-to-3-30-pm-kickoff-time) |Nov16,2026; no intraday timestamp |School announces adjusted Nov28 kickoff at3:30PM |
|[Bowling Green pregame preview](https://bgsufalcons.com/news/2026/11/23/football-bowling-green-to-conclude-regular-season-with-senior-day-festivities-saturday) |Nov23,2026 |Same UMass matchup/date/local wall time at Doyt Perry Stadium |
|[UMass pregame preview](https://umassathletics.com/news/2026/11/23/football-heads-back-to-bowling-green-for-the-first-time-since-2015-on-saturday) |Nov23,2026 |Visiting school independently corroborates the November28,3:30PM schedule in Bowling Green,Ohio |

These are official publisher pages observed on December6,2026, with school-displayed pregame dates. They are not preserved pregame web captures or authenticated revision histories, and do not establish when the research system read those pages. The Air Force PDF corroborates its own school's preview; it is not a second independent publisher. The BGSU and UMass previews are different school publishers.

BGSU/UMass game-notes links opened as viewer shells; alternate download paths were inaccessible through the reader. No explicit ET label is certified from those PDFs. Readable official HTML bodies supply the local wall-time evidence. This is a precise format/access limit, not a claim that the underlying sources are globally unavailable.

## Model family, release and timing boundaries
No model is executed. Frozen Shadow remains NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119; original ChampionV2, provisional Challenger1 and shared ML/totals identities remain unchanged. Missing Challenger2 identity is not filled.

The new official_scheduled_utc fields belong only to this appended source-review supplement. Original probabilities, raw clocks, previous unresolved start_time_utc fields, tiers and authorization are not rewritten. Exact quote_as_of_utc, feature observation cutoff and model scoring times remain null for these Week13 records. A published football schedule is event metadata, not a bookmaker or feature execution receipt.

Historical762 training/142 holdout feature timestamps and generation, the exact Nov25 feature execution/normalization provenance, native quote capture and the four separate missing provider-ID crosswalks remain open. This review does not recertify any of those gates.

## Method and comparison baseline
Compare the fixed two-game source conflicts against dated official pregame schedule announcements and previews, preserving exact date, matchup, venue, source labels and timezone basis. No fuzzy team matching, external final scoring or price substitution is used.

For Air Force–New Mexico, convert explicit2:30PM MT on November27 to America/Denver standard time (UTC−07), giving21:30 UTC. For UMass–Bowling Green, convert the schools' local3:30PM on November28 using Bowling Green,Ohio's America/New_York zone (UTC−05), giving20:30 UTC. The latter zone is an explicit analyst inference from venue geography, not an ET label quoted from the reviewed HTML.

The baseline is the immutable older schedule/feature start_date versus the saved board's offset-bearing kickoff. Report which clock agrees with the official pregame event schedule, without inferring actual kick or document access at the original forecast time.

## Quantitative results

| Game / archived ID | Retained schedule and feature UTC | Saved board UTC | Official-source scheduled UTC | Review result |
|---|---|---|---|---|
|Air Force @ New Mexico /401864546 |Nov28 21:30 |Nov27 21:30 |Nov27 21:30; explicit MT basis |Board corroborated; retained schedule is24 hours later |
|Massachusetts @ Bowling Green /401866475 |Nov28 17:00 |Nov28 20:30 |Nov28 20:30; local Eastern conversion inferred |Board corroborated; retained schedule is3½ hours earlier |

Both older start_time_tbd flags were False, so that flag alone is insufficient evidence of current event-time accuracy. BGSU's November16 announcement documents a kickoff adjustment; this independently explains why a retained earlier wall time could be stale. For Air Force, the official November23 preview establishes the Friday schedule, but the original schedule's revision path is not recovered. Do not claim a specific date-change announcement was found.

The rolling member's date-bearing Nov17 prefix is not proof that every scheduled start had incorporated announcements dated before then. This is a metadata-freshness limitation, not proof of feature leakage or an outcome error.

| Acceptance / decision measure | Count |
|---|---:|
|Fixed target physical games / original model-side rows referenced |2 /20 |
|Official pregame schedule corroborations supporting saved board |2 |
|Cases with explicit timezone label / geographic timezone inference |1 /1 |
|Original source/projection rows changed |0 |
|New quote-capture / feature-observation / scoring-time receipts |0 /0 /0 |
|New independently timed prospective games |0 |

[Machine-readable review](evidence/20261206_week13_official_schedule/review.json) records sources, publication limits, original values, supplemental scheduled instants, UTC deltas, access limits and separate null observation clocks. No raw article text, outcomes or account records are included.

## Uncertainty, calibration and limitations
This is descriptive independent event-schedule corroboration, not model validation. The population is the two preselected conflicts, not all50 quoted or69 roster games. No broader scheduled-time certification follows. No Brier/log loss, calibration coefficient, uncertainty interval, ROI or actual cash P&L is estimated.

Source publication dates are publisher-declared and pages can be edited after posting. No authenticated pregame copy or writer execution receipt is recovered. The school pages support the stated pregame schedule, not an exact actual-start time. UMass/BGSU timezone conversion retains its explicit geographic inference. No scheduled kickoff can establish when a quote, SRS rating or slope input was observed.

The29 separately flagged TBD feature timestamps and50 numeric workbook/header issues remain classified in the prior audit. This supplement narrows the two non-TBD conflicts, without silently repairing earlier records or making their probability vectors prospective. Existing Week12 outcome metrics and intervals remain unchanged.

## Decision impact and next step
Complete the targeted official-schedule source check. B2/B5/B8 remain Partial; B6 sizing and B7 promotion Pending. Frozen Champion/Challenger/Shadow, original tiers, eligibility, sizing and operational betsheet authority remain intact. No wager, model modification, cash-P&L inference or modeldata import/receipt.

Next safe feature-lineage task: compare all65 Nov25 feature values and stored normalization against the exact original Nov24 recovery-package feature outputs, matching archived IDs and source hashes. Identify copied versus different fields and unsupported execution/cutoff claims without refitting, adopting source outcomes, or rerunning a scorer. The previous Week13 mathematical replay checked50 quoted slopes against saved probabilities; it did not establish all65 Nov24-to-Nov25 value lineage or execution timing. Any numerical equality remains weaker than an independent feature observation receipt.

## Verification and synchronization
Documentation/evidence changes only; no new scorer/adapter implementation and no repeated model replay. Review checks require exactly the two prior target IDs, matching preserved prior clocks, both converted schedule instants equal to the saved board, signed old-clock differences+86400/−12600 seconds, separate unknown observation clocks and zero authorization. Published evidence is compared to the reviewed supplement. GitHub documentation/regression/frozen-history checks are inspected after synchronization.
