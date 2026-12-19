# NCAABB independent chronology gate — 2026-12-14

**Status:** research blocker and handoff; no release or wagering change.

## Objective and hypothesis

Determine whether the next validation cohort can be declared independent of the inspected November 8–10, 2026 V4/V5 moneyline cohort. The hypothesis is that a later archived pregame batch contains original saved predictions, build-time feature cutoffs, source-week provenance, and native bookmaker quote timing sufficient for a prospective chronology audit before outcomes are used.

## Evidence inspected

- Current `main` at `56f331ba9cfe32a5d6b62df8930c87606850c64f`; draft PR #78 research head at `6a0347b87683020f23dd7ad7c20b1135e35d3821` when inspected. PR #40 is historical evidence only.
- `docs/research/decisions/2026-11-29-ncaabb-plan-a.md` on main: November 10 original `WEEK` is unavailable; 56/56 saved event rows report inferred `season_week=2`, while independent original-week comparison coverage is 0/56. November 15 pregame feature snapshots remain unlocated. The `espn_20261115.json` member previously identified in the later transfer package is a schedule/result snapshot and is excluded.
- `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` (SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`): member-name inventory searched case-insensitively for `20261115`, `2026-11-15`, `nov15`, `SRS`, and `feature`. It returned only `NFL_20261110_072712CST/scoring/team_features.csv`, which is not NCAABB evidence. This is a filename inventory check, not proof that no other archive or external source holds the required records.
- PR #78's `docs/research/implementations/2026-12-14-ncaabb-ml94-paired-diagnostic.md`: 94 distinct November 8–10 games, 17 away wins, V4/V5 paired retrospective Brier 0.114996/0.115504. Its saved quote chronology does not establish original feature-build cutoffs or the full raw bookmaker response chain.

## Decision and next safe task

No distinct cohort passes the evidence gate in the artifacts inspected here. Do not add later outcomes to the 94-game comparison or call a new calculation out-of-sample. Required handoff: identify an original pregame batch after November 10 with its frozen V4/V5 release IDs; immutable prediction records; team/event mapping; original source `WEEK`; dated source ratings and 28-day slope inputs; feature build and quote-native capture timestamps; raw quote response or verifiable digest; scheduled tip; and later results in a separate grading join. Hash each source, freeze inclusion/exclusion before reading results, then audit chronology per event. If the original sources cannot be recovered, keep A2/A6–A9 and A11–A12 uncertified and advance independent SRS algorithm specification using dated source definitions rather than reconstructed outcome rows.

The inspected evidence is descriptive and previously retrospective. New calibration, log loss, ROI, EV, Kelly, segment return, out-of-sample, prospective, and actual cash metrics are unavailable in this gate. Frozen `NCAABB_V4_THROUGH2025` champion and `NCAABB_V5_PROSPECTIVE_SHADOW` challenger roles remain unchanged. No account or wager data are included.
