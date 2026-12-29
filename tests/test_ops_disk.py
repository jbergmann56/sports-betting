"""Disk-capacity preflight (2026-12-28): block before writing, warn below the headroom target."""
import io
import json
import os
import tempfile
import unittest
from collections import namedtuple
from pathlib import Path
from unittest import mock

from gambling.ops import disk

Usage = namedtuple("Usage", "total used free")
GB = disk.GB


def usage(free_gb):
    return Usage(454 * GB, int((454 - free_gb) * GB), int(free_gb * GB))


class Check(unittest.TestCase):
    def test_status_by_threshold(self):
        for free, want in ((0.3, "BLOCKED"), (0.6, "LOW"), (19.9, "LOW"), (25, "OK")):
            with self.subTest(free=free), mock.patch.object(disk.shutil, "disk_usage", return_value=usage(free)):
                self.assertEqual(disk.check(Path("."))["status"], want)

    def test_env_overrides(self):
        with mock.patch.object(disk.shutil, "disk_usage", return_value=usage(3)), \
                mock.patch.dict(os.environ, {"GAMBLING_DISK_BLOCK_GB": "5"}):
            self.assertEqual(disk.check(Path("."))["status"], "BLOCKED")
        with mock.patch.object(disk.shutil, "disk_usage", return_value=usage(3)), \
                mock.patch.dict(os.environ, {"GAMBLING_DISK_WARN_GB": "2", "GAMBLING_DISK_BLOCK_GB": "junk"}):
            r = disk.check(Path("."))
            self.assertEqual((r["status"], r["block_gb"]), ("OK", disk.BLOCK_GB))

    def test_missing_path_checks_its_parent(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(disk.check(Path(d) / "not" / "yet")["path"], d)


class Preflight(unittest.TestCase):
    def test_blocked_returns_exit_code_and_logs(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "logs").mkdir()
            out = io.StringIO()
            with mock.patch.object(disk.shutil, "disk_usage", return_value=usage(0.3)):
                self.assertEqual(disk.preflight(Path(d), "morning NFL", stream=out), disk.EXIT_DISK_BLOCKED)
            self.assertIn("[disk] BLOCKED: 0.30 GB free", out.getvalue())
            self.assertIn("nothing was written", out.getvalue())
            rec = json.loads((Path(d) / "logs" / "disk-preflight.jsonl").read_text().splitlines()[-1])
            self.assertEqual((rec["status"], rec["purpose"]), ("BLOCKED", "morning NFL"))

    def test_low_warns_and_continues_ok_is_silent(self):
        with tempfile.TemporaryDirectory() as d:
            out = io.StringIO()
            with mock.patch.object(disk.shutil, "disk_usage", return_value=usage(4)):
                self.assertEqual(disk.preflight(Path(d), "x", stream=out), 0)
            self.assertIn("[disk] LOW", out.getvalue())
            out = io.StringIO()
            with mock.patch.object(disk.shutil, "disk_usage", return_value=usage(100)):
                self.assertEqual(disk.preflight(Path(d), "x", stream=out), 0)
            self.assertEqual(out.getvalue(), "")


class CliGuard(unittest.TestCase):
    def test_guard_only_at_process_entry_and_for_write_commands(self):
        from gambling import cli
        from gambling.config import Paths
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(disk.shutil, "disk_usage", return_value=usage(0.1)):
            paths = Paths(Path(d))
            with mock.patch.object(cli.sys, "argv", ["gambling", "morning", "NBA"]):
                self.assertEqual(cli.main(None, paths), disk.EXIT_DISK_BLOCKED)
            with mock.patch.object(cli.sys, "argv", ["gambling", "nhl", "morning"]):
                self.assertEqual(cli.main(None, paths), disk.EXIT_DISK_BLOCKED)
            self.assertEqual(cli._disk_guard(["audit"], paths), 0)          # read-only commands are not guarded
            self.assertEqual(cli._disk_guard(["nhl", "results"], paths), 0)
            with mock.patch.object(cli, "build_parser") as parser:          # nested calls (argv given) skip it
                parser.return_value.parse_args.return_value.handler = lambda a, p: 0
                self.assertEqual(cli.main(["fetch", "--sports", "NBA"], paths), 0)

    def test_intraday_entry_blocks_before_refresh(self):
        from gambling.pipeline import nba_intraday as n
        with mock.patch.object(disk.shutil, "disk_usage", return_value=usage(0.1)), \
                mock.patch.object(n, "refresh") as refresh:
            self.assertEqual(n.main(), disk.EXIT_DISK_BLOCKED)
            refresh.assert_not_called()


if __name__ == "__main__":
    unittest.main()
