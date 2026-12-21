# NHL Plan A — Adjusted Kelly repository recovery gate

**Night:** December 20, 2026 CT  
**Checkpoint:** 06:00 CST, December 21  
**Classification:** repository provenance recovery; no sizing calculation  
**Authority effect:** none

## Objective and hypothesis

Determine whether the original approved NHL Adjusted Kelly solver, approval record, posterior generator or numerical reference output survives in a verified repository branch tree. The hypothesis was that an NHL-specific executable might exist outside the active Plan A branch. The comparison baseline is the December 6 partial recovery: V13 specifies posterior-aware joint slate Kelly, while the later V15 sample-average log-growth optimizer is only an unapproved implementation lead.

## Sources, coverage and exclusions

The input snapshot pins 17 branch names and 40-character heads. It includes the active and archived NHL research branches, NHL implementation/replay/authority branches, NHL research import, the model-transfer baseline and the shared scoring-contract baseline. All 17 recursive tree responses reported complete, not truncated. Paths were selected case-insensitively using `kelly|portfolio|posterior|solver|sizing`.

- Input: `docs/research/results/2026-12-21-nhl-adjusted-kelly-repo-scan-input.json`
- Input SHA-256: `7afc65d9623f9ed9ccc0f7ba2e0cb6a7b53b239c6b52b16249311a75254fd922`
- Branch heads: 17
- Unique token-matched paths: 22
- Current Plan A head at capture: `d559a59a12e55652b5cc4fc986d52f79aea3f170`

No prices, probabilities, outcomes, exposure records, posterior draws, account records or wagers were consumed. Files belonging to NBA, NFL, NCAAFB and parlays were classified but explicitly excluded from NHL method authority.

The frozen runtime boundary was independently read at historical commits `29c491a…` and `09994bc…`: NHL Adjusted Kelly is null with zero authorized stake; a non-null value requires method and certification; shared pricing passes release-supplied Adjusted Kelly through and never computes it.

## Method and quantitative findings

The classifier identifies NHL-specific candidates, distinguishes decisions and field-inventory tests from executable solver/generator evidence, and counts foreign-sport candidates separately.

| Repository scan | Result |
|---|---:|
| Complete recursive trees | 17/17 |
| Unique token-matched paths | 22 |
| NHL-specific paths | 3 |
| Approved executable NHL solver/generator paths | 0 |
| Foreign/other-sport paths | 16 |
| Independently pinned fail-closed runtime files | 5 |

The three NHL paths are the already committed partial-recovery decision, a sizing-field inventory that explicitly does not calculate Kelly, and its regression test. NBA portfolio code and NFL/NCAAFB/parlay artifacts are not evidence of the approved NHL method and were not substituted.

Earlier external evidence is unchanged: V13 specification SHA-256 `20748ba922247eb9328e1fc78f78db6f90dc59dfde467a5ada6e0c8580a09bef`; later V15 reference optimizer SHA-256 `f8104117f94cd4f1305ad46783f0b1fffcc32336daa263a695c7a9cd5717fb10`; V15 acceptance SHA-256 `79733d811c9cbd9e8465e5a228be7b372093f8cd58d0f83767ed0d2bb158ffbf`. The V15 record still leaves posterior calibration and production stake authorization false.

## Uncertainty, limitations and decision

This is a path-level audit of 17 pinned branch heads. It does not prove that a never-committed private artifact, deleted unreachable Git object, external Library file or other private archive does not exist. Poorly named files could evade path-token matching. Those limitations are why the result narrows the recovery location but does not certify nonexistence.

**Decision:** no approved executable NHL solver or posterior generator was recovered from the reviewed Git trees. Continue recovery outside these heads. The original approval record, solver/version, calibrated joint posterior generator, uncertainty calibration, within-/across-game dependence assumptions, approved non-null reference output, verified prices and chronological exposure/drawdown evidence remain missing.

Adjusted Kelly certification or calculation, stake authorization, model/tier promotion, return/drawdown/cash-P&L inference, production changes and daily-betsheet changes remain unsupported.

## Verification

Four focused tests pass and the normalized result exactly matches a clean rerun.

- `scripts/research/nhl_adjusted_kelly_repo_gate_20261221.py`
- `scripts/research/test_nhl_adjusted_kelly_repo_gate_20261221.py`
- `docs/research/results/2026-12-21-nhl-adjusted-kelly-repo-gate.json`
