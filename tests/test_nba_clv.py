"""Offline regression fixtures for observed Bovada closes."""
import unittest
from datetime import datetime, timezone

from gambling.pipeline.nba_clv import compare

TIP = "2026-12-19T23:00:00+00:00"
AFTER = datetime(2026, 12, 19, 23, 1, tzinfo=timezone.utc)


def quote(minute, **changes):
    stamp = f"2026-12-19T22:{minute}:00+00:00"
    return dict(dict(event_id="1", market="Spread", side="Away", away="A", home="B",
                     selection="A", start_utc=TIP, line=4, odds_american=-110, price_id="p",
                     market_id="m", outcome_id="o", quote_id=str(minute), physical_game=1,
                     pregame_quote=1, period="Game", quote_status="OFFERED_PREGAME",
                     quote_captured_utc=stamp, received_utc=stamp, verified=True), **changes)


class Close(unittest.TestCase):
    def test_game_coverage_deduplicates_and_separates_disputes(self):
        from gambling.pipeline.nba_clv import game_coverage
        r = dict(source_kind="PUBLIC_FEED_CAPTURE", bookmaker="Bovada", event_id="A",
                 status="MATCHED", feed_status="NO_CONFLICT")
        rows = [r, r, dict(r, event_id="B", status="LINE_MOVED", feed_status="FEED_STATUS_CONFLICT"),
                dict(r, event_id="C", status="PENDING"), dict(r, event_id="D", status="OUTSIDE_CLOSE_WINDOW"),
                dict(r, event_id="E", source_kind="USER_PASTED")]
        self.assertEqual(game_coverage(rows), dict(public_games=4, pending=1, covered=2,
                                                  conflict_free=1, missing=["D"]))

    def test_last_by_observation_not_file_order(self):
        result = compare(quote(10), [quote(59, odds_american=-120), quote(56)], AFTER)
        self.assertEqual(result["status"], "MATCHED")
        self.assertAlmostEqual(result["implied_change_pp"], 2.164502, places=5)
        self.assertEqual(result["close_quote_id"], "59")

    def test_exact_boundary_delayed_and_stale(self):
        for row in [quote(57, received_utc=TIP), quote(57, quote_captured_utc=TIP),
                    quote(57, pregame_quote=0), quote(49), quote(58, price_id=""),
                    quote(57, verified=False), quote(57, side="Home"), quote(57, event_id="2"),
                    quote(57, away="Other"), quote(57, start_utc="2026-12-19T23:30:00+00:00")]:
            with self.subTest(row=row):
                self.assertNotIn("implied_change_pp", compare(quote(10), [row], AFTER))

    def test_changed_line_never_falls_back(self):
        result = compare(quote(10), [quote(54), quote(59, line=3.5)], AFTER)
        self.assertEqual(result["status"], "LINE_MOVED")
        self.assertEqual(result["points_better"], .5)
        self.assertNotIn("implied_change_pp", result)

    def test_total_direction(self):
        for side, diff in [("Over", 1), ("Under", -1)]:
            args = dict(market="Total", side=side, selection=side)
            self.assertEqual(compare(quote(10, line=220, **args), [quote(58, line=221, **args)],
                                     AFTER)["points_better"], diff)

    def test_unverified_or_suspended_latest_and_conflicts(self):
        for last in [quote(59, verified=False), quote(59, quote_status="SUSPENDED"),
                     quote(57, odds_american=105)]:
            self.assertNotIn("implied_change_pp", compare(quote(10), [quote(57), last], AFTER))

    def test_no_self_close_and_no_early_grade(self):
        self.assertNotIn("implied_change_pp", compare(quote(58), [quote(58)], AFTER))
        self.assertEqual(compare(quote(10), [quote(57)], datetime.fromisoformat(TIP).replace(hour=22))["status"],
                         "PENDING")

