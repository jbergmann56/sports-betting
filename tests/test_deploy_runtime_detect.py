"""deploy_runtime_main.ps1: a task with no working folder whose program runs from a scheduled worktree is moved from
that worktree (12/24: NBA morning runs <WorktreeRoot>\\runtime-main-20261224\\scripts\\morning_nba.bat with no working
folder, so the script looked for it in the main checkout and a redeploy stopped). PowerShell is not available in CI;
this mirrors the script's detection and checks that the script keeps it."""
import re
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "deploy_runtime_main.ps1"
ROOT = r"C:\Github\.worktrees\Sports-Betting"
REPO = r"C:\Github\Sports-Betting"


def base(execute, wd, checkouts):
    m = re.match("^" + re.escape(ROOT.rstrip("\\") + "\\") + r'[^\\"]+', execute, re.I)
    if wd and wd in checkouts:
        return wd.rstrip("\\")
    if m and m.group(0) in checkouts:
        return m.group(0)
    return REPO


class Detect(unittest.TestCase):
    def test_script_keeps_the_worktree_fallback(self):
        text = SCRIPT.read_text(encoding="utf-8-sig")
        self.assertIn("$inWorktree = [regex]::Match(", text)
        self.assertIn("elseif ($inWorktree.Success -and (Test-Path (Join-Path $inWorktree.Value '.git')))", text)

    def test_cases(self):
        wt = ROOT + r"\runtime-main-20261224"
        self.assertEqual(base(wt + r"\scripts\morning_nba.bat", "", {wt}), wt)            # no working folder
        self.assertEqual(base(wt + r"\scripts\intraday_nba.bat", wt, {wt}), wt)          # working folder
        self.assertEqual(base(REPO + r"\scripts\morning_nba.bat", "", {wt}), REPO)       # main checkout
        self.assertEqual(base(ROOT + r"\gone\scripts\x.bat", "", {wt}), REPO)            # not a checkout


if __name__ == "__main__":
    unittest.main()
