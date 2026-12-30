"""Scheduled PowerShell entry points must not let native stderr stop them (2026-12-29 NCAAFB failure).

Windows PowerShell 5.1 turns a native command's stderr line into a terminating error when
``$ErrorActionPreference = 'Stop'`` and the stream is redirected with ``*>>`` or ``2>>``/``2>&1`` inside PowerShell.
The disk-space preflight prints its LOW warning on stderr, so ``morning_ncaafb.ps1`` ended right after its
``results fetch`` line. Scheduled scripts let ``cmd.exe`` do the redirect instead.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEDULED = ["scripts/morning_ncaafb.ps1"]          # .ps1 files a scheduled task runs directly
PYTHON_IN_PS = re.compile(r"^\s*&\s*\$python\b.*(\*>>|2>>|2>&1)", re.M)


class ScheduledPowerShell(unittest.TestCase):
    def test_native_python_steps_are_redirected_by_cmd(self):
        for rel in SCHEDULED:
            text = (ROOT / rel).read_text(encoding="utf-8-sig")
            self.assertIn("ErrorActionPreference = 'Stop'", text)
            self.assertEqual(PYTHON_IN_PS.findall(text), [], f"{rel} redirects native python stderr in PowerShell")
            for step in ("results fetch", "ncaafb-refresh", "ingest --all"):
                line = next(l for l in text.splitlines() if step in l and "gambling" in l and not l.lstrip().startswith(("#", '"')))
                self.assertTrue(line.lstrip().startswith("cmd.exe /d /c"), f"{rel}: '{step}' not run through cmd.exe")


if __name__ == "__main__":
    unittest.main()