class FeedAudit(unittest.TestCase):
    def variant(self, live, minute, modified, batch="b", **extra):
        return dict(dict(batch_id=batch, variant=str(minute), live=live, state="ELIGIBLE",
                         snapshot_as_of_utc=quote(minute)["quote_captured_utc"],
                         last_modified_utc=quote(modified)["quote_captured_utc"]), **extra)

    def test_conflict_in_either_direction_and_clock_disagreement(self):
        from gambling.pipeline.nba_clv import feed_verdict
        for live in (True, False):
            pair = [self.variant(live, 55, 51), self.variant(not live, 56, 47)]
            for order in (pair, pair[::-1]):
                verdict = feed_verdict(order)
                self.assertEqual(verdict["feed_status"], "FEED_STATUS_CONFLICT")
                self.assertTrue(verdict["modification_order_disagrees"])

    def test_no_false_conflict_from_excluded_or_normal_transition(self):
        from gambling.pipeline.nba_clv import feed_verdict
        first = self.variant(False, 52, 51)
        for state in ("STALE", "LATE", "ABSENT"):
            ignored = self.variant(True, 56, 55, state=state)
            self.assertEqual(feed_verdict([first, ignored])["feed_status"], "SINGLE_SOURCE")
        later = self.variant(True, 56, 55, batch="later")
        self.assertEqual(feed_verdict([first, later])["feed_status"], "NO_CONFLICT")
        later["live"], first["live"] = False, True
        self.assertEqual(feed_verdict([later, first])["feed_status"], "FEED_STATUS_CONFLICT")

    def test_missing_or_untrusted_evidence_never_counts_as_clean(self):
        from gambling.pipeline.nba_clv import feed_verdict
        self.assertEqual(feed_verdict([])["feed_status"], "NO_EVIDENCE")
        pair = [self.variant(False, 52, 51), self.variant(True, 56, 55, state="UNVERIFIED")]
        self.assertEqual(feed_verdict(pair)["feed_status"], "UNVERIFIED")
        repeat = self.variant(False, 57, 52, batch="next", variant="52")
        self.assertEqual(feed_verdict([pair[0], repeat])["feed_status"], "SINGLE_SOURCE")

    def test_raw_event_identity_hash_and_times(self):
        import json
        import tempfile
        from pathlib import Path
        from gambling.pipeline.nba_clv import inspect_variant, sha
        tip = datetime.fromisoformat(TIP)
        with tempfile.TemporaryDirectory() as tmp:
            body = Path(tmp) / "league.body"
            event = dict(id="1", live=True, startTime=int(tip.timestamp()*1000),
                         lastModified=int(tip.timestamp()*1000)-240000,
                         competitors=[dict(name="A", home=False), dict(name="B", home=True)])
            body.write_text(json.dumps([dict(events=[event])]), encoding="utf8")
            attempt = dict(body_sha256=sha(body), batch_id="b", attempt_id="a", variant="v2_league",
                           outcome="OK", capture_dir=tmp, body_file=body.name, cdn_age_seconds=0,
                           url="https://www.bovada.lv/events", received_utc=quote(57)["received_utc"],
                           snapshot_as_of_utc=quote(57)["quote_captured_utc"])

            def check(**changes):
                return inspect_variant(dict(attempt, **changes), {"1": ("A", "B", tip)})["1"]

            self.assertEqual(check()["state"], "ELIGIBLE")
            self.assertTrue(check()["live"])
            self.assertEqual(check()["last_modified_utc"], quote(56)["received_utc"])
            self.assertEqual(check(received_utc=TIP)["state"], "LATE")
            self.assertEqual(check(snapshot_as_of_utc=quote(49)["received_utc"])["state"], "STALE")
            self.assertEqual(check(snapshot_as_of_utc=quote(50)["received_utc"])["state"], "ELIGIBLE")
            self.assertEqual(check(url="https://example.org/")["state"], "UNVERIFIED")
            body.write_text("[]", encoding="utf8")
            self.assertEqual(check()["state"], "UNVERIFIED")
            self.assertEqual(check(body_sha256=sha(body))["state"], "ABSENT")


