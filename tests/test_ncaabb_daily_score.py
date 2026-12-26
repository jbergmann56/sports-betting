"""Synthetic tests for the shared NCAABB daily CLI. No real account or quote data."""

import hashlib
import json
import sys
import tempfile
import types
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1] / "gambling/betsheets/ncaabb_operational"
sys.path.insert(0, str(HERE))

import daily_score  # noqa: E402
import receipts  # noqa: E402

ESPN = (
    "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/"
    "scoreboard?dates={}&groups=50"
)
TRANK = "https://barttorvik.com/2027_super_sked.json"
DAY = date(2026, 12, 10)
UTC = timezone.utc
PASTE = """12/10/2026 7:00 PM
-3.5
-110
+3.5
-110
-160
+140
O 145.5
-110
U 145.5
-110
Alpha
Beta
12/10/2026 8:00 PM
-1.5
-110
+1.5
-110
-125
+105
O 150.5
-110
U 150.5
-110
Gamma
Delta
"""
SCORER = """import csv, sys
args = sys.argv[1:]
with open(args[0], encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
flags = ("--output", "--prediction-output", "--opportunity-output")
for i, flag in enumerate(args[:-1]):
    if flag in flags:
        with open(args[i + 1], "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["game_id", "market"])
            for r in rows:
                for m in ("Spread", "Moneyline", "Total"):
                    w.writerow([r["game_id"], m])
"""


def event(gid, tip, away, home):
    return {
        "id": gid,
        "date": tip,
        "season": {"year": 2027, "type": 2},
        "status": {
            "type": {"name": "STATUS_SCHEDULED", "state": "pre", "completed": False}
        },
        "competitions": [
            {
                "neutralSite": False,
                "competitors": [
                    {"homeAway": "away", "team": {"location": away, "id": gid + "1"}},
                    {"homeAway": "home", "team": {"location": home, "id": gid + "2"}},
                ],
            }
        ],
    }


GAMES = [
    ("401", "2026-12-11T01:00:00Z", "Alpha", "Beta", "7:00 PM"),
    ("402", "2026-12-11T02:00:00Z", "Gamma", "Delta", "8:00 PM"),
]


def write_sources(folder, captured, day=DAY):
    folder.mkdir()
    manifest = []
    for name in daily_score.required_receipts(day):
        if name == "trank.json":
            body, url = [], TRANK
        else:
            today = name == day.strftime("%Y%m%d.json")
            body = {"events": [event(*g[:4]) for g in GAMES] if today else []}
            url = ESPN.format(name[:8])
        raw = json.dumps(body).encode()
        (folder / name).write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        manifest.append(dict(file=name, captured=captured, url=url, sha256=digest))
    (folder / "manifest.json").write_text(json.dumps(manifest))
    return manifest


def rows(week="8"):
    return [
        dict(
            game_id="ESPN_" + gid,
            espn_game_id=gid,
            game_date=DAY.isoformat(),
            tip=tip_ct,
            start_time_utc=tip,
            away_team=away,
            home_team=home,
            neutral_site="False",
            season_week=week,
            block_reason="",
        )
        for gid, tip, away, home, tip_ct in GAMES
    ]


def write_root(base):
    root = base / "root"
    files = {
        daily_score.V4_SCORER: SCORER.encode(),
        daily_score.V5_SCORER: SCORER.encode(),
        daily_score.V4_MODEL: b"frozen model bytes",
        daily_score.PRIOR: b"team,rating\n",
    }
    for rel, data in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(data)
    pins = base / "phase4_pins.json"
    pins.write_text(
        json.dumps({k: hashlib.sha256(v).hexdigest() for k, v in files.items()})
    )
    return root, pins


def write_delivery(run_dir, output, status, ev=None):
    report = json.loads((run_dir / "report.json").read_text())
    contracts = []
    for _ in range(report["expected_export_rows"]):
        row = [None] * 26
        row[15], row[11] = status, ev
        contracts.append(row)
    payload = dict(
        revision="a" * 64,
        status="RESEARCH ONLY",
        runMode=report["mode"],
        allContracts=contracts,
        positiveSignals=[],
        cashAsOf="2026-12-09",
        cashCoverage=dict(fingerprint="f" * 64, dq=7, cutoff="2026-12-09T06:00:00Z"),
    )
    output.with_suffix(".json").write_text(json.dumps(payload))
    output.with_suffix(".positive.csv").write_text("header\n")
    output.with_suffix(".html").write_text("<html></html>")
    names = [output.with_suffix(e) for e in (".json", ".positive.csv", ".html")]
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in names}
    output.with_suffix(".manifest.json").write_text(
        json.dumps(dict(revision=payload["revision"], files=files))
    )
    return report


