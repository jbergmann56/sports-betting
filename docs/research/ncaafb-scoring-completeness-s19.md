# S19 — Explicit scorecard null reasons

## Result

Completed the next independent scorecard population fix by carrying missing
value reasons into the complete export and interactive metadata. Numeric values
remain null; no model probability, EV, Kelly value, cash amount, or production
authorization was added.

- Missing EV and Full Kelly reasons pass through from the source row. When
  absent, the renderer uses that row's existing `status_reason` or `status`;
  if neither exists, it records `NOT_SUPPLIED_BY_RELEASE`.
- Missing Adjusted Kelly remains null and receives
  `NOT_SUPPLIED_BY_RELEASE` when the frozen row supplies no reason.
- The interactive table now exposes EV and Kelly reasons in the cell tooltip;
  the complete CSV, JSON, and workbook carry the same reason fields.

## Dec. 5 scorecard rebuild

Rebuilt the presentation from the existing Dec. 5, 10:01 AM CT 50-row workbook
and the captured published SP+ forecasts. Frozen R13 scoring was not rerun.
The SP+ timing status remains `RETROSPECTIVE_UNVERIFIED`.

| Field | Populated | Missing value explanation |
|---|---:|---|
| Internal EV | 10/50 | Existing rows with no EV retain their model row status as the reason |
| Full Kelly | 10/50 | Existing rows with no Full Kelly retain their model row status as the reason |
| Retrospective SP+ ML EV | 10/50 | Forecast/quote timing is unverified |
| Certified SP+ baseline EV | 0/50 | No verified point-in-time benchmark/quote pair |
| Adjusted Kelly | 0/50 | `NOT_SUPPLIED_BY_RELEASE` on all 50 null rows |
| Historical cash P&L by score row | 0/50 | No verified wager-to-score join |

Excel readback verified all 50 model rows and 50/50 Adjusted Kelly null reasons.
The missing EV and Full Kelly reason fields are populated on the 40 rows where
those values are absent. Workbook SHA-256
`e4c77eeadd3c6174145130596f9d687796aa8202f849f29ef9293c103b770b7a`; complete
CSV SHA-256 `6863ef56b22d351057a9d22be7d58b2bce7ec4c9b5d64e5aba45cb7e42c76799`.

## Verification and plan position

- Targeted NCAAFB renderer, interactive display, workbook, and SP+ tests: 42
  passed, zero skipped.
- The last GitHub Actions NCAAFB regression passed on commit
  `f0cf089e323b0a28a88c6f376c88f88db7a7b0b2`. The new null-reason code passed
  the local 42-test run; no workflow run was returned for the later
  API-synchronized commits.
- Formal remediation count remains 18/52 (34.6%) until the new implementation
  items are mapped to the existing 52-task ledger. This is a population and
  missing-reason improvement, not a newly scored board.
- A fresh Dec. 5 runner is still blocked by `Missing nominal week schedule`.
  No matching nominal schedule artifact was recovered from the reviewed
  Sports-Betting or Gambling project files.

The changes are synchronized to draft PR #29 on
`feature/ncaafb-r13-authority`. The PR remains open and unmerged; frozen R13
authority and Plan B separation are unchanged.

