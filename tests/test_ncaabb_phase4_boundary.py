"""Phase 4 owner-integration boundary regressions for the NCAABB daily board.

Synthetic receipts only; no account, quote or external data. Covers the inferred
feature clock, archive-only optional next-day receipt, blank official season week,
bytecode-free scorer subprocesses, sealed model-root pins and run-mode delivery checks.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1] / "gambling/betsheets/ncaabb_operational"
sys.path.insert(0, str(HERE))

import daily_features  # noqa: E402
import daily_score  # noqa: E402
import receipts  # noqa: E402

ESPN = (
    "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/"
    "scoreboard?dates={}&groups=50"
)
TRANK = "https://barttorvik.com/2027_super_sked.json"
UTC = timezone.utc
DAY = date(2026, 12, 10)
TIP = "2026-12-11T01:00:00Z"
NOW = datetime(2026, 12, 10, 18, 0, tzinfo=UTC)
CAPTURED = "2026-12-10T17:50:00Z"


class Stop(Exception):
    pass


class FixedDatetime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 10, 18, 0, tzinfo=UTC)


def event():
    return {
        "id": "401",
        "date": TIP,
        "season": {"year": 2027, "type": 2},
        "status": {
            "type": {"name": "STATUS_SCHEDULED", "state": "pre", "completed": False}
        },
        "competitions": [
            {
                "neutralSite": False,
                "competitors": [
                    {"homeAway": "away", "team": {"location": "Alpha", "id": "4011"}},
                    {"homeAway": "home", "team": {"location": "Beta", "id": "4012"}},
                ],
            }
        ],
    }


def write_sources(folder, names, captured=CAPTURED):
    folder.mkdir(parents=True)
    manifest = []
    for name in names:
        if name == "trank.json":
            body, url = [], TRANK
        else:
            today = name == DAY.strftime("%Y%m%d.json")
            body, url = {"events": [event()] if today else []}, ESPN.format(name[:8])
        raw = json.dumps(body).encode()
        (folder / name).write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        manifest.append(dict(file=name, captured=captured, url=url, sha256=digest))
    (folder / "manifest.json").write_text(json.dumps(manifest))


def board_row(week, reason=""):
    return dict(
        game_id="ESPN_401",
        espn_game_id="401",
        game_date=DAY.isoformat(),
        start_time_utc=TIP,
        away_team="Alpha",
        home_team="Beta",
        neutral_site="False",
        season_week=week,
        block_reason=reason,
    )


def feature_row():
    row = {key: "" for key in daily_score.REFERENCE_KEYS}
    row.update(game_date=DAY.isoformat(), season_week=8)
    return row


class RequiredReceiptsTest(unittest.TestCase):
    def test_next_day_required_by_default_and_optional_for_archive(self):
        full = daily_score.required_receipts(DAY)
        archive = daily_score.required_receipts(DAY, next_day=False)
        self.assertEqual(full[0], "20261101.json")
        self.assertEqual(full[-2:], ["20261211.json", "trank.json"])
        self.assertEqual(archive[-2:], ["20261210.json", "trank.json"])
        self.assertEqual(set(full) - set(archive), {"20261211.json"})


class VerifyReceiptsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.cutoff = datetime(2026, 12, 10, 18, 0, tzinfo=UTC)
        self.later = datetime(2026, 12, 12, 0, 0, tzinfo=UTC)

    def tearDown(self):
        self.tmp.cleanup()

    def test_archive_accepts_missing_next_day(self):
        sources = self.base / "s"
        write_sources(sources, daily_score.required_receipts(DAY, next_day=False))
        _, got = daily_score.verify_receipts(
            sources, DAY, self.cutoff, "archive", self.later
        )
        self.assertNotIn("20261211.json", got)
        self.assertIn("20261101.json", got)

    def test_archive_still_requires_full_season_history_and_trank(self):
        names = daily_score.required_receipts(DAY, next_day=False)
        for drop in ("20261105.json", "trank.json"):
            sources = self.base / drop
            write_sources(sources, [n for n in names if n != drop])
            with self.assertRaises(ValueError):
                daily_score.verify_receipts(
                    sources, DAY, self.cutoff, "archive", self.later
                )

    def test_inferred_still_requires_next_day(self):
        sources = self.base / "s"
        write_sources(sources, daily_score.required_receipts(DAY, next_day=False))
        with self.assertRaises(ValueError):
            daily_score.verify_receipts(
                sources, DAY, self.cutoff, "inferred", self.cutoff
            )


class RunBoundaryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        (self.base / "paste.txt").write_text("synthetic", encoding="utf8")
        patches = [
            mock.patch.object(daily_score, "verify_pins", return_value={}),
            mock.patch.object(
                daily_score, "verify_receipts", return_value=("m", {})
            ),
            mock.patch.object(daily_score, "parse", return_value=[]),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def run_board(self, mode, out="out"):
        return daily_score.run(
            DAY,
            mode,
            self.base / "paste.txt",
            self.base / "sources",
            "2026-12-10T18:00:00Z",
            self.base / "root",
            self.base / out,
            self.base / "history.json",
        )

    def test_feature_clock_is_cutoff_only_for_inferred(self):
        expected = {
            "inferred": {"now": datetime(2026, 12, 10, 18, 0, tzinfo=UTC)},
            "archive": {},
            "official": {},
        }
        for mode, kwargs in expected.items():
            with mock.patch.object(daily_features, "build", side_effect=Stop) as build:
                with self.assertRaises(Stop):
                    self.run_board(mode, out=mode)
            self.assertEqual(build.call_args.kwargs, kwargs, mode)

    def test_scorers_run_without_bytecode_and_environment_is_restored(self):
        seen = {}

        def replay(*args, **kwargs):
            seen["env"] = os.environ.get("PYTHONDONTWRITEBYTECODE")
            seen["as_of"] = kwargs["as_of"]
            raise Stop

        build = mock.patch.object(
            daily_features, "build", return_value=[feature_row()]
        )
        scorer = mock.patch.object(daily_score.replay_board, "run", side_effect=replay)
        with mock.patch.dict(os.environ):
            os.environ.pop("PYTHONDONTWRITEBYTECODE", None)
            with build, scorer, self.assertRaises(Stop):
                self.run_board("inferred")
            self.assertNotIn("PYTHONDONTWRITEBYTECODE", os.environ)
        self.assertEqual(seen["env"], "1")
        self.assertEqual(seen["as_of"], datetime(2026, 12, 10, 18, 0, tzinfo=UTC))


class NoBytecodeTest(unittest.TestCase):
    def test_restores_previous_value(self):
        with mock.patch.dict(os.environ, {"PYTHONDONTWRITEBYTECODE": "x"}):
            with daily_score.no_bytecode():
                self.assertEqual(os.environ["PYTHONDONTWRITEBYTECODE"], "1")
            self.assertEqual(os.environ["PYTHONDONTWRITEBYTECODE"], "x")

    def test_subprocess_import_leaves_no_pycache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "helper.py").write_text("VALUE = 1\n", encoding="utf8")
            (root / "script.py").write_text("import helper\n", encoding="utf8")
            with mock.patch.dict(os.environ), daily_score.no_bytecode():
                subprocess.run([sys.executable, str(root / "script.py")], check=True)
            self.assertFalse((root / "__pycache__").exists())


class SealedRootTest(unittest.TestCase):
    def test_unpinned_pycache_in_model_root_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            pins = {}
            for rel in daily_score.REQUIRED_PINS:
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_bytes(rel.encode())
                pins[rel] = hashlib.sha256(rel.encode()).hexdigest()
            pins_path = Path(tmp) / "pins.json"
            pins_path.write_text(json.dumps(pins))
            self.assertEqual(
                daily_score.verify_pins(root, pins_path), dict(sorted(pins.items()))
            )
            cache = root / "run28/research_adapter/__pycache__"
            cache.mkdir()
            (cache / "score_ncaabb_v4.cpython-312.pyc").write_bytes(b"\0")
            with self.assertRaisesRegex(ValueError, "Unpinned executable"):
                daily_score.verify_pins(root, pins_path)


class BindSeasonWeekTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.sources = Path(self.tmp.name) / "s"
        write_sources(
            self.sources,
            ["20261209.json", "20261210.json", "20261211.json", "trank.json"],
        )
        p = mock.patch.object(receipts, "datetime", FixedDatetime)
        p.start()
        self.addCleanup(p.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def test_official_blank_week_is_blocked_not_crashed(self):
        for week in ("", None, "abc"):
            board = [board_row(week)]
            receipts.bind(board, self.sources, DAY)
            self.assertEqual(board[0]["block_reason"], "Week 8 features uncertified")

    def test_official_existing_block_reason_is_kept(self):
        reason = "Official WEEK code and quote authority unavailable"
        board = [board_row("", reason)]
        receipts.bind(board, self.sources, DAY)
        self.assertEqual(board[0]["block_reason"], reason)

    def test_inferred_blank_week_is_blocked(self):
        board = [board_row("")]
        receipts.bind(board, self.sources, DAY, as_of=FixedDatetime.now(UTC))
        self.assertEqual(board[0]["block_reason"], "Invalid season week")

    def test_inferred_valid_week_stays_open(self):
        board = [board_row("8")]
        receipts.bind(board, self.sources, DAY, as_of=FixedDatetime.now(UTC))
        self.assertEqual(board[0]["block_reason"], "")


class DeliveryRunModeTest(unittest.TestCase):
    def write_delivery(self, folder, run_mode):
        output = folder / "board.xlsx"
        payload = dict(
            revision="r1",
            status="RESEARCH ONLY",
            runMode=run_mode,
            allContracts=[],
            positiveSignals=[],
            cashAsOf="2026-12-09",
            cashCoverage=dict(fingerprint="f", dq=1, cutoff="2026-12-09"),
        )
        output.with_suffix(".json").write_text(json.dumps(payload))
        output.with_suffix(".positive.csv").write_text("")
        output.with_suffix(".html").write_text("")
        files = {
            output.with_suffix(e).name: daily_score.sha(output.with_suffix(e))
            for e in (".json", ".positive.csv", ".html")
        }
        output.with_suffix(".manifest.json").write_text(
            json.dumps(dict(revision="r1", files=files))
        )
        return output

    def test_payload_run_mode_must_match_report_mode(self):
        mode = "inferred research replay as of 2026-12-10T18:00:00+00:00"
        report = dict(mode=mode, expected_export_rows=0, eligible=0)
        with tempfile.TemporaryDirectory() as tmp:
            output = self.write_delivery(Path(tmp), mode)
            got = daily_score.verify_delivery(output, report, True)
            cash = dict(
                fingerprint="f", account_run=1, as_of="2026-12-09", cutoff="2026-12-09"
            )
            self.assertEqual(got["cash"], cash)
        with tempfile.TemporaryDirectory() as tmp:
            output = self.write_delivery(Path(tmp), "live intake")
            with self.assertRaises(ValueError):
                daily_score.verify_delivery(output, report, True)


if __name__ == "__main__":
    unittest.main()
