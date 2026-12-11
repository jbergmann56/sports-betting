# Decision: register NHL V11 as a challenger release

- **Status:** APPROVED 2026-12-10 by Berg (Jeremy Bergmann), in chat: "yes, but release V11 as a challenger model", in answer to a proposal to register V11 as a research release with no scoring or wagering authority.
- **Registry:** migration `0015_nhl_v11_challenger.sql`.
- **Code:** `gambling/modeldata/nhl_runs.py` (pins NHL run folders against this release).
- **Tests:** `tests/test_nhl_run_pins.py`.

## Decision

1. **New release `NHL_V11_BETSHEET_AUTHORITY_20261128`.** Role CHALLENGER, `scoring_authority = 0`, `wagering_authorized = 0`, effective 2026-12-10 23:59 UTC. Markets: Moneyline, Spread, Total. Grand Salami has no release and stays BLOCKED.
2. **Nothing else changes.** No existing release, tier or status row is touched. The Day-0 releases keep their roles. A challenger does not become a production bet because of EV.
3. **Identity only.** The release row records the pinned archive and manifest hashes; no artifact rows (sizes are not public). Artifact status is PARTIAL.
4. **Runs.** ChatGPT-produced archived runs (Nov 23, Nov 28, Dec 3-5) are pinned as `RESEARCH` runs against this release, with account files excluded by name.
