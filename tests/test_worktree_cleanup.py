"""Real worktrees and an isolated local remote. No network or live checkouts."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import worktree_cleanup as job


class CleanupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "repo"
        self.storage = self.base / "archives"
        self.path = self.base / ".worktrees/repo/demo-topic"
        self.ref = "feature/topic"
        self.time = 10000
        self.check = lambda path: None
        self.git(self.base, "init", "-b", "main", "repo")
        self.git(self.root, "config", "user.email", "fixture@example.invalid")
        self.git(self.root, "config", "user.name", "Test")
        self.git(self.root, "config", "commit.gpgSign", "false")
        self.git(self.root, "config", "core.autocrlf", "false")
        (self.root / ".gitignore").write_text("*.sqlite\n__pycache__/\n")
        self.git(self.root, "add", ".gitignore")
        self.git(self.root, "commit", "-m", "base")
        self.git(self.base, "clone", "--bare", "repo", "remote")
        self.git(self.root, "remote", "add", "origin", str(self.base / "remote"))
        self.git(self.root, "worktree", "add", "-b", self.ref, self.path)
        (self.path / "plan").write_bytes(b"topic\n")
        self.git(self.path, "add", "plan")
        self.git(self.path, "commit", "-m", "topic")
        self.head = self.git(self.path, "rev-parse", "HEAD")

    @staticmethod
    def git(path, *args):
        return job.git(path, *args)

    def merge(self):
        self.git(self.root, "merge", "--ff-only", self.ref)
        self.git(self.root, "push", "origin", "main")

    def run_job(self, apply=True):
        result = job.sweep(self.root, self.storage, apply=apply, check=self.check,
                           clock=lambda: self.time)
        self.assertEqual(result["checkouts"][str(self.root)]["reason"], "primary")
        return result["checkouts"][str(self.path)]

    def test_preserve_then_remove_and_restore(self):
        self.merge()
        for folder in self.root, self.path:
            (folder / "data").mkdir()
            (folder / "data/history.sqlite").write_bytes(b"retained")
        self.assertEqual(self.run_job(False)["status"], "eligible in preview")
        self.assertFalse((self.storage / "observed.json").exists())
        self.assertEqual(self.run_job()["status"], "observing")
        self.time += job.QUIET - 1
        self.assertEqual(self.run_job()["status"], "observing")
        self.time += 1
        result = self.run_job()
        self.assertEqual(result["status"], "removed", result)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.head, self.git(self.root, "rev-parse", self.ref))
        archive = Path(result["archive"])
        receipt = json.loads((archive / "verified.json").read_text())
        bundle = archive / "branch.bundle"
        self.assertEqual(receipt["bundle_sha256"], job.digest(bundle.read_bytes()))
        self.git(self.base, "clone", "--bare", bundle, "check")
        self.assertEqual(self.git(self.base / "check", "rev-parse", self.ref + ":plan"),
                         job.blob_id(b"topic\n"))
        self.assertEqual((self.root / "data/history.sqlite").read_bytes(), b"retained")

    def test_unmerged_and_fresh_branch(self):
        self.assertEqual(self.run_job()["reason"], "unmerged")
        self.git(self.root, "worktree", "add", "-b", "feature/new", self.path.parent / "new")
        result = job.sweep(self.root, self.storage, apply=True, check=self.check)
        self.assertEqual(result["checkouts"][str(self.path.parent / "new")]["reason"],
                         "no completed topic commit")

    def test_unique_local_files_and_hidden_changes(self):
        self.merge()
        (self.path / "note").write_text("local")
        self.assertEqual(self.run_job()["reason"], "local changes")
        (self.path / "note").unlink()
        (self.path / "other.sqlite").write_bytes(b"private")
        self.assertEqual(self.run_job()["reason"], "unverified ignored files")
        (self.path / "other.sqlite").unlink()
        for folder in self.root, self.path:
            (folder / "data").mkdir()
            (folder / "data/history.sqlite").write_text(folder.name)
        self.assertEqual(self.run_job()["reason"], "unique history database")
        self.git(self.path, "update-index", "--assume-unchanged", "plan")
        self.assertEqual(self.run_job()["reason"], "hidden index flags")

    def test_busy_and_locked(self):
        self.merge()
        self.run_job()
        self.time += job.QUIET
        def active(_):
            raise job.Hold("active")
        self.check = active
        self.assertEqual(self.run_job()["reason"], "active")
        self.check = lambda path: None
        self.assertEqual(self.run_job()["status"], "observing")
        self.git(self.root, "worktree", "lock", self.path)
        self.assertEqual(self.run_job()["reason"], "locked or missing")

    def test_activity_and_failed_archive_cannot_delete(self):
        self.merge()
        self.run_job()
        self.time += job.QUIET
        with patch.object(job, "archive", side_effect=OSError("disk full")):
            self.assertEqual(self.run_job()["status"], "error")
        self.assertTrue(self.path.is_dir())
        self.assertEqual(self.run_job()["status"], "observing")
        self.time += job.QUIET
        original = job.archive
        def race(*args):
            backup = original(*args)
            (self.path / "new.sqlite").write_text("keep")
            return backup
        with patch.object(job, "archive", side_effect=race):
            self.assertEqual(self.run_job()["reason"], "unverified ignored files")
        self.assertEqual((self.path / "new.sqlite").read_text(), "keep")

    def test_bad_fetch_cannot_delete(self):
        self.merge()
        self.run_job()
        self.time += job.QUIET
        self.git(self.root, "remote", "set-url", "origin", str(self.base / "absent"))
        with self.assertRaises(RuntimeError):
            self.run_job()
        self.assertTrue(self.path.is_dir())

    def test_runtime_and_other_directories(self):
        self.merge()
        self.git(self.root, "worktree", "add", "--detach", self.path.parent / "runtime")
        self.git(self.root, "worktree", "add", "-b", "feature/x", self.base / "outside")
        result = job.sweep(self.root, self.storage, apply=True, check=self.check)["checkouts"]
        self.assertEqual(result[str(self.path.parent / "runtime")]["reason"], "protected or detached")
        self.assertEqual(result[str(self.base / "outside")]["reason"], "outside temporary folder")

    def test_rollback_leaves_reflog_work_intact(self):
        self.merge()
        self.git(self.path, "commit", "--allow-empty", "-m", "unique")
        self.git(self.path, "reset", "--soft", self.head)
        self.assertEqual(self.run_job()["status"], "kept")

    def test_time_and_size_do_not_hide_edits(self):
        import os
        self.merge()
        f = self.path / "plan"
        before = f.stat()
        f.write_bytes(b"other\n")
        os.utime(f, ns=(before.st_atime_ns, before.st_mtime_ns))
        self.assertEqual(self.run_job()["status"], "kept")

    def test_superseded_history_blocks_cleanup(self):
        self.merge()
        self.git(self.path, "commit", "--allow-empty", "-m", "unpublished")
        self.git(self.path, "reset", "--soft", self.head)
        self.git(self.path, "commit", "--allow-empty", "-m", "published")
        self.merge()
        self.assertEqual(self.run_job()["reason"], "unmerged local history")

    def test_script_reference(self):
        self.merge()
        (self.root / "runner.bat").write_text("cd " + str(self.path))
        self.git(self.root, "add", "runner.bat")
        self.assertEqual(self.run_job()["reason"], "project file references checkout")

    def test_new_private_file_while_checking_for_processes(self):
        self.merge()
        self.run_job()
        self.time += job.QUIET
        calls = []
        def slow_inventory(folder):
            calls.append(folder)
            if len(calls) == 2:
                (folder / "late.sqlite").write_bytes(b"private")
        self.check = slow_inventory
        self.assertEqual(self.run_job()["reason"], "unverified ignored files")
        self.assertEqual((self.path / "late.sqlite").read_bytes(), b"private")
