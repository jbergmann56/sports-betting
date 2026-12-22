# Branch strategy — sports, UI, and shared core

- `main`: only validated integrated code; never use for unfinished scoring research.
- `reorg/v1`: staging branch for the first structural/documentation migration. Do not alter model probability/tier behavior here.
- `sport/nfl`, `sport/ncaafb`, `sport/nba`, `sport/nhl`, `sport/ncaabb`: independent sport workstreams.
- `ui/streamlit`: UI workstream consuming shared model and accounting interfaces, not a divergent implementation of those interfaces.
- `feature/core-<topic>`, `feature/accounting-<topic>`, `feature/parlays-<topic>`: short-lived shared branches.

## Workflow

1. Sync with `main`; scope the change to the relevant sport or shared module.
2. Update tests and sport/bet-sheet specs in the same PR as code changes.
3. Preserve frozen releases and original observations; introduce new release IDs for changed model algorithms.
4. Run `python -m unittest discover -s tests -v`, frozen replay/registry checks when applicable, and targeted sport parity fixtures. Record actual results.
5. Merge only after review and passing checks; update the branch from `main` to avoid long-lived divergence.
6. Delete completed temporary topic branches only after ensuring no unique commits remain. Keep archival branches until provenance is confirmed.

**Important:** Sports modules persist in `main`; sports branches are not five separate applications. A branch cannot independently become production authority without an reviewed merge. Branches must share consistent database and quote contracts.

## Worktree checks

Follow the [temporary worktree policy](engineering-policy.md#temporary-worktrees). Run these checks from the main checkout, substituting the actual path for `<path>`.

1. Record the original path, branch and HEAD with `git worktree list --porcelain`. Check for active jobs, dependent scripts and path references before moving or removing a checkout.
2. Inspect `git -C "<path>" status --porcelain -uall` and `git -C "<path>" ls-files --others --ignored --exclude-standard`. Stop for unexpected files. Verify retained copies of any local databases or evidence by checksum before removal.
3. For removal, fetch `origin/main` and require `git -C "<path>" merge-base --is-ancestor HEAD origin/main` to exit 0. Keep unmerged work. Never force removal.
4. Repeat the worktree listing. A moved checkout must have the same branch, HEAD, working state and local data. For removal, confirm the old path is gone and `git rev-parse refs/heads/<branch>` still returns the recorded commit.

## Initial migration gate

Compare `feature/rolling-sqlite`, `reorg/phase0`, and `main`; preserve all distinct commits, run tests, and review the reorganization PR before promoting to `main`. Create permanent sport/UI branches from the validated integrated baseline. If validation cannot be completed, keep `reorg/v1` as draft and do not mislabel `main` as current.

## Research branches (adopted 2026-12-07)

- `research/<sport>-<topic>-<YYYYMMDD>` and `codex/<topic>` belong to scheduled ChatGPT/Codex research jobs. They change only `docs/research/` and `scripts/research/`, open as draft PRs, and are never merged into runtime code.
- The `research-path-guard` workflow fails any pull request from such a branch that touches other paths. Rules for the jobs: `docs/research/JOB_SCOPE_RULES.md`.
