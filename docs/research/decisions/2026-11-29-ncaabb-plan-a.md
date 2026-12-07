# Plan A - NCAABB model research and calibration

Approved scope: user request on 2026-11-29 to synchronize and proceed.
Repository baseline: sport/ncaabb at bafe69b56cd5a01212dc0afe47bbf932551842cd.
GitHub is the versioned handoff record. Research stays separate from daily betsheet operations.

## Task register

The starting statuses below are supplied by the user, not fresh certifications. Checkpoint findings below supplement them.

| ID | Research task | Starting status |
|---|---|---|
| A1 | Recover missing historical pregame feature snapshots | Partial |
| A2 | Reconstruct November 10 and 15 historical model inputs | Pending |
| A3 | Reproduce historical V4 predictions and structural segments | Pending |
| A4 | Reproduce historical V5 predictions and segments | Pending |
| A5 | Validate reconstructed probability and tier parity | Pending |
| A6 | Certify original season-week calculation | Partial |
| A7 | Certify current-season SRS reconstruction | Pending |
| A8 | Certify 28-day SRS slopes | Pending |
| A9 | Validate week-8 feature transition | Initial regression passed |
| A10 | Research model segment profitability and stability | Pending |
| A11 | Evaluate model probability calibration | Pending |
| A12 | Evaluate V5 challenger performance against V4 | Ongoing |
| A13 | Continue V5.1 research | Ongoing |
| A14 | Evaluate Kelly adjustment methodology | Pending |
| A15 | Validate model performance against T-Rank baseline | Partial |
| A16 | Evaluate potential model promotions | Pending |
| A17 | Publish certified model artifacts and regression tests to GitHub | Partial |

## First evidence checkpoint - 2026-11-29

A1/A2: inspected the original rolling ZIP read-only with PowerShell/.NET and SHA256.
Three November 10 capture batches contain embedded pregame board rows in events.raw_board_json:
- `canonical_batches/NCAABB_20261110_181149Z_UPDATE_CANONICAL_IMPORT.json`
- `NCAABB_20261110_142104Z_UPDATE_CANONICAL_IMPORT.json`
- `NCAABB_20261110_132610Z_UPDATE_CANONICAL_IMPORT.json`

Each batch contains 56 event rows, 336 quote rows and 657 saved score observations: 331 V4 and 326 V5.
These are three capture cohorts, not 168 distinct physical games. Preserve their separate quote times and IDs.
Pregame inputs can be recovered from embedded JSON even though the original CSV bytes are not separate ZIP members.
Serialization of these rows does not reproduce the original CSV checksum.
The archive SHA256 and counts are pinned in tests/fixtures/research/ncaabb_plan_a_checkpoint.json.

Both teams' prior SRS are populated on all 56 rows in each cohort. Both 28-day slope fields are empty on all rows.
All rows carry season_week=2 with source: "Second competition week inferred from Nov2 season opening; original source WEEK unavailable".
Thus A6 remains partial, and A8 remains pending. The archive's "Ready" input label is historical evidence, not independent certification.
No November 15 named batch was found in this ZIP; this does not establish absence from other archives or the model-input store. The wider local ZIP inventory was also checked for names containing `20261115`, `2026-11-15`, `NCAABB_*15`, or `nov15`. The only matching member was `espn_20261115.json` inside four copies of the later November 26 private transfer package. It is an ESPN schedule/result snapshot, not a pregame V4/V5 feature snapshot, and remains an unsuitable substitute.
Full feature timing, all mandatory fields, game-ID mapping and historical predictions have not yet been certified.
A2 has begun for November 10; November 15 remains unresolved. A3-A5 parity is NOT_RUN for these recovered cohorts.

## A3/A5 replay checkpoint - 2026-12-04

The first November 10 cohort was replayed in memory through the unchanged
legacy V4 scorer using the SHA-pinned production-candidate artifact. An
initial diagnostic omitted the required pregame moneyline no-vig anchor and
reported a false parity failure; that attempt is retained as an audit trail.
After restoring the complete preprocessing, all 168 event/market/selected-side
keys matched saved V4 observations, maximum absolute probability difference was
1.1e-16, mean absolute difference was 1.2e-17, and tier differences were 0.
The corrected diagnostic is documented in
`docs/research/implementations/2026-12-04-ncaabb-v4-replay-correction.md`.
This passes exact V4 probability/tier parity for the named cohort only. It does
not certify November 15, V5, feature timing generally, profitability,
calibration, Kelly, or production promotion.

## A4/A5 V5 replay checkpoint - 2026-12-04

The first November 10 cohort was replayed through the frozen V5 shadow
wrapper using the corrected exact V4 output as its authoritative anchor. The
326 saved `NCAABB_V5_PROSPECTIVE_SHADOW` selected-side rows matched with
maximum absolute probability difference 1.1e-16, mean absolute difference
1.5e-17, 326/326 probabilities exact within 1e-12, 326/326 tiers matched and
326/326 structural segment IDs matched. The checkpoint is documented in
`docs/research/implementations/2026-12-04-ncaabb-nov10-v5-replay.md`.
This certifies only the named cohort and frozen shadow parameters. It does not
certify November 15, other cohorts, profitability, calibration or V5 Adjusted
Kelly; V5 remains a challenger/research shadow.

