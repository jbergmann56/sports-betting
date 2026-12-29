from datetime import timedelta, date, datetime, timezone
import json
import sqlite3
from pathlib import Path
import tempfile
import unittest

from scripts import nfl_operations as ops


DAY = date(2026, 12, 20)
RUN = "20261220T133108Z"
BLOCK = f"""==== Sun 12/20/2026  7:30:01.61 NFL scheduled ====
NFL 2026-W15 run {RUN}
recorded NFL:2026-W15:{RUN}:
pinned NFL_LIVE_{RUN}_2026-W15:
exit 0
"""


def games():
    return [dict(season="2026", game_type="REG", week=str(week), gameday=day,
                 gametime="20:00", away_team=f"A{i}", home_team=f"H{i}")
            for week, day in [(15, "2026-12-21"), (16, "2026-12-24"), (17, "2027-01-04"), (18, "2027-01-10")]
            for i in range(16)]


class Operations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_late_cannot_fill_missing_slot(self):
        runs, alerts = ops.launches(BLOCK + BLOCK.replace("7:30", "11:43").replace(RUN, "20261220T174423Z"), DAY)
        self.assertEqual(runs, [("2026-W15", RUN)])
        self.assertTrue(any("off schedule" in a for a in alerts))
        self.assertTrue(any("11:00:00" in a for a in alerts))

    def test_ambiguous_or_failed(self):
        for log in (BLOCK * 2, BLOCK.replace("scheduled", "manual"), BLOCK.replace("exit 0", "exit 1"),
                    BLOCK.replace("pinned", "lost"), BLOCK.replace(RUN, "20261220T174423Z")):
            self.assertFalse(ops.launches(log, DAY)[0])

    def test_rollovers(self):
        for day, week in [("2026-12-21", 15), ("2026-12-22", 16), ("2026-12-31", 17), ("2027-01-05", 18)]:
            self.assertEqual(ops.transition(games(), date.fromisoformat(day)), f"2026-W{week}")

    def test_season_gates(self):
        rows = games() + [dict(season="2026", game_type="POST", gameday="2027-01-12", week="19")]
        self.assertEqual(ops.transition(rows, ops.LAST), "HOLD_NO_REGULAR_GAME")
        self.assertEqual(ops.transition(rows, date(2027, 9, 1)), "HOLD_REAUTHORIZE")

    def test_missing_and_started(self):
        now = datetime(2026, 12, 20, tzinfo=timezone.utc)
        self.assertEqual(len(ops.coverage(games(), [], DAY, now)), 96)
        self.assertFalse(ops.coverage(games(), [], DAY, now.replace(day=23)))
        with self.assertRaisesRegex(ValueError, "incomplete"):
            ops.coverage(games()[1:], [], DAY, now)

    def test_no_replace_or_corruption(self):
        source = self.root / "src"
        source.mkdir()
        item = source / "evidence"
        item.write_bytes(b"ok")
        expected = ops.inventory(source)
        ops.clone(source, self.root / "copy", expected)
        with self.assertRaises(FileExistsError):
            ops.clone(source, self.root / "copy", expected)
        item.write_bytes(b"oops")
        with self.assertRaisesRegex(ValueError, "digest"):
            ops.clone(source, self.root / "bad", expected)
        self.assertFalse((self.root / "bad").exists())

    def test_recovery_requires_pinned_day(self):
        report = self.root / "report.json"
        report.write_text(json.dumps(dict(day=str(DAY))))
        for sha, day in [("bogus", DAY), (ops.digest(report), ops.FIRST)]:
            with self.assertRaises(ValueError):
                ops.recover(report, sha, day, RUN, self.root / "bad")

    def test_missing_day_preserved(self):
        index = self.root / "index"
        index.write_text("{}")
        self.assertEqual(ops.closeout(index, DAY, self.root / "summary"), 1)
        result = json.loads((self.root / "summary/report.json").read_bytes())
        self.assertEqual(len(result["issues"]), 2)
        self.assertEqual(result["postseason"], "HOLD")

    def test_closeout_accepts_v4_and_per_run_reports(self):
        """Decision 2026-12-26 (#192): v5 daily reports carry the per-run runtime rule, v4 reports the v4 SHA."""
        index, days = self.root / "index.json", {}
        for runtime, offset in ((ops.DEPLOYED, 0), (ops.RUNTIME_RULE, 1), ("0" * 40, 2)):
            day = ops.FIRST + timedelta(days=offset)
            folder = self.root / f"day-{offset}"
            folder.mkdir()
            report = folder / "report.json"
            report.write_text(json.dumps(dict(day=str(day), runtime=runtime, boards={}, issues=[],
                                              status="VERIFIED_DAY")))
            days[str(day)] = [str(report), ops.digest(report)]
        index.write_text(json.dumps(days))
        self.assertEqual(ops.closeout(index, ops.FIRST + timedelta(days=2), self.root / "season"), 1)
        result = json.loads((self.root / "season/report.json").read_bytes())
        wrong = [i for i in result["issues"] if "wrong report" in i]
        self.assertEqual(len(wrong), 1)
        self.assertTrue(wrong[0].startswith(str(ops.FIRST + timedelta(days=2))))
        self.assertEqual(sorted(result["days"]), [str(ops.FIRST), str(ops.FIRST + timedelta(days=1))])

    def test_runtime_rule_accepts_v4_or_clean_reviewed_main(self):
        import subprocess
        from scripts.research.nfl_phase10 import reviewed_runtime
        head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        self.assertTrue(reviewed_runtime(dict(commit=ops.DEPLOYED, dirty=[])))  # the v4 runtime SHA
        self.assertTrue(reviewed_runtime(dict(commit=head, dirty=[])))
        self.assertFalse(reviewed_runtime(dict(commit=head, dirty=["a.py"])))
        self.assertFalse(reviewed_runtime(dict(commit="e" * 40, dirty=[])))

    def test_daily_audits_each_missing_day_once_and_indexes_it(self):
        from unittest.mock import patch
        calls = []

        def fake_audit(data, day, output):
            calls.append(day)
            output.mkdir()
            (output / "report.json").write_text(json.dumps(dict(day=str(day))))
            return 0 if day != ops.FIRST + timedelta(days=1) else 1

        root = self.root / "phase15"
        today = ops.FIRST + timedelta(days=3)
        with patch.object(ops, "audit", side_effect=fake_audit):
            self.assertEqual(ops.daily(self.root, root, today), 1)            # one day needed review
            self.assertEqual(calls, [ops.FIRST + timedelta(days=d) for d in range(3)])   # through yesterday
            index = json.loads((root / "index.json").read_bytes())
            self.assertEqual(sorted(index), [str(ops.FIRST + timedelta(days=d)) for d in range(3)])
            path, sha = index[str(ops.FIRST)]
            self.assertEqual(ops.digest(Path(path)), sha)
            calls.clear()
            self.assertEqual(ops.daily(self.root, root, today), 0)            # nothing re-audited
            self.assertEqual(calls, [])
            (root / str(today)).mkdir()                                        # stray folder, no index entry
            self.assertEqual(ops.daily(self.root, root, today + timedelta(days=1)), 1)
            self.assertEqual(calls, [])
            with patch.object(ops, "MIN_FREE_BYTES", 10 ** 18):              # low disk: nothing is written
                self.assertEqual(ops.daily(self.root, root, today + timedelta(days=5)), 1)
            self.assertEqual(calls, [])

    def test_missing_registry_blocks(self):
        self.assertEqual(ops.audit(self.root / "none", DAY, self.root / "audit"), 1)
        self.assertFalse((self.root / "none/gambling.sqlite").exists())

    def test_same_instant_retirement_wins(self):
        db = sqlite3.connect(self.root / "gambling.sqlite")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE model_release_status(status_id INTEGER PRIMARY KEY, release_id, role, "
                   "scoring_authority, wagering_authorized, effective_from_utc)")
        now = "2026-12-20T00:00:00Z"
        champion = next(iter(ops.ROLES))
        db.executemany("INSERT INTO model_release_status VALUES (NULL,?,?,?,?,?)",
                       [(key, *role, now) for key, role in ops.ROLES.items()] +
                       [(champion, "RETIRED", 0, 0, now)])
        db.commit()
        with self.assertRaisesRegex(ValueError, "release drift " + champion):
            ops.registry(self.root, now)

    def test_extra_malformed_launch(self):
        monday = date(2026, 12, 21)
        morning = BLOCK.replace("Sun 12/20", "Mon 12/21").replace("20261220", "20261221")
        evening = morning.replace("7:30", "18:15").replace("20261221T133108Z", "20261222T001606Z")
        good, errors = ops.launches(morning + evening, monday)
        self.assertEqual(len(good), 2)
        self.assertEqual(errors, [])
        for stamp, label in (("15:12", "manual"), ("25:12:00", "scheduled"), ("15:12:00", "manual")):
            extra = f"==== Mon 12/21/2026 {stamp} NFL {label} ====\nexit 1\n"
            runs, errors = ops.launches(morning + extra + evening, monday)
            self.assertEqual(runs, good)
            self.assertTrue(errors, stamp)