class Inputs(unittest.TestCase):
    def test_only_2027_season_from_november(self):
        daily_score.check_day(date(2026, 11, 1))
        daily_score.check_day(date(2027, 3, 1))
        for bad in (date(2026, 10, 31), date(2027, 7, 1), date(2025, 12, 1)):
            with self.assertRaises(ValueError):
                daily_score.check_day(bad)

    def test_cutoff_must_be_aware_and_not_future(self):
        now = datetime(2026, 12, 10, 18, tzinfo=UTC)
        self.assertEqual(
            daily_score.parse_cutoff("2026-12-10T12:00:00-06:00", now), now
        )
        for raw in ("2026-12-10T12:00:00", "2026-12-10T18:00:01Z"):
            with self.assertRaises(ValueError):
                daily_score.parse_cutoff(raw, now)

    def test_required_receipts_span_season_through_next_day(self):
        self.assertEqual(
            daily_score.required_receipts(date(2026, 11, 1)),
            ["20261101.json", "20261102.json", "trank.json"],
        )


class Pins(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root, self.pins = write_root(self.base)

    def tearDown(self):
        self.tmp.cleanup()

    def edit_pins(self, change):
        data = json.loads(self.pins.read_text())
        change(data)
        self.pins.write_text(json.dumps(data))

    def test_valid_pins(self):
        pins = daily_score.verify_pins(self.root, self.pins)
        self.assertIn(daily_score.PRIOR, pins)

    def test_mismatch_rejected(self):
        (self.root / daily_score.V4_MODEL).write_bytes(b"retrained")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            daily_score.verify_pins(self.root, self.pins)

    def test_unpinned_executable_rejected(self):
        (self.root / "stage").mkdir()
        (self.root / "stage/helper.py").write_text("print('x')")
        with self.assertRaisesRegex(ValueError, "Unpinned"):
            daily_score.verify_pins(self.root, self.pins)

    def test_missing_required_pin_rejected(self):
        self.edit_pins(lambda d: d.pop(daily_score.PRIOR))
        with self.assertRaisesRegex(ValueError, "Required"):
            daily_score.verify_pins(self.root, self.pins)

    def test_escaping_path_rejected(self):
        self.edit_pins(lambda d: d.update({"../outside.csv": "0" * 64}))
        with self.assertRaisesRegex(ValueError, "Invalid pinned path"):
            daily_score.verify_pins(self.root, self.pins)

    def test_duplicate_key_rejected(self):
        text = self.pins.read_text()
        self.pins.write_text(text[:-1] + f', "{daily_score.PRIOR}": "{"0" * 64}"}}')
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            daily_score.verify_pins(self.root, self.pins)


class Receipts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.sources = Path(self.tmp.name) / "sources"
        self.manifest = write_sources(self.sources, "2026-12-11T01:20:00Z")
        self.cutoff = datetime(2026, 12, 11, 1, 30, tzinfo=UTC)
        self.now = datetime.now(UTC)

    def tearDown(self):
        self.tmp.cleanup()

    def verify(self, mode="inferred", cutoff=None):
        return daily_score.verify_receipts(
            self.sources, DAY, cutoff or self.cutoff, mode, self.now
        )

    def test_inferred_receipts_verified(self):
        _, found = self.verify()
        self.assertEqual(set(found), set(daily_score.required_receipts(DAY)))

    def test_inferred_cutoff_must_be_slate_date_in_ct(self):
        with self.assertRaisesRegex(ValueError, "slate date"):
            self.verify(cutoff=datetime(2026, 12, 11, 7, tzinfo=UTC))

    def test_inferred_receipts_must_be_fresh_at_cutoff(self):
        with self.assertRaisesRegex(ValueError, "older than"):
            self.verify(cutoff=datetime(2026, 12, 11, 2, 0, 1, tzinfo=UTC))

    def test_archive_capture_after_cutoff_rejected(self):
        with self.assertRaisesRegex(ValueError, "after cutoff"):
            self.verify("archive", datetime(2026, 12, 11, 1, 10, tzinfo=UTC))

    def test_official_requires_today(self):
        with self.assertRaisesRegex(ValueError, "not today"):
            self.verify("official")

    def test_missing_season_receipt_rejected(self):
        kept = [e for e in self.manifest if e["file"] != "20261105.json"]
        (self.sources / "manifest.json").write_text(json.dumps(kept))
        with self.assertRaisesRegex(ValueError, "Missing season receipts"):
            self.verify()

    def test_changed_receipt_rejected(self):
        (self.sources / "20261105.json").write_text('{"events": [1]}')
        with self.assertRaisesRegex(ValueError, "changed receipt"):
            self.verify()


class Prepare(unittest.TestCase):
    def test_official_always_blocked(self):
        _, out = daily_score.prepare(rows("3"), DAY, "official")
        self.assertTrue(all(r["block_reason"] == daily_score.OFFICIAL_BLOCK for r in out))

    def test_archive_blocks_week_8(self):
        _, late = daily_score.prepare(rows("8"), DAY, "archive")
        _, early = daily_score.prepare(rows("7"), DAY, "archive")
        self.assertTrue(all(r["block_reason"] == daily_score.ARCHIVE_BLOCK for r in late))
        self.assertTrue(all(r["block_reason"] == "" for r in early))

    def test_inferred_keeps_builder_rows(self):
        _, out = daily_score.prepare(rows("9"), DAY, "inferred")
        self.assertTrue(all(r["block_reason"] == "" for r in out))

    def test_nonuniform_or_wrong_date_rejected(self):
        bad = rows()
        bad[1]["extra"] = 1
        with self.assertRaisesRegex(ValueError, "uniform"):
            daily_score.prepare(bad, DAY, "inferred")
        with self.assertRaisesRegex(ValueError, "slate date"):
            daily_score.prepare(rows(), date(2026, 12, 9), "inferred")
        with self.assertRaises(ValueError):
            daily_score.prepare([], DAY, "inferred")


class BindAsOf(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.sources = Path(self.tmp.name) / "sources"
        write_sources(self.sources, "2026-12-11T01:20:00Z")
        self.as_of = datetime(2026, 12, 11, 1, 30, tzinfo=UTC)

    def tearDown(self):
        self.tmp.cleanup()

    def test_pregame_eligibility_as_of_cutoff(self):
        board = rows("9")
        audit = receipts.bind(board, self.sources, DAY, as_of=self.as_of)
        self.assertEqual(board[0]["block_reason"], "Started or unavailable schedule")
        self.assertEqual(board[1]["block_reason"], "")
        self.assertEqual(audit["asOf"], self.as_of.isoformat())
        self.assertIn("inferred research replay", audit["mode"])
        self.assertGreaterEqual(
            datetime.fromisoformat(audit["checkedAt"]), self.as_of
        )

    def test_invalid_week_blocked(self):
        board = rows("0")
        receipts.bind(board, self.sources, DAY, as_of=self.as_of)
        self.assertEqual(board[1]["block_reason"], "Invalid season week")

    def test_default_live_unchanged_and_bad_as_of_rejected(self):
        with self.assertRaisesRegex(ValueError, "not today"):
            receipts.bind(rows(), self.sources, DAY)
        future = datetime.now(UTC) + timedelta(hours=1)
        for kwargs in (
            dict(as_of=future),
            dict(as_of=self.as_of, archive=True),
            dict(as_of=self.as_of.replace(tzinfo=None)),
        ):
            with self.assertRaises(ValueError):
                receipts.bind(rows(), self.sources, DAY, **kwargs)


class Delivery(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.run_dir = Path(self.tmp.name)
        self.output = self.run_dir / "board.xlsx"
        self.report = dict(mode="archive", expected_export_rows=24, eligible=0)
        (self.run_dir / "report.json").write_text(json.dumps(self.report))

    def tearDown(self):
        self.tmp.cleanup()

    def test_blocked_delivery_verified(self):
        write_delivery(self.run_dir, self.output, "BLOCKED - x")
        result = daily_score.verify_delivery(self.output, self.report, True)
        self.assertEqual(result["cash"]["fingerprint"], "f" * 64)
        self.assertEqual(result["revision"], "a" * 64)

    def test_blocked_board_with_scores_rejected(self):
        write_delivery(self.run_dir, self.output, "BLOCKED - x", ev=0.1)
        with self.assertRaisesRegex(ValueError, "produced scores"):
            daily_score.verify_delivery(self.output, self.report, True)

    def test_production_status_or_changed_file_rejected(self):
        write_delivery(self.run_dir, self.output, "AUTHORIZED")
        with self.assertRaisesRegex(ValueError, "status"):
            daily_score.verify_delivery(self.output, self.report, True)
        write_delivery(self.run_dir, self.output, "BLOCKED - x")
        self.output.with_suffix(".html").write_text("edited")
        with self.assertRaisesRegex(ValueError, "changed"):
            daily_score.verify_delivery(self.output, self.report, True)

    def test_workbook_required_unless_payload_only(self):
        write_delivery(self.run_dir, self.output, "BLOCKED - x")
        with self.assertRaisesRegex(ValueError, "file set"):
            daily_score.verify_delivery(self.output, self.report, False)


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root, self.pins = write_root(self.base)
        self.paste = self.base / "paste.txt"
        self.paste.write_text(PASTE)
        self.history = self.base / "history.json"
        self.history.write_text("{}")
        self.calls = []

    def tearDown(self):
        self.tmp.cleanup()

    def fake_build(self, week):
        def build(day, quotes, sources, prior_path, mode, *, now=None):
            self.calls.append((day, len(quotes), sources, prior_path, mode, now))
            return rows(week)

        return types.SimpleNamespace(build=build)

    def run_mode(self, mode, captured, cutoff, week, status, ev=None):
        sources = self.base / "sources"
        write_sources(sources, captured)

        def export(run_dir, output, history, **kwargs):
            self.assertEqual(history, self.history)
            write_delivery(run_dir, output, status, ev)

        out = self.base / "out"
        with (
            mock.patch.object(daily_score, "PINS", self.pins),
            mock.patch.object(daily_score, "export", export),
            # Shared publication has its own tests (tests/test_ncaabb_both_routes.py).
            mock.patch.object(daily_score, "publish_shared", return_value={"dir": "publication"}),
            mock.patch.dict(sys.modules, daily_features=self.fake_build(week)),
        ):
            record = daily_score.run(
                DAY, mode, self.paste, sources, cutoff, self.root, out, self.history,
                payload_only=True,
            )
        self.assertEqual(json.loads((out / "daily.json").read_text()), record)
        self.assertEqual(self.calls[0][3], self.root / daily_score.PRIOR)
        self.assertEqual(self.calls[0][4], mode)
        expected_time = daily_score.parse_time(cutoff, 'test') if mode == 'inferred' else None
        self.assertEqual(self.calls[0][5], expected_time)
        self.assertTrue((out / "reference.csv").is_file())
        self.assertTrue((out / "phase4_pins.json").is_file())
        self.assertEqual(record["authorization"], "RESEARCH_ONLY")
        self.assertFalse(record["production_eligible"])
        self.assertEqual(record["delivery"]["cash"]["fingerprint"], "f" * 64)
        self.assertEqual(set(record["inputs"]["receipts"]), set(daily_score.required_receipts(DAY)))
        with self.assertRaisesRegex(ValueError, "must be new"):
            daily_score.run(
                DAY, mode, self.paste, sources, cutoff, self.root, out, self.history
            )
        return record

    def test_archive_week_8_blocked(self):
        record = self.run_mode(
            "archive", "2026-12-10T17:00:00Z", "2026-12-10T17:30:00Z", "8",
            "BLOCKED - Week 8 features uncertified",
        )
        self.assertEqual((record["events"], record["eligible"]), (2, 0))
        self.assertEqual(record["run_mode"], "archive")

    def test_inferred_scores_pregame_as_of_cutoff(self):
        record = self.run_mode(
            "inferred", "2026-12-11T01:20:00Z", "2026-12-11T01:30:00Z", "9",
            "RESEARCH ONLY - shadow", 0.01,
        )
        self.assertEqual((record["events"], record["eligible"]), (2, 1))
        self.assertEqual(
            record["blocked"],
            [{"game_id": "ESPN_401", "reason": "Started or unavailable schedule"}],
        )
        self.assertTrue(record["run_mode"].startswith("inferred research replay as of"))
        self.assertTrue((self.base / "out/run/v4.csv").is_file())


if __name__ == "__main__":
    unittest.main()
