"""Research branch path guard; stdlib only.

Usage: python scripts/check_research_paths.py <branch> <base-sha> <head-sha>

Branches named research/* or codex/* belong to the ChatGPT/Codex research
workstream. They may change only research documents and read-only research
scripts. Runtime code, migrations, frozen evidence, tests, CI and project rules
belong to the operational workstream and change only on operational branches.
See docs/research/JOB_SCOPE_RULES.md and docs/engineering-policy.md.
"""
from __future__ import annotations

import subprocess
import sys

RESEARCH_BRANCH_PREFIXES = ("research/", "codex/")
ALLOWED_PATH_PREFIXES = ("docs/research/", "scripts/research/")


def is_research_branch(branch: str) -> bool:
    return branch.startswith(RESEARCH_BRANCH_PREFIXES)


def violations(branch: str, paths: set[str]) -> list[str]:
    """Paths a research branch may not change; empty for other branches."""
    if not is_research_branch(branch):
        return []
    return sorted(p for p in paths if not p.startswith(ALLOWED_PATH_PREFIXES))


def changed_paths(base: str, head: str) -> set[str]:
    result = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...{head}"],
        check=True, capture_output=True, text=True,
    )
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print("usage: python scripts/check_research_paths.py BRANCH BASE_SHA HEAD_SHA")
        return 2
    branch, base, head = argv[1], argv[2], argv[3]
    if not is_research_branch(branch):
        print(f"Research path guard: not a research branch ({branch}); nothing to check")
        return 0
    try:
        paths = changed_paths(base, head)
    except subprocess.CalledProcessError as exc:
        print(f"Could not compare commits: {exc}")
        return 2
    bad = violations(branch, paths)
    for path in bad:
        print(f"ERROR: research branch may not change {path}")
    if bad:
        print("Research branches may change only " + ", ".join(ALLOWED_PATH_PREFIXES)
              + ". Put proposed application changes in a decision record under "
              "docs/research/decisions/ instead.")
    print(f"Research path guard: {'FAILED' if bad else 'PASSED'} ({len(paths)} changed paths)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
