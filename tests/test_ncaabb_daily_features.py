import hashlib
import importlib.util
import json
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from gambling.betsheets.ncaabb_operational import daily_features, delivery, receipts
from gambling.betsheets.ncaabb_operational.daily_features import (
    SEASON_START,
    build,
    season_week,
)
from tests.test_ncaabb_intake import ESPN

DAY = date(2026, 12, 3)  # inferred week 5
DAY8 = date(2026, 12, 21)  # inferred week 8
TRANK = "https://barttorvik.com/2027_super_sked.json"
TEAMS = {
    "Alpha": "1",
    "Beta": "2",
    "Gamma": "3",
    "Delta": "4",
    "Omega": "5",
    "Zeta": "6",
    "Minor": "9",
}
PRIOR = {
    "1": (5.0, 2.0, -1.0),
    "2": (-3.0, -1.0, 2.0),
    "3": (1.0, 0.5, 0.25),
    "4": (0.0, 0.0, 0.0),
    "6": (2.0, 1.0, -1.0),
}
HAS_NUMPY = importlib.util.find_spec("numpy") is not None


def team(name, conference=True):
    out = dict(id=TEAMS[name], location=name)
    if name != "Minor" and conference:
        out["conferenceId"] = "7"
    return out


def event(eid, tip, away, home, score=None, neutral=False, no_conf=()):
    done = score is not None
    competitors = []
    for i, (side, name) in enumerate((("away", away), ("home", home))):
        c = dict(homeAway=side, team=team(name, name not in no_conf))
        if done:
            c["score"] = str(score[i])
        competitors.append(c)
    return dict(
        id=eid,
        date=tip,
        season=dict(year=2027, type=2),
        status=dict(
            type=dict(
                name="STATUS_FINAL" if done else "STATUS_SCHEDULED",
                state="post" if done else "pre",
                completed=done,
            )
        ),
        competitions=[dict(neutralSite=neutral, competitors=competitors)],
    )


def quote(away, home):
    return dict(away_team=away, home_team=home, tip_local=None)