class Tracking(unittest.TestCase):
    def test_timer(self):
        from gambling.pipeline.nba_clv import due
        row = dict(source_kind="PUBLIC_FEED_CAPTURE", bookmaker="Bovada", quote_status="OFFERED_PREGAME",
                   started_utc="2026-12-19T13:00:00+00:00", start_time_utc=TIP)
        before = AFTER.replace(hour=22, minute=57)
        self.assertEqual(due([row], before), (True, False))
        self.assertEqual(due([row], AFTER), (False, True))
        self.assertEqual(due([row], AFTER.replace(minute=5), AFTER), (False, False))
        self.assertEqual(due([row], AFTER.replace(minute=5), before), (False, True))
        self.assertEqual(due([dict(row, source_kind="USER_PASTED")], before), (False, False))

    def test_moneyline_and_quote_identity(self):
        from gambling.pipeline.nba_clv import grade
        base = dict(market="Moneyline", line=None, batch_id="b", attempt_id="a", url="url", body_sha256="sha")
        first = quote(10, **base)
        last = quote(58, **base, odds_american=110)
        row = dict(source_kind="PUBLIC_FEED_CAPTURE", bookmaker="Bovada", quote_status="OFFERED_PREGAME",
                   started_utc="2026-12-19T22:15:00+00:00", start_time_utc=TIP, selection="A",
                   quote_id="BOVADA:p", quote_as_of_utc=first["quote_captured_utc"], american_odds=-110,
                   line=None, away="A", home="B")
        self.assertLess(grade(row, [first, last], AFTER)["implied_change_pp"], 0)
        self.assertNotIn("implied_change_pp", grade(dict(row, quote_id="missing"), [first, last], AFTER))
        self.assertNotIn("implied_change_pp", grade(dict(row, source_kind="USER_PASTED"), [first, last], AFTER))

    def test_no_manual_capture_or_scoring(self):
        from unittest.mock import patch
        from gambling.pipeline import nba_clv as clv
        from gambling.config import Paths
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            paths = Paths(Path(tmp))
            paths.database.touch()
            with patch.object(clv, "originals", return_value=[]), patch.object(clv, "fetch_board") as fetch:
                self.assertEqual(clv.tick(paths), 0)
                fetch.assert_not_called()
                self.assertFalse(paths.captures.exists())

    def test_shared_final_sample_and_late_wake(self):
        from datetime import timedelta
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace
        from unittest.mock import patch
        from gambling.config import Paths
        from gambling.pipeline import nba_clv as clv
        tip = datetime.fromisoformat(TIP)
        row = dict(source_kind="PUBLIC_FEED_CAPTURE", bookmaker="Bovada", quote_status="OFFERED_PREGAME",
                   started_utc="2026-12-19T13:00:00+00:00", start_time_utc=TIP)
        for lead, oversleep, expected in [(480, 0, 1), (180, 0, 2), (180, 90, 1), (80, 0, 1)]:
            with self.subTest(lead=lead, oversleep=oversleep), TemporaryDirectory() as tmp:
                paths = Paths(Path(tmp))
                paths.database.touch()
                now = tip - timedelta(seconds=lead)
                def advance(seconds):
                    nonlocal now
                    now += timedelta(seconds=seconds + oversleep)
                runs = [SimpleNamespace(run_id=str(i), ok=True, run_dir=Path(str(i))) for i in range(2)]
                with patch.object(clv, "datetime", wraps=datetime) as clock, patch.object(
                        clv, "originals", side_effect=lambda db, d: [row, row] if d == tip.date() else []), patch.object(
                        clv, "fetch_board", side_effect=runs) as fetch, patch.object(
                        clv, "report") as write, patch("gambling.cli.main", return_value=0) as ingest, patch(
                        "time.sleep", side_effect=advance):
                    clock.now.side_effect = lambda tz: now
                    self.assertEqual(clv.tick(paths), 0)
                    self.assertEqual(fetch.call_count, expected)
                    self.assertEqual(ingest.call_count, expected)
                    self.assertEqual(write.call_count, expected)
                    if expected == 2:
                        self.assertEqual(now, tip - timedelta(seconds=75))
                        self.assertEqual(write.call_args.args[-1]["run_id"], "1")

    def test_resume_after_midnight_rechecks_only_unfinished_slate(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from gambling.config import Paths
        from gambling.pipeline import nba_clv as clv
        import json

        tip = datetime.fromisoformat("2026-12-22T03:30:00+00:00")
        resumed = tip.replace(hour=7)
        row = dict(source_kind="PUBLIC_FEED_CAPTURE", bookmaker="Bovada", quote_status="OFFERED_PREGAME",
                   started_utc="2026-12-21T23:00:05+00:00", start_time_utc=tip.isoformat())
        day = tip.astimezone(clv.CENTRAL).date()
        with TemporaryDirectory() as tmp:
            paths = Paths(Path(tmp))
            paths.database.touch()

            def snapshot(at):
                folder = paths.data_dir / "reports" / "nba-clv" / str(day) / at.strftime("%Y%m%dT%H%M%S%fZ")
                folder.mkdir(parents=True)
                path = folder / "report.json"
                path.write_text(json.dumps(dict(slate=str(day), checked_utc=at.isoformat())))
                clv.seal(folder)
                return path

            snapshot(tip.replace(minute=2))
            with patch.object(clv, "datetime", wraps=datetime) as clock, patch.object(
                    clv, "originals", side_effect=lambda db, d: [row] if d == day else []), patch.object(
                    clv, "fetch_board") as fetch, patch.object(clv, "report") as write:
                clock.now.return_value = resumed
                self.assertEqual(clv.tick(paths), 0)
                write.assert_called_once_with(paths, day, resumed, None)
                final = snapshot(resumed)
                clv.tick(paths)
                self.assertEqual(write.call_count, 1)
                final.write_text("{}")
                clv.tick(paths)
                self.assertEqual(write.call_count, 2)
                fetch.assert_not_called()
