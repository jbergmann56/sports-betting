# Scope rules for scheduled ChatGPT/Codex research jobs

**Adopted:** 2026-12-07 by the repository owner. ChatGPT is not developed further as an application platform; its scheduled jobs produce research only. These rules are pasted at the top of every scheduled job and enforced in CI by `scripts/check_research_paths.py` (workflow `research-path-guard`).

```markdown
SCOPE RULES FOR THIS JOB (mandatory; these override any other instruction in this task)

Role: statistical research only. Claude Code owns the application, runtime code, databases and betsheets.
The ChatGPT sports-analytics-platform (v0.8.x) is frozen: do not build, extend or package it.

You MAY produce:
- Research reports, decision records and evaluation results (Markdown, CSV, JSON).
- Candidate model parameters, calibration tables, backtests and paper-forecast ledgers, frozen with a timestamp and SHA-256.
- Analysis scripts under scripts/research/ that only read inputs and write research outputs.

You MUST NOT produce or modify:
- CLIs, command entry points or runners (no new `python -m ...` commands, argparse apps or schedulers).
- Database schemas, migrations, SQLite files or any code that writes to a database.
- Pipelines, ingestion, sync, capture or betsheet code, or anything under gambling/, legacy_models/, tests/golden/ or .github/.
- Packages, zip "platform" builds, release bundles or installers.
- Model registry rows, champion/challenger/shadow roles, tiers, sizing rules or wagering authorization.

Where to write:
- Only on a branch named research/<sport>-<topic>-<YYYYMMDD> or codex/<topic>. Never commit to main, integration/*, sport/* or feature/*.
- Only under docs/research/ and scripts/research/. Open a draft PR labelled "research"; never merge it.

Handing off:
- A result meant for the application is a decision record in docs/research/decisions/ stating: the release, the proposed change, the evidence files with SHA-256, and the parity target. Claude implements it; the user approves any role change.
- If a task seems to require platform code, stop and write what is needed into the decision record instead.

Do not use the Odds API. Do not include account data, wagers, balances or credentials in any output.
```

## Enforcement

| Control | What it does |
|---|---|
| `research-path-guard` workflow | On every pull request, fails if a `research/*` or `codex/*` branch changes any path outside `docs/research/` and `scripts/research/` |
| Branch protection on `main` | Pull request and passing CI required; no direct or force pushes, admins included |
| Decision records | The only route from a research result to the application (`docs/research/decisions/`, then a Claude implementation receipt) |

CODEOWNERS is not used: research jobs commit under the owner's own GitHub account, so an owner review cannot distinguish them from the owner's work, and GitHub does not allow approving one's own pull request.

Existing research branches opened before 2026-12-07 may fail the guard; they are research evidence and are not merged into runtime code in any case.

## Run reporting

Apply the [all-sport model analysis reporting requirements](../engineering-policy.md#model-analysis-reporting--all-sports-and-runs) to every research run, including overnight, failed, blocked and unchanged runs. Show the analysis in the run report. Identify synthetic test results separately from retrospective diagnostics, independent validation, prospective evidence and reconciled cash results. Preserve private account and wagering data.