class DailyFeatures(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.prior = self.root / "prior.csv"
        self.write_prior(PRIOR)

    def write_prior(self, prior, extra=""):
        lines = ["team_id,srs,osrs,def_allowance,league_baseline_per_team"]
        lines += [f"{t},{s},{o},{d},70" for t, (s, o, d) in prior.items()]
        self.prior.write_text("\n".join(lines) + "\n" + extra, encoding="utf-8")

    def sources(self, day, events, skip=()):
        path = self.root / "sources"
        path.mkdir(exist_ok=True)
        captured = f"{day}T17:50:00Z"
        manifest = []
        for n in range((day - SEASON_START).days + 2):
            name = (SEASON_START + timedelta(days=n)).strftime("%Y%m%d.json")
            if name in skip:
                continue
            raw = json.dumps(dict(events=events.get(name, []))).encode()
            (path / name).write_bytes(raw)
            manifest.append(
                dict(
                    file=name,
                    captured=captured,
                    url=ESPN.format(name[:8]),
                    sha256=hashlib.sha256(raw).hexdigest(),
                )
            )
        (path / "trank.json").write_bytes(b"[]")
        manifest.append(
            dict(
                file="trank.json",
                captured=captured,
                url=TRANK,
                sha256=hashlib.sha256(b"[]").hexdigest(),
            )
        )
        (path / "manifest.json").write_text(json.dumps(manifest))
        return path

    def early_events(self, neutral=False):
        return {
            "20261120.json": [
                event("10", "2026-11-20T23:00:00Z", "Alpha", "Beta", (70, 60))
            ],
            "20261125.json": [
                event("11", "2026-11-25T23:00:00Z", "Minor", "Alpha", (50, 90))
            ],
            "20261126.json": [event("12", "2026-11-26T23:00:00Z", "Beta", "Gamma")],
            "20261203.json": [
                event("100", "2026-12-04T01:00:00Z", "Alpha", "Beta", neutral=neutral),
                event("101", "2026-12-04T02:30:00Z", "Omega", "Zeta"),
            ],
        }

    def archive(self, events, quotes, day=DAY, skip=()):
        return build(
            day,
            quotes,
            self.sources(day, events, skip),
            self.prior,
            "archive",
            now=datetime(2026, 12, 28, tzinfo=timezone.utc),
        )

    def test_week_inference_anchored_on_first_scheduled_game_november_first(self):
        self.assertEqual(daily_features.SEASON_START, date(2026, 11, 1))
        self.assertFalse(hasattr(daily_features, "WEEK1"))
        self.assertEqual(season_week(date(2026, 11, 1)), 1)
        self.assertEqual(season_week(date(2026, 11, 7)), 1)
        self.assertEqual(season_week(date(2026, 11, 8)), 2)
        self.assertEqual(season_week(date(2026, 12, 19)), 7)
        self.assertEqual(season_week(date(2026, 12, 20)), 8)
        self.assertEqual(season_week(DAY8), 8)
        with self.assertRaisesRegex(ValueError, "precedes"):
            season_week(date(2026, 10, 31))

    def test_week8_cutover_and_28_day_cutoff_on_december_twentieth(self):
        # Dec 19 is still the frozen Early prior; Dec 20 is the first established day.
        early = self.archive(self.early_events(), [], day=date(2026, 12, 19))
        self.assertEqual(early, [])
        (row,) = self.archive(
            {"20261220.json": [event("300", "2026-12-21T01:00:00Z", "Alpha", "Beta")]},
            [quote("Alpha", "Beta")],
            day=date(2026, 12, 20),
        )
        self.assertEqual(row["season_week"], 8)
        self.assertIn("week 8", row["block_reason"])  # archive stays fail-closed

    @unittest.skipUnless(HAS_NUMPY, "numpy required for the ridge solve")
    def test_inferred_dec20_week8_cutoff_includes_nov21_and_excludes_nov22(self):
        day = date(2026, 12, 20)
        self.assertEqual(day - timedelta(days=daily_features.LAG_DAYS), date(2026, 11, 21))
        prior = dict(PRIOR)
        prior["4"] = (0.0, 0.0, 0.0)
        self.write_prior(prior)
        events = {
            "20261121.json": [
                event("10", "2026-11-21T23:00:00Z", "Alpha", "Beta", (70, 60))
            ],
            "20261122.json": [
                event("11", "2026-11-22T23:00:00Z", "Gamma", "Delta", (70, 60))
            ],
            "20261220.json": [
                event("200", "2026-12-21T01:00:00Z", "Alpha", "Beta"),
                event("201", "2026-12-21T02:00:00Z", "Gamma", "Delta"),
            ],
        }
        a, g = build(
            day,
            [quote("Alpha", "Beta"), quote("Gamma", "Delta")],
            self.sources(day, events),
            self.prior,
            "inferred",
            now=datetime(2026, 12, 20, 18, tzinfo=timezone.utc),
        )
        self.assertEqual((a["season_week"], a["block_reason"]), (8, ""))
        self.assertNotEqual(a["away_srs_slope_28d"], "")  # Nov 21 final is <= cutoff
        self.assertIn("slope (away)", g["block_reason"])  # Nov 22 final is after cutoff
        self.assertIn("slope (home)", g["block_reason"])

    def test_archive_early_uses_prior_and_masks_slopes(self):
        rows = self.archive(
            self.early_events(), [quote("Alpha", "Beta"), quote("Omega", "Zeta")]
        )
        a, b = rows
        self.assertEqual(
            (a["game_id"], a["espn_game_id"], a["season"], a["game_date"]),
            ("ESPN_100", "100", 2027, "2026-12-03"),
        )
        self.assertEqual((a["tip"], a["neutral_site"]), ("7:00 PM", False))
        self.assertEqual(a["start_time_utc"], "2026-12-04T01:00:00+00:00")
        self.assertEqual((a["season_week"], a["block_reason"]), (5, ""))
        self.assertEqual(
            (a["rating_asof_date"], a["rating_max_result_date"]),
            ("2026-10-31", "2026-04-07"),
        )
        self.assertEqual((a["away_id"], a["home_id"]), ("1", "2"))
        self.assertEqual((a["away_games_before"], a["home_games_before"]), (1, 1))
        self.assertEqual(a["away_srs_pregame"], a["away_prior_srs"])
        self.assertEqual(a["home_def_allowance_pregame"], 2.0)
        self.assertEqual((a["away_srs_slope_28d"], a["home_srs_slope_28d"]), ("", ""))
        self.assertEqual(a["prior_scoring_baseline_per_team"], 70.0)
        self.assertTrue(a["pregame_no_future_results"] and a["d1_vs_d1"])
        self.assertEqual(b["block_reason"], "Missing frozen prior rating (away)")
        self.assertFalse(b["d1_vs_d1"])
        self.assertEqual((b["away_srs_pregame"], b["home_srs_pregame"]), ("", 2.0))

    def test_rows_bind_to_the_same_receipts(self):
        rows = self.archive(self.early_events(), [quote("Alpha", "Beta")])
        with patch.object(receipts, "datetime") as clock:
            clock.now.return_value = datetime(2026, 12, 10, tzinfo=timezone.utc)
            audit = receipts.bind(rows, self.root / "sources", DAY, archive=True)
        self.assertEqual(rows[0]["block_reason"], "")
        self.assertEqual(audit["finals"]["10"]["status"], "FINAL")

    def test_neutral_reversal_keeps_pasted_orientation(self):
        with self.assertRaisesRegex(ValueError, "orientation"):
            self.archive(self.early_events(), [quote("Beta", "Alpha")])
        (row,) = self.archive(self.early_events(True), [quote("Beta", "Alpha")])
        self.assertEqual((row["away_id"], row["home_id"]), ("2", "1"))
        self.assertEqual(row["away_srs_pregame"], -3.0)

    def test_ambiguous_or_missing_events_refused(self):
        events = self.early_events()
        events["20261203.json"].append(
            event("102", "2026-12-04T03:00:00Z", "Alpha", "Beta")
        )
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            self.archive(events, [quote("Alpha", "Beta")])
        with self.assertRaisesRegex(ValueError, "No same-date"):
            self.archive(self.early_events(), [quote("Gamma", "Delta")])
        with self.assertRaisesRegex(ValueError, "Duplicate quote"):
            self.archive(
                self.early_events(), [quote("Alpha", "Beta"), quote("Alpha", "Beta")]
            )

    def test_history_must_be_complete_and_strictly_earlier(self):
        with self.assertRaisesRegex(ValueError, "Partial history"):
            self.archive(self.early_events(), [], skip={"20261115.json"})
        events = self.early_events()
        events["20261202.json"] = [
            event("13", "2026-12-03T07:00:00Z", "Gamma", "Delta", (1, 2))
        ]
        with self.assertRaisesRegex(ValueError, "same-day"):
            self.archive(events, [])
        events = self.early_events()
        events["20261121.json"] = events["20261120.json"]
        with self.assertRaisesRegex(ValueError, "Duplicate final"):
            self.archive(events, [])

    def test_archive_week8_blocked(self):
        events = {
            "20261221.json": [event("200", "2026-12-22T01:00:00Z", "Alpha", "Beta")]
        }
        (row,) = self.archive(events, [quote("Alpha", "Beta")], day=DAY8)
        self.assertEqual(row["season_week"], 8)
        self.assertIn("week 8", row["block_reason"])
        self.assertEqual((row["away_srs_pregame"], row["rating_asof_date"]), ("", ""))

    def test_official_rows_always_blocked(self):
        path = self.sources(DAY, self.early_events())
        now = datetime(2026, 12, 3, 18, tzinfo=timezone.utc)
        (row,) = build(
            DAY, [quote("Alpha", "Beta")], path, self.prior, "official", now=now
        )
        self.assertEqual(row["season_week"], "")
        self.assertIn("Official WEEK", row["block_reason"])
        self.assertEqual((row["away_srs_pregame"], row["away_games_before"]), ("", ""))
        self.assertFalse(row["pregame_no_future_results"])

    @unittest.skipUnless(HAS_NUMPY, "numpy required for the ridge solve")
    def test_inferred_week8_solves_ridge_graph_without_poisoning(self):
        prior = dict(PRIOR)
        prior["1"] = prior["2"] = (0.0, 0.0, 0.0)
        self.write_prior(prior)
        events = {
            "20261120.json": [
                event("10", "2026-11-20T23:00:00Z", "Alpha", "Beta", (70, 60))
            ],
            "20261201.json": [
                event("11", "2026-12-01T23:00:00Z", "Alpha", "Beta", (80, 60))
            ],
            "20261221.json": [
                event("200", "2026-12-22T01:00:00Z", "Alpha", "Beta"),
                event("201", "2026-12-22T02:00:00Z", "Gamma", "Delta"),
                event("202", "2026-12-22T03:00:00Z", "Omega", "Zeta"),
            ],
        }
        rows = build(
            DAY8,
            [quote("Alpha", "Beta"), quote("Gamma", "Delta"), quote("Omega", "Zeta")],
            self.sources(DAY8, events),
            self.prior,
            "inferred",
            now=datetime(2026, 12, 21, 18, tzinfo=timezone.utc),
        )
        a, g, o = rows
        self.assertEqual((a["block_reason"], a["season_week"]), ("", 8))
        self.assertEqual(
            (a["rating_asof_date"], a["rating_max_result_date"]),
            ("2026-12-21", "2026-12-01"),
        )
        self.assertEqual((a["away_games_before"], a["home_games_before"]), (2, 2))
        self.assertAlmostEqual(a["away_srs_pregame"], 10 / 3)
        self.assertAlmostEqual(a["home_srs_pregame"], -10 / 3)
        self.assertAlmostEqual(a["away_srs_slope_28d"], 10 / 3 - 10 / 7)
        self.assertAlmostEqual(a["away_osrs_pregame"], 10 / 9)
        self.assertAlmostEqual(a["away_def_allowance_pregame"], -20 / 9)
        self.assertIn("slope (away)", g["block_reason"])
        self.assertIn("slope (home)", g["block_reason"])
        self.assertIn("Missing frozen prior rating (away)", o["block_reason"])
        self.assertIn("slope (home)", o["block_reason"])

    def slate(self, *games):
        events = self.early_events()
        events["20261203.json"] = list(games)
        return events

    def test_current_game_requires_conference_ids_despite_prior(self):
        events = self.slate(
            event("100", "2026-12-04T01:00:00Z", "Alpha", "Beta", no_conf=("Beta",)),
            event("101", "2026-12-04T02:00:00Z", "Gamma", "Delta"),
            event("102", "2026-12-04T03:00:00Z", "Omega", "Zeta"),
        )
        pairs = (("Alpha", "Beta"), ("Gamma", "Delta"), ("Omega", "Zeta"))
        a, g, o = self.archive(events, [quote(*p) for p in pairs])
        self.assertEqual(a["block_reason"], "D1 conference not established (home)")
        self.assertFalse(a["d1_vs_d1"])
        self.assertEqual(a["home_prior_srs"], -3.0)
        self.assertEqual((a["away_srs_pregame"], a["home_srs_pregame"]), (5.0, ""))
        self.assertEqual((g["block_reason"], g["away_srs_pregame"]), ("", 1.0))
        self.assertTrue(g["d1_vs_d1"])
        # A team missing from the frozen prior keeps its own separate blocker.
        self.assertEqual(o["block_reason"], "Missing frozen prior rating (away)")

    def test_conflicting_same_date_team_identity_blocks_only_that_game(self):
        events = self.slate(
            event("100", "2026-12-04T01:00:00Z", "Alpha", "Beta"),
            event("101", "2026-12-04T02:00:00Z", "Alpha", "Gamma"),
            event("102", "2026-12-04T03:00:00Z", "Omega", "Zeta"),
        )
        a, o = self.archive(events, [quote("Alpha", "Beta"), quote("Omega", "Zeta")])
        self.assertEqual(
            a["block_reason"], "Conflicting same-date ESPN team identity (away)"
        )
        self.assertEqual((a["away_srs_pregame"], a["home_srs_pregame"]), ("", -3.0))
        self.assertEqual(o["block_reason"], "Missing frozen prior rating (away)")

    def test_invalid_espn_team_ids_refused(self):
        for bad in (None, "", " ", "1"):
            bad_event = event("100", "2026-12-04T01:00:00Z", "Alpha", "Beta")
            bad_event["competitions"][0]["competitors"][1]["team"]["id"] = bad
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "identity"):
                self.archive(self.slate(bad_event), [quote("Alpha", "Beta")])

    def test_truncated_espn_page_refused(self):
        events = self.early_events()
        events["20261110.json"] = [{}] * daily_features.ESPN_PAGE_LIMIT
        with self.assertRaisesRegex(ValueError, "truncated ESPN page"):
            self.archive(events, [quote("Alpha", "Beta")])
        events["20261110.json"] = []
        self.archive(events, [quote("Alpha", "Beta")])

    def test_delivery_subtitle_names_run_mode_with_history(self):
        cov = dict(first="2026-11-23", yearStart="2026-01-01")
        base = dict(runMode="Archive replay", cashAsOf="2026-12-02")
        self.assertEqual(
            delivery.subtitle(base, 2), "2 games · Research only • Archive replay"
        )
        text = delivery.subtitle(dict(base, comparisons=[]), 2, cov, True)
        self.assertEqual(
            text,
            "2 games · Research only • Archive replay • 4W from 2026-11-23"
            " • YTD from 2026-01-01 • Through 2026-12-02 • Week 8 uncertified",
        )
        self.assertEqual(delivery.subtitle({}, 1), "1 games · Research only")

    def test_unsupported_inputs_refused(self):
        with self.assertRaisesRegex(ValueError, "2027 season"):
            build(date(2027, 11, 10), [], self.root, self.prior, "inferred")
        with self.assertRaisesRegex(ValueError, "mode"):
            build(DAY, [], self.root, self.prior, "live")
        self.write_prior(PRIOR, extra="1,0,0,0,70\n")
        with self.assertRaisesRegex(ValueError, "duplicate team_id"):
            daily_features.read_prior(self.prior)


if __name__ == "__main__":
    unittest.main()