## All three November 10 cohorts - 2026-12-04

The corrected preprocessing and frozen artifacts were applied to all three
November 10 capture cohorts. Each cohort had 56 events and 168/168 selected-
side V4 keys matched within 1.1e-16 maximum absolute probability difference
(mean 1.2e-17). Each cohort had 326/326 saved V5 rows with maximum probability
difference 1.1e-16, exact tier matches and exact structural segment-ID matches.
The extension is documented in
`docs/research/implementations/2026-12-04-ncaabb-nov10-all-cohorts-replay.md`.
The 163 additional saved V4 rows per cohort are opposite/non-selected keys and
are not silently treated as certified. November 15, general feature timing,
profitability, calibration, Adjusted Kelly and production promotion remain
open.

## Avoid stale baseline assumptions

sport/ncaabb is ahead of main and the local checkout.
Its sport specification records a November 1 frozen V4 replay (35 saved scored rows / 76 sheet rows), not November 10/15 parity.
Its November 28 final-acceptance document records recovered V5 parameters and research replay in a private transfer.
Do not declare those parameters globally missing just because they are absent from the old legacy folder.
That document also preserves unverified original quote timing and unavailable V5 Adjusted Kelly.
The private transfer hash is 2759964410cbc9ae10556b03e949bd3890a52a22dbd9369dd1fba1fc472a6931.
No new source-package verification or full scorer execution was performed in this checkpoint.

A9 source inspection: legacy V4 uses prior ratings below week 8, current ratings from week 8 onward, and a separate postseason regime above 90.
The archived boundary script checks 0, 7, 8, 90, 91, but requires external historical inputs.
It was inspected, not executed here. This does not certify the calendar-to-week calculation (A6), SRS algorithm (A7), or slopes (A8).

## Next research sequence and acceptance

1. Recover November 10 embedded board rows into a separate, hash-pinned research snapshot. Preserve originals and capture boundaries; exclude outcome columns from scorer inputs.
2. Check every required feature, rating/result cutoff, quote time, team/event identity and game_id mapping. Missing or uncertain values stay explicit.
3. Locate November 15 source snapshots in the model-input store or private transfer archives; match source hashes before use.
4. Run frozen V4 and V5 with their exact dependencies and parameters; pair outputs by cohort/event/market/side with the saved source-row records.
5. Report probability, push, tier, structural segment, EV and Full/Adjusted Kelly differences, including unmatched and blocked rows. Do not redefine tolerance after viewing deviations.
6. Certify A6-A9 independently before generalizing; then run A10-A15 on named fixed chronological cohorts.
7. A16 is a recommendation and explicit authorization gate, not automatic promotion. A17 publishes only validated, versioned artifacts.

## Deliverables and operational boundary

- Certified model releases and feature engines.
- Recovered historical segment classifications.
- Calibration and backtesting results.
- Segment performance assessments.
- Proposed model eligibility and sizing policies.
- Versioned model artifacts, fixtures and documentation.

None of these tasks blocks daily betsheet generation. Operational sheets use verified, authorized releases;
unavailable calculations remain UNSCORED/BLOCKED. Research improvements enter operations only after certification and recorded authorization.
Actual P&L means reconciled Bovada cash winnings/losses, never hypothetical quote results or betting units.
Keep research performance separate. Do not publish raw account fields found inside historical source rows.
No model was refit, promoted or re-tiered. No historical evidence or application scorer changed.

## Verification and synchronization

Read-only PowerShell/.NET archive inspection and Get-FileHash completed successfully.
Python execution is unavailable locally through the WindowsApps alias.
The new regression checks validate archived cohort counts, model attribution, inferred-week provenance and missing slopes;
they do not certify forecast parity. GitHub Actions runs the unit suite, targeted recovery checks and frozen audit for this research PR.
Record actual CI results in the PR. Merge requires review; branch publication is not promotion.

## Reporting and evidence checkpoint — 2026-12-07

At every Sports-Betting model research run, including blocked and unchanged runs, report substantive analysis directly: objective/hypothesis; exact source artifacts, dates, population, sample sizes, coverage and inclusion/exclusion; model/release and feature/quote cutoffs; method, assumptions and baseline; supported numeric comparisons and interpretation; uncertainty and missing evidence; evidence class (descriptive, retrospective, out-of-sample, prospective or actual cash); changes, tests and links; full plan status, blockers and next task. Mark unavailable metrics explicitly. Preserve private wagering/account data and frozen authorization. This reporting standard applies to modeling, calibration, attribution, validation, segments, tiers and portfolio/Kelly research.

A6 is the next independent safe research gate after the named November 10 replay. The archived 56-event cohort reports season_week=2 for every event but says the value was inferred from a November 2 opening; the original WEEK source is absent. Three cohorts repeat that same population rather than providing 168 independent games. The boundary inspection of weeks 0, 7, 8, 90 and 91 is code inspection, not an executed chronology certification. Thus observed week agreement is 56/56 per cohort, but independent original-week comparison coverage is 0/56. No week-8 transition, current-season SRS or 28-day slope can be certified from these rows. November 15 pregame features remain unlocated; the ESPN schedule/result snapshot is excluded. Next safe task: acquire the original week source and dated feature snapshots, hash them, then compare event-level week assignment and feature cutoffs without changing frozen outputs.
