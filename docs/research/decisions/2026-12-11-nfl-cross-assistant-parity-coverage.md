# NFL consolidation — cross-assistant reference coverage

2026-12-11 CT, checkpoint 6, PR #73. Research only. Main 37a0b0e2711afef62c0558334eb418408b00a370. No new operational implementation receipt found; the strict seal gate still uses the old predicate.

## Executed reference census

Read expected.json and all four quote CSVs under tests/fixtures/chatgpt_nfl_authority_v1. Parsed every quote row, checked column width, joined selected side by matchup/market/selection, checked duplicate game/market/side keys and finite reference probabilities. Counts are board observations, not independent games.

| Board | NFL week | Games | Quote sides | Champion expected | Challenger expected | Book quote timestamp present | Feature freeze timestamp present |
|---|---:|---:|---:|---:|---:|---:|---:|
| w11 | 11 | 12 | 72 | 36 | 3 | 72 | 0 |
| n17 | 11 | 11 | 66 | 33 | 3 | 0 | 0 |
| n18 | 11 | 13 | 78 | 39 | 3 | 0 | 0 |
| w12 | 12 | 11 | 66 | 33 | 7 | 0 | 66 |
| Total | 2 distinct weeks | 47 | 282 | 141 | 16 | 72 | 66 |

Across these boards: 24 unique game keys, 10 unique challenger game-market keys among the 16 challenger selections; no duplicate side keys within a board, missing champion market keys, unmatched selected sides or invalid reference probabilities. No quote row carries both timestamp fields. A feature-freeze timestamp is not proof of score completion. The reference JSON contains selected side, tier and p only; it cannot certify complete per-side semantic parity. These are real committed reference artifacts, not a fresh run of either scoring system. The prior 157/157 result is historical selected-side comparison evidence and is not withdrawn. It must not be interpreted as 157 independent forecasts, 157 settled bets or full contract parity.

## Compact comparator acceptance gap

gambling/pipeline/nfl_dualrun.py compare() checks expected keys and reports extra challenger keys only; an extra champion key is ignored. ours_from_v1 uses dictionary assignments, so duplicate evaluated rows sharing a projected key overwrite each other. Its abs(p_ref-p_app)>TOL comparison can fail open for NaN (executed scalar counterexample; NaN > 1e-12 is false). Neither failure implies an actual prior replay contained such data.

Acceptance for Claude: reject invalid/missing probability values according to basis, ambiguous/multiple selected rows for a release/game/market, and unexpected keys for both releases. Compare the full key inventory before projecting. Preserve explicit Pass/null states, exact selections and tier labels, 1e-12 compact probability tolerance; use the checkpoint 5 model-only comparator for complete contract parity on independently generated exports. Keep raw original artifacts and prospective chronology separate. Report distinct games and weeks, not independent sample size inferred from repeated boards. Do not add confidence claims from the historical replay coverage.

## Source identities (Git blob SHA-1)
- expected.json b98ea3bed765ace75d1a1a7aef30f1b612ac2ed3
- w11_quotes.csv 3803b78ac49f97a6484b3cda2baa200292407314
- n17_quotes.csv d87779333ebe364925fdbdf7bf8c36f619fa4471
- n18_quotes.csv 03b2976c4e47947c73f0d82d428648a8ce948a5b
- w12_quotes.csv 29485a89fbda4a252857c23d24c80b2184f37558
- gambling/pipeline/nfl_dualrun.py 6f9612ce8c3f29d76c493fcd856cb758fdf0ec96

No production changes, private account data, model fitting or full test-suite run. Consolidation research acceptance is now prepared; do not continue repetitive audits on unchanged inputs. Next gate is a real operational implementation receipt and independently produced model-only live exports with source hashes, followed by private weekly reconciliation and scheduled-run evidence. Independent Plan B research is a separate workstream, not a substitute for this gate.
