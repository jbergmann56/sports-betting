import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from gambling.betsheets.ncaabb_operational import delivery, receipts, validate_pregame
from gambling.betsheets.ncaabb_operational.intake import check_sources
from tests.test_ncaabb_intake import DAY, NOW, manifest

DAY7 = date(2026, 12, 18)
OP = Path(delivery.__file__).parent


def game():
    return dict(
        game_id="ESPN_1",
        espn_game_id="1",
        away_team="A",
        home_team="B",
        away_id="2",
        home_id="3",
        game_date=str(DAY7),
        start_time_utc="2026-12-18T22:00:00Z",
        tip="4:00 PM",
        neutral_site=False,
        season_week=7,
        block_reason="",
        away_spread=-3,
        home_spread=3,
        spread_away_odds="EVEN",
        spread_home_odds=-120,
        away_moneyline="",
        home_moneyline="",
        total_line=150,
        over_odds=-115,
        under_odds=-105,
    )


class BoundSources(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.row = game()
        self.event = dict(
            id="1",
            season=dict(year=2027, type=2),
            date=self.row["start_time_utc"],
            status=dict(type=dict(name="STATUS_SCHEDULED", state="pre")),
            competitions=[
                dict(
                    neutralSite=False,
                    competitors=[
                        dict(homeAway=side, team=dict(location=name, id=tid))
                        for side, name, tid in [("away", "A", "2"), ("home", "B", "3")]
                    ],
                )
            ],
        )
        self.f = [None] * 54
        self.f[1] = "12/18/26"
        self.f[8], self.f[14] = "A", "B"
        self.f[52:] = [0.35, 0.65]

    def bind(self, day=DAY7, damage=False):
        stamp = f"{day}T17:49:10.123456+00:00"
        sources = manifest(day, stamp)
        sources[-1]["url"] = "https://barttorvik.com/2027_super_sked.json"
        for s in sources:
            content = (
                [self.f]
                if s["file"] == "trank.json"
                else dict(
                    events=[self.event]
                    if s["file"] == day.strftime("%Y%m%d.json")
                    else []
                )
            )
            raw = json.dumps(content).encode()
            s["sha256"] = hashlib.sha256(raw).hexdigest()
            (self.path / s["file"]).write_bytes(raw + (b" " if damage else b""))
        (self.path / "manifest.json").write_text(json.dumps(sources))
        with patch.object(receipts, "datetime") as clock:
            clock.now.return_value = NOW.replace(day=day.day)
            return receipts.bind([self.row], self.path, day)

    def test_valid_live_and_timestamp_precision(self):
        self.bind()
        self.assertEqual(self.row["trank_away"], 0.35)
        self.assertEqual(self.row["provider_date"], "2026-12-18T17:49:10.123456+00:00")
        self.assertEqual(self.row["block_reason"], "")

    def test_no_same_day_archive_or_mislabeled_week(self):
        with self.assertRaises(ValueError):
            check_sources(manifest(), now=NOW, day=DAY, archive=True)
        self.event["date"] = self.row["start_time_utc"] = "2026-12-21T22:00:00Z"
        self.row["game_date"] = str(DAY)
        self.bind(DAY)
        self.assertIn("uncertified", self.row["block_reason"])

    def test_neutral_reverse_uses_pasted_orientation(self):
        self.row.update(away_team="B", home_team="A", away_id="3", home_id="2")
        with self.assertRaisesRegex(ValueError, "orientation"):
            self.bind()
        self.event["competitions"][0]["neutralSite"] = self.row["neutral_site"] = True
        self.bind()
        self.assertEqual(self.row["trank_away"], 0.65)

    def test_canceled_and_postponed(self):
        for typ in ("STATUS_CANCELED", "STATUS_POSTPONED", "STATUS_IN_PROGRESS"):
            self.event["status"]["type"]["name"] = typ
            self.bind()
            self.assertTrue(self.row["block_reason"])
            self.assertFalse(self.row["provider_date"])

    def test_forecast_must_match_day_and_direction(self):
        for i, v in [(1, "12/19/26"), (14, "A"), (52, 0.9), (24, 1)]:
            old = self.f[i]
            self.f[i] = v
            self.bind()
            self.assertFalse(self.row["provider_date"])
            self.f[i] = old

    def test_changed_bytes(self):
        with self.assertRaisesRegex(ValueError, "Changed receipt"):
            self.bind(damage=True)

    def test_changed_id(self):
        self.event["id"] = "4"
        with self.assertRaisesRegex(ValueError, "changed"):
            self.bind()

    def test_expired_and_naive_forecast(self):
        self.bind()
        for ts in ("2026-12-18T21:00:00", self.row["start_time_utc"]):
            self.assertFalse(
                delivery.forecast_status(dict(self.row, provider_date=ts)).startswith(
                    "Pre-tip"
                )
            )

    def test_bad_and_unpaired_lines(self):
        delivery.validate_board([self.row])
        for k, v in [
            ("home_spread", -3),
            ("home_moneyline", 120),
            ("under_odds", "NaN"),
            ("total_line", 0),
            ("tip", "3:30 PM"),
        ]:
            with self.assertRaises(ValueError):
                delivery.validate_board([dict(self.row, **{k: v})])

    def test_no_future_cash(self):
        with self.assertRaisesRegex(ValueError, "History cutoff"):
            delivery.apply_history(
                {}, dict(span=(None, None, None, NOW, True)), None, None, [self.row]
            )

    def test_bad_score_timestamps(self):
        for ts in [
            "",
            "2026-12-18T17:30:00",
            "2999-01-01T00:00:00Z",
            self.row["start_time_utc"],
        ]:
            result = validate_pregame.audit([dict(self.row, scoring_timestamp_utc=ts)])
            self.assertIn("INVALID_SCORING_TIMESTAMP_UTC", result[0]["reasons"])

    def test_blocked_delivery_has_one_revision(self):
        self.bind()
        self.row["block_reason"] = "Missing frozen input"
        rows = []
        for market, sides in [
            ("Spread", ["Away", "Home"]),
            ("Moneyline", ["Away", "Home"]),
            ("Total", ["Over", "Under"]),
        ]:
            for side in sides:
                for model in ("V4", "V5"):
                    row = [None] * 30
                    row[:5] = ["4:00 PM", "A / B", market, side, "A -3"]
                    row[7] = model
                    row[15] = "BLOCKED"
                    row[24] = "ESPN_1"
                    rows.append(row)
        p = dict(
            boardDate=str(DAY7),
            cashAsOf="earlier archive",
            cashAttribution="Unavailable",
            allContracts=rows,
            headers=list(range(30)),
            provenance=[],
        )
        delivery.deliver(p, [self.row], self.path / "x.xlsx", None, {})
        html = (self.path / "x.html").read_text(encoding="utf8")
        self.assertIn('View:["All rows","Positive EV"]', html)
        self.assertIn(p["revision"], html)
        self.assertEqual(p["matchBoard"][0][3:9], [-3, 100, 3, -120, None, None])
        self.assertEqual(p["positiveSignals"], [])
        self.assertEqual(p["receipts"][0][3], self.row["provider_date"])
        self.assertEqual(json.loads((self.path / "x.json").read_bytes()), p)
        self.assertEqual(
            len((self.path / "x.positive.csv").read_text().splitlines()), 1
        )

    def test_export_requires_sealed_report(self):
        cmd = [
            sys.executable,
            str(OP / "export_board.py"),
            str(self.path),
            "--data-root",
            str(self.path),
            "--legacy-cohorts",
            "--output",
            str(self.path / "x.xlsx"),
        ]
        for report, reason in [
            (None, "report.json"),
            ({}, "Unsealed"),
            ({"hashes": {"board.csv": "bad"}}, "Scoring files changed"),
        ]:
            if report is not None:
                (self.path / "report.json").write_text(json.dumps(report))
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn(reason, res.stderr)
