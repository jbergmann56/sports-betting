"""Offline contract tests for the pinned R13 bridge. No private archive required."""
import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from gambling.betsheets.ncaafb import r13_bridge as b, build_research_sheet


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.archive = self.root / "runtime.zip"

    def make_archive(self, members=None, manifest=None):
        members = {"tools/daily.py": b"# test runtime\n"} if members is None else members
        if manifest is None:
            manifest = "".join(f"{b.sha(data)}  {name}\n" for name, data in members.items())
        with zipfile.ZipFile(self.archive, "w") as z:
            for name, data in members.items():
                entry = zipfile.ZipInfo("test-member")
                entry.filename = name  # Preserve literal ZIP names on Windows.
                z.writestr(entry, data)
            z.writestr(b.MANIFEST, manifest)
        return patch.multiple(b, ARCHIVE_SHA=b.sha(self.archive.read_bytes()),
                              MEMBER_COUNT=len(members) + 1)

    def options(self):
        return dict(day="2026-11-28", week=13, board=self.root / "board.csv",
                    schedule=self.root / "schedule.csv", cutoff="2026-11-24T00:00:00Z",
                    observed="2026-11-27T03:50:00Z", output=self.root / "out",
                    retrospective=True)

    def test_valid_archive(self):
        with self.make_archive():
            self.assertIn("tools/daily.py", b.verified_members(self.archive))

    def test_outer_checksum_rejected(self):
        self.make_archive()
        with self.assertRaisesRegex(ValueError, "archive checksum"):
            b.verified_members(self.archive)

    def test_member_checksum_rejected(self):
        with self.make_archive(manifest="0"*64 + "  tools/daily.py\n"):
            with self.assertRaisesRegex(ValueError, "member checksum"):
                b.verified_members(self.archive)

    def test_unlisted_member_rejected(self):
        with self.make_archive(manifest=""):
            with self.assertRaisesRegex(ValueError, "coverage"):
                b.verified_members(self.archive)

    def test_unsafe_paths_rejected(self):
        for name in ("../escape", "/absolute", "a\\b", "a/../escape"):
            with self.subTest(name=name), self.make_archive({name: b"x"}):
                with self.assertRaisesRegex(ValueError, "Unsafe"):
                    b.verified_members(self.archive)

    def test_existing_output_rejected(self):
        opts = self.options()
        opts["output"].mkdir()
        with self.make_archive(), self.assertRaises(FileExistsError):
            b.run(self.archive, **opts)

    def test_excel_requires_private_evidence(self):
        with self.make_archive(), self.assertRaisesRegex(ValueError, "private cash evidence"):
            b.run(self.archive, **self.options(), xlsx=True)

    def test_authority_and_argument_forwarding(self):
        opts = self.options()
        opts["aliases"] = self.root / "aliases.csv"
        def fake_run(cmd, cwd, check):
            self.assertTrue(check)
            self.assertTrue((Path(cwd) / "tools/daily.py").is_file())
            self.assertIn("--retrospective", cmd)
            self.assertEqual(cmd[cmd.index("--aliases")+1], str(opts["aliases"].resolve()))
            opts["output"].mkdir()
            (opts["output"] / "run_receipt.json").write_text(json.dumps(
                {"production": "NO", "status": "COMPLETE_RESEARCH_ONLY"}))
        with self.make_archive(), patch.object(b.subprocess, "run", side_effect=fake_run):
            self.assertEqual(build_research_sheet(self.archive, **opts)["production"], "NO")

    def test_unexpected_authority_rejected(self):
        opts = self.options()
        def fake_run(*args, **kwargs):
            opts["output"].mkdir()
            (opts["output"] / "run_receipt.json").write_text(json.dumps(
                {"production": "YES", "status": "COMPLETE_RESEARCH_ONLY"}))
        with self.make_archive(), patch.object(b.subprocess, "run", side_effect=fake_run):
            with self.assertRaisesRegex(ValueError, "authority"):
                b.run(self.archive, **opts)


if __name__ == "__main__":
    unittest.main()
