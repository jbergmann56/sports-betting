"""Tests for scripts/check_research_paths.py (research branch path guard)."""
import importlib.util
import unittest
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "check_research_paths", Path(__file__).resolve().parents[1] / "scripts" / "check_research_paths.py")
guard = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(guard)


class ResearchPathGuardTest(unittest.TestCase):
    def test_research_branch_research_paths_pass(self):
        paths = {"docs/research/nfl/plan-b.md", "scripts/research/nfl_backtest.py",
                 "docs/research/decisions/2026-12-07-nfl-asof.md"}
        self.assertEqual(guard.violations("research/nfl-plan-b-20261207", paths), [])
        self.assertEqual(guard.violations("codex/nhl-gates", paths), [])

    def test_research_branch_runtime_paths_fail(self):
        paths = {"docs/research/x.md", "gambling/cli.py", "gambling/db/migrations/0011_x.sql",
                 "legacy_models/nfl/core.py", ".github/workflows/verify.yml", "tests/test_x.py",
                 "ROADMAP.md", "pyproject.toml"}
        self.assertEqual(guard.violations("research/nfl-plan-b-20261207", paths), sorted([
            "gambling/cli.py", "gambling/db/migrations/0011_x.sql", "legacy_models/nfl/core.py",
            ".github/workflows/verify.yml", "tests/test_x.py", "ROADMAP.md", "pyproject.toml"]))

    def test_prefix_must_be_a_directory_not_a_name_fragment(self):
        self.assertEqual(guard.violations("codex/x", {"docs/research-notes.md", "scripts/research.py"}),
                         ["docs/research-notes.md", "scripts/research.py"])

    def test_operational_branches_are_not_restricted(self):
        paths = {"gambling/cli.py", "gambling/db/migrations/0011_x.sql"}
        for branch in ("main", "feature/core-x", "sport/nfl", "integration/c1-operational-20261207",
                       "docs/research-application-ownership-20261207", "feature/core-ncaabb-research-plan-a"):
            self.assertEqual(guard.violations(branch, paths), [], branch)

    def test_main_rejects_wrong_arguments(self):
        self.assertEqual(guard.main(["x"]), 2)

    def test_main_skips_non_research_branch_without_git(self):
        self.assertEqual(guard.main(["x", "feature/core-x", "base", "head"]), 0)


if __name__ == "__main__":
    unittest.main()
