import unittest
from datetime import date, datetime, timedelta, timezone

from gambling.betsheets.ncaabb_operational.intake import (
    check_sources,
    finals_as_of,
    required_files,
    validate_schedule,
)

ESPN = (
    "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/"
    "scoreboard?dates={}&groups=50&limit=1000"
)
TRANK = "https://barttorvik.com/trank.php?year=2027&json=1"
NOW = datetime(2026, 12, 21, 18, 0, tzinfo=timezone.utc)  # 12:00 America/Chicago
DAY = date(2026, 12, 21)


def entry(name, captured="2026-12-21T17:50:00Z", url=None, sha="a"):
    if url is None:
        url = TRANK if name == "trank.json" else ESPN.format(name[:8])
    return {"file": name, "captured": captured, "url": url, "sha256": (sha * 64)[:64]}


def manifest(day=DAY, captured="2026-12-21T17:50:00Z"):
    return [
        entry(name, captured, sha=str(i)) for i, name in enumerate(required_files(day))
    ]


def game(
    gid="401919213",
    away="150",
    home="2",
    tip="2026-12-22T01:00:00Z",
    status="pre",
    neutral=False,
):
    return {
        "espn_game_id": gid,
        "away_id": away,
        "home_id": home,
        "start_time_utc": tip,
        "status": status,
        "neutral_site": neutral,
    }


def obs(at, away, home, gid="401919213", source="20261221.json"):
    return {
        "espn_game_id": gid,
        "observed_at": at,
        "away_score": away,
        "home_score": home,
        "source": source,
    }


class LiveSources(unittest.TestCase):
    def test_valid_live_manifest_returns_aware_latest_cutoff(self):
        rows = manifest()
        rows[2]["captured"] = "2026-12-21T11:55:00-06:00"
        cutoff = check_sources(rows, now=NOW, day=DAY)
        self.assertIsNotNone(cutoff.tzinfo)
        self.assertEqual(cutoff, datetime(2026, 12, 21, 17, 55, tzinfo=timezone.utc))

    def test_required_window_is_previous_day_next_day_and_trank(self):
        self.assertEqual(
            required_files(date(2026, 12, 31)),
            ["20261230.json", "20261231.json", "20270101.json", "trank.json"],
        )

    def test_live_day_uses_chicago_calendar(self):
        late = datetime(
            2026, 12, 22, 3, 0, tzinfo=timezone.utc
        )  # still Dec 21 in Chicago
        self.assertEqual(
            check_sources(manifest(captured="2026-12-22T02:45:00Z"), now=late, day=DAY),
            datetime(2026, 12, 22, 2, 45, tzinfo=timezone.utc),
        )
        with self.assertRaisesRegex(ValueError, "not today"):
            check_sources(
                manifest(date(2026, 12, 22), "2026-12-22T02:45:00Z"),
                now=late,
                day=date(2026, 12, 22),
            )

    def test_missing_next_day_or_trank_is_rejected(self):
        for drop in ("20261222.json", "trank.json", "20261220.json"):
            with (
                self.subTest(drop=drop),
                self.assertRaisesRegex(ValueError, "missing required"),
            ):
                check_sources(
                    [e for e in manifest() if e["file"] != drop], now=NOW, day=DAY
                )

    def test_freshness_boundary_thirty_minutes(self):
        self.assertEqual(
            check_sources(manifest(captured="2026-12-21T17:30:00Z"), now=NOW, day=DAY),
            datetime(2026, 12, 21, 17, 30, tzinfo=timezone.utc),
        )
        with self.assertRaisesRegex(ValueError, "older than"):
            check_sources(manifest(captured="2026-12-21T17:29:59Z"), now=NOW, day=DAY)

    def test_single_stale_required_receipt_blocks_live(self):
        rows = manifest()
        rows[3]["captured"] = "2026-12-21T09:00:00Z"
        with self.assertRaisesRegex(ValueError, r"trank\.json"):
            check_sources(rows, now=NOW, day=DAY)

    def test_future_receipt_rejected(self):
        rows = manifest()
        rows[1]["captured"] = "2026-12-21T18:00:01Z"
        with self.assertRaisesRegex(ValueError, "after now"):
            check_sources(rows, now=NOW, day=DAY)

    def test_naive_malformed_and_missing_times_rejected(self):
        for bad in (
            "2026-12-21T17:50:00",
            "2026-12-21",
            "yesterday",
            "",
            None,
            1766339400,
        ):
            rows = manifest()
            rows[0]["captured"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check_sources(rows, now=NOW, day=DAY)

    def test_untrusted_now_and_day_types_rejected(self):
        with self.assertRaisesRegex(ValueError, "now"):
            check_sources(manifest(), now=NOW.replace(tzinfo=None), day=DAY)
        with self.assertRaisesRegex(ValueError, "datetime.date"):
            check_sources(manifest(), now=NOW, day=datetime(2026, 12, 21))
        with self.assertRaisesRegex(ValueError, "archive"):
            check_sources(manifest(), now=NOW, day=DAY, archive="yes")

    def test_duplicate_files_and_urls_rejected(self):
        rows = manifest()
        with self.assertRaisesRegex(ValueError, "duplicate manifest"):
            check_sources(rows + [dict(rows[0], sha256="f" * 64)], now=NOW, day=DAY)
        with self.assertRaisesRegex(ValueError, "duplicate source url"):
            check_sources(
                rows + [entry("20261219.json", url=rows[0]["url"])], now=NOW, day=DAY
            )

    def test_wrong_date_in_url_rejected(self):
        rows = manifest()
        rows[1]["url"] = ESPN.format("20261218")
        with self.assertRaisesRegex(ValueError, "does not match file date"):
            check_sources(rows, now=NOW, day=DAY)

    def test_wrong_endpoints_rejected(self):
        cases = {
            0: TRANK + "&espn=1",
            1: ESPN.format("20261221").replace("mens-college-basketball", "nba"),
            2: ESPN.format("20261222").replace("https", "http"),
            3: ESPN.format("20261219"),
        }
        for index, url in cases.items():
            rows = manifest()
            rows[index]["url"] = url
            with (
                self.subTest(index=index),
                self.assertRaisesRegex(ValueError, "endpoint|https"),
            ):
                check_sources(rows, now=NOW, day=DAY)
        rows = manifest()
        rows[1]["url"] = ESPN.format("20261221").replace("groups=50", "groups=56")
        with self.assertRaisesRegex(ValueError, "Division I"):
            check_sources(rows, now=NOW, day=DAY)

    def test_malformed_entries_and_hashes_rejected(self):
        bad_rows = [
            dict(manifest()[0], sha256="A" * 64),
            dict(manifest()[0], sha256="a" * 63),
            {k: v for k, v in manifest()[0].items() if k != "url"},
            dict(manifest()[0], extra=1),
            entry("20261341.json"),
            entry("scores.json"),
            "not-a-dict",
        ]
        for bad in bad_rows:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check_sources([bad] + manifest()[1:], now=NOW, day=DAY)
        with self.assertRaises(ValueError):
            check_sources([], now=NOW, day=DAY)

    def test_older_history_may_be_old_but_later_days_rejected(self):
        old = entry("20261201.json", "2026-12-02T09:00:00Z", sha="9")
        self.assertEqual(
            check_sources(manifest() + [old], now=NOW, day=DAY),
            datetime(2026, 12, 21, 17, 50, tzinfo=timezone.utc),
        )
        with self.assertRaisesRegex(ValueError, "after the required next-day"):
            check_sources(
                manifest() + [entry("20261223.json", sha="8")], now=NOW, day=DAY
            )


class ArchiveSources(unittest.TestCase):
    PAST = date(2026, 11, 30)

    def test_archive_replays_past_day_without_live_freshness(self):
        rows = manifest(self.PAST, "2026-11-30T16:00:00Z")
        with self.assertRaisesRegex(ValueError, "not today"):
            check_sources(rows, now=NOW, day=self.PAST)
        self.assertEqual(
            check_sources(rows, now=NOW, day=self.PAST, archive=True),
            datetime(2026, 11, 30, 16, 0, tzinfo=timezone.utc),
        )

    def test_archive_requires_coherent_snapshot(self):
        rows = manifest(self.PAST, "2026-11-30T16:00:00Z")
        rows[3]["captured"] = "2026-11-30T15:29:00Z"
        with self.assertRaisesRegex(ValueError, "archive snapshot"):
            check_sources(rows, now=NOW, day=self.PAST, archive=True)

    def test_archive_rejects_future_receipts_and_future_day(self):
        rows = manifest(self.PAST, "2026-11-30T16:00:00Z")
        rows[0]["captured"] = "2026-12-21T18:30:00Z"
        with self.assertRaisesRegex(ValueError, "after now"):
            check_sources(rows, now=NOW, day=self.PAST, archive=True)
        with self.assertRaisesRegex(ValueError, "must precede today"):
            check_sources(
                manifest(date(2026, 12, 23)),
                now=NOW,
                day=date(2026, 12, 23),
                archive=True,
            )


class Schedule(unittest.TestCase):
    CUTOFF = datetime(2026, 12, 21, 17, 50, tzinfo=timezone.utc)

    def test_maps_by_immutable_id_and_normalizes_utc(self):
        rows = [
            game(),
            game(
                "401919214", "57", "99", "2026-12-22T02:00:00+00:00", "postponed", True
            ),
        ]
        out = validate_schedule(rows, cutoff=self.CUTOFF)
        self.assertEqual(list(out), ["401919213", "401919214"])
        self.assertEqual(
            out["401919213"]["start_time_utc"], "2026-12-22T01:00:00+00:00"
        )
        self.assertEqual(out["401919214"]["status"], "postponed")
        self.assertTrue(out["401919214"]["neutral_site"])

    def test_duplicate_ids_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate espn_game_id"):
            validate_schedule([game(), game(away="57", home="99")], cutoff=self.CUTOFF)

    def test_changed_id_for_same_teams_and_tip_rejected(self):
        with self.assertRaisesRegex(ValueError, "changed id"):
            validate_schedule([game(), game("401919999")], cutoff=self.CUTOFF)
        prior = validate_schedule([game()], cutoff=self.CUTOFF)
        with self.assertRaisesRegex(ValueError, "changed id"):
            validate_schedule([game("401919999")], cutoff=self.CUTOFF, prior=prior)

    def test_home_away_swaps_rejected(self):
        with self.assertRaisesRegex(ValueError, "swap"):
            validate_schedule(
                [game(), game("401919999", away="2", home="150")], cutoff=self.CUTOFF
            )
        prior = validate_schedule([game()], cutoff=self.CUTOFF)
        with self.assertRaisesRegex(ValueError, "swapped"):
            validate_schedule(
                [game(away="2", home="150")], cutoff=self.CUTOFF, prior=prior
            )
        rescheduled = validate_schedule(
            [game(tip="2026-12-22T03:00:00Z")], cutoff=self.CUTOFF, prior=prior
        )
        self.assertEqual(
            rescheduled["401919213"]["start_time_utc"], "2026-12-22T03:00:00+00:00"
        )

    def test_started_games_rejected_by_status_or_tip(self):
        for row in (
            game(status="in"),
            game(status="post"),
            game(status="final"),
            game(tip="2026-12-21T17:50:00Z"),
            game(status="delayed", tip="2026-12-21T17:00:00Z"),
        ):
            with self.subTest(row=row), self.assertRaises(ValueError):
                validate_schedule([row], cutoff=self.CUTOFF)
        kept = validate_schedule(
            [game(status="canceled", tip="2026-12-21T17:00:00Z")], cutoff=self.CUTOFF
        )
        self.assertEqual(kept["401919213"]["status"], "canceled")

    def test_invalid_rows_rejected(self):
        bad_rows = [
            game(status="scheduled"),
            game(neutral="False"),
            game(tip="2026-12-22T01:00:00"),
            game(tip="2026-12-21T19:00:00-06:00"),
            game(home="150"),
            game(gid=401919213),
            game(gid="ESPN-1"),
            game(away=""),
            {k: v for k, v in game().items() if k != "neutral_site"},
        ]
        for row in bad_rows:
            with self.subTest(row=row), self.assertRaises(ValueError):
                validate_schedule([row], cutoff=self.CUTOFF)
        with self.assertRaisesRegex(ValueError, "cutoff"):
            validate_schedule([game()], cutoff=self.CUTOFF.replace(tzinfo=None))


class FinalsAsOf(unittest.TestCase):
    def test_score_correction_59_to_57_uses_latest_as_of_cutoff(self):
        snaps = [
            obs("2026-12-21T05:10:00Z", 70, 59),
            obs("2026-12-21T09:00:00-06:00", 70, 57, source="20261221b.json"),
        ]
        late = finals_as_of(
            snaps, cutoff=datetime(2026, 12, 21, 17, 50, tzinfo=timezone.utc)
        )["401919213"]
        self.assertEqual(
            (late["status"], late["away_score"], late["home_score"]), ("FINAL", 70, 57)
        )
        self.assertEqual([o["home_score"] for o in late["observations"]], [59, 57])
        early = finals_as_of(
            snaps, cutoff=datetime(2026, 12, 21, 6, 0, tzinfo=timezone.utc)
        )["401919213"]
        self.assertEqual((early["home_score"], len(early["observations"])), (59, 2))

    def test_conflicts_and_post_cutoff_only_games_are_not_resolved(self):
        cutoff = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)
        snaps = [
            obs("2026-12-21T05:00:00Z", 70, 59),
            obs("2026-12-21T05:00:00Z", 70, 59, source="dup"),
            obs("2026-12-21T06:00:00Z", 70, 57),
            obs("2026-12-21T06:00:00Z", 70, 58, source="other"),
            obs("2026-12-21T13:00:00Z", 61, 60, gid="401919214"),
        ]
        out = finals_as_of(snaps, cutoff=cutoff)
        self.assertEqual(
            (out["401919213"]["status"], out["401919213"]["home_score"]),
            ("CONFLICT", None),
        )
        self.assertEqual(out["401919214"]["status"], "NO_FINAL_AS_OF_CUTOFF")
        self.assertEqual(len(out["401919214"]["observations"]), 1)
        agree = finals_as_of(snaps[:2], cutoff=cutoff)["401919213"]
        self.assertEqual((agree["status"], agree["home_score"]), ("FINAL", 59))

    def test_malformed_observations_rejected(self):
        bad = [
            obs("2026-12-21T05:00:00", 70, 59),
            obs("2026-12-21T05:00:00Z", True, 59),
            obs("2026-12-21T05:00:00Z", 70, -1),
            obs("2026-12-21T05:00:00Z", 70, "59"),
            obs("2026-12-21T05:00:00Z", 70, 59, source=""),
            obs("2026-12-21T05:00:00Z", 70, 59, gid=""),
        ]
        for row in bad:
            with self.subTest(row=row), self.assertRaises(ValueError):
                finals_as_of([row], cutoff=NOW)
        with self.assertRaises(ValueError):
            finals_as_of(
                [obs("2026-12-21T05:00:00Z", 70, 59)], cutoff=NOW.replace(tzinfo=None)
            )


class EndToEnd(unittest.TestCase):
    def test_source_cutoff_gates_schedule_and_finals(self):
        cutoff = check_sources(manifest(), now=NOW, day=DAY)
        board = validate_schedule([game()], cutoff=cutoff)
        self.assertGreater(
            datetime.fromisoformat(board["401919213"]["start_time_utc"]), cutoff
        )
        with self.assertRaises(ValueError):
            validate_schedule(
                [game(tip=(cutoff - timedelta(minutes=1)).isoformat())], cutoff=cutoff
            )
        finals = finals_as_of(
            [obs("2026-12-21T05:10:00Z", 70, 59), obs("2026-12-21T17:51:00Z", 70, 57)],
            cutoff=cutoff,
        )
        self.assertEqual(finals["401919213"]["home_score"], 59)


if __name__ == "__main__":
    unittest.main()
