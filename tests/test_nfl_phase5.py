"""Offline checks for NFL reconciliation and scheduled evidence."""
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
from itertools import product

from gambling.core.quotes import SIDES
from gambling.pipeline.nfl import SHEET_RELEASES
from scripts.verify_nfl_run import check_rows
from scripts.verify_nfl_schedule import check, inspect_log, slots


class NFLChecks(unittest.TestCase):
    def setUp(self):
        self.q = [dict(event_id="1", market=m, side=s, quote_id=m+s, line=None, american_odds=-110,
                       quote_as_of_utc="2026-12-18T12:00:00Z") for m in SIDES for s in SIDES[m]]
        self.rows = [dict(q, model_release_id=rid, model_status="EVALUATED", status="PASS", release_role="SHADOW")
                     for q, rid in product(self.q, SHEET_RELEASES)]

    def test_overlay_refresh_without_mutating_snapshot(self):
        import json
        import tempfile
        from scripts.verify_nfl_run import write_overlay
        from gambling.pipeline.nfl_view import render
        from tests.test_nfl_phase4 import board
        rows = board()
        r = rows[0]
        identity = ("NFL:2026-W15:R", r["quote_id"], r["model_release_id"], r["market"], r["side"],
                    None, float(r["american_odds"]))
        links = dict(link_run_id=2, accounts_run_id=3, statuses={identity: "BET · exact"}, cash={})
        saved = dict(run=identity[0], pipeline="gambling.pipeline.nfl/4")
        with tempfile.TemporaryDirectory() as temp, patch("scripts.verify_nfl_run.verify_saved", return_value=saved), \
                patch("scripts.verify_nfl_run.read", return_value=rows), \
                patch("gambling.pipeline.nfl_view.linked_accounts", return_value=links):
            folder = Path(temp) / "daily"
            folder.mkdir()
            source = folder / "betsheet_interactive.html"
            original = render(rows, None)
            source.write_text(original, encoding="utf-8")
            output = Path(temp) / "review.html"
            write_overlay(folder, Path(temp), output)
            payload, _ = json.JSONDecoder().raw_decode(output.read_text(encoding="utf-8").split("const data=", 1)[1])
            self.assertEqual(sum(x["Bet status"] == "BET · exact" for x in payload["rows"]), 1)
            self.assertEqual(source.read_text(encoding="utf-8"), original)
            with self.assertRaises(ValueError):
                write_overlay(folder, Path(temp), source)
            with self.assertRaises(FileExistsError):
                write_overlay(folder, Path(temp), output)

    def test_exact_release_population(self):
        self.assertEqual(check_rows(self.q, self.rows, 1)["rows"], 24)
        self.rows[-1] = self.rows[0]
        with self.assertRaises(ValueError):
            check_rows(self.q, self.rows)

    def test_authorized_conditional_integer_lines(self):
        from datetime import datetime
        from gambling.scoring.sheet import Authority
        from scripts.verify_nfl_run import verify_authority
        for market, line in (("Spread", 3), ("Total", 44)):
            rows = [dict(x) for x in self.rows]
            quotes = [dict(x) for x in self.q]
            r = next(x for x in rows if x["market"] == market)
            for x in quotes + rows:
                if x["quote_id"] == r["quote_id"]:
                    x["line"] = str(line)
            r.update(status="PRODUCTION_QUALIFIED", model_status="CONDITIONAL_SCORED",
                     probability_basis="CONDITIONAL_DECISIVE", action_class="QUALIFIED",
                     quote_status="OFFERED_PREGAME", release_role="CHAMPION", release_scoring_authority="TRUE",
                     release_wager_authorized="TRUE", original_tier="A", model_action="BET",
                     ev="0.05", full_kelly="0.055", adjusted_kelly="")
            history = Authority([dict(release_id=r["model_release_id"], effective_from_utc="2026-12-01",
                                      role="CHAMPION", scoring_authority=True, wagering_authorized=True)])
            with self.subTest(market=market):
                check_rows(quotes, rows)
                verify_authority([r], [dict(r, nfl_qualification="Production-qualified")], history,
                                 datetime.fromisoformat("2026-12-18T13:00:00Z"))

    def test_false_production(self):
        r = next(r for r in self.rows if r["market"] == "Moneyline")
        r.update(status="PRODUCTION_QUALIFIED", action_class="QUALIFIED", release_scoring_authority="True",
                 model_status="SCORED", quote_status="OFFERED_PREGAME")
        for role, permitted, status in (("SHADOW", True, "SCORED"), ("CHALLENGER", True, "SCORED"),
                                        ("CHAMPION", False, "SCORED"), ("CHAMPION", True, "CONDITIONAL_SCORED")):
            r.update(release_role=role, release_wager_authorized=str(permitted), model_status=status)
            with self.subTest(role=role), self.assertRaisesRegex(ValueError, "unauthorized"):
                check_rows(self.q, self.rows)

    def test_changed_price(self):
        self.rows[0]["american_odds"] = -115
        with self.assertRaises(ValueError):
            check_rows(self.q, self.rows)

    def test_special_days(self):
        self.assertEqual(len(slots(date(2026, 12, 19))), 3)
        self.assertEqual(len(slots(date(2026, 12, 22))), 1)

    def test_setting_file_timetable_from_december_23(self):
        """Owner setting 2026-12-22: 7:30 AM CT only, regular season only (scripts/betsheet_schedule.json)."""
        for day in (date(2026, 12, 23), date(2026, 12, 25), date(2026, 12, 26), date(2026, 12, 27), date(2027, 1, 10)):
            self.assertEqual([s.strftime("%H:%M") for s in slots(day)], ["07:30"], day)
        self.assertEqual(slots(date(2027, 1, 11)), [])

    def test_scheduled_proof_requires_every_slot(self):
        end = date(2026, 12, 24)
        records = []
        for i in range(7):
            for slot in slots(end - timedelta(days=i)):
                stamp = (slot + timedelta(hours=6, minutes=1)).strftime("%Y%m%dT%H%M%SZ")
                records.append(f"==== {slot:%a %m/%d/%Y %H:%M:%S}.00 NFL scheduled ====\n"
                               f"NFL 2026-W15 run {stamp} (test)\n"
                               f"recorded NFL:2026-W15:{stamp}: 24 sheet rows\n"
                               f"pinned NFL_LIVE_{stamp}_2026-W15: 7 pins\nexit 0\n")
        full = "".join(records)
        runs, issues = inspect_log(full, end)
        self.assertFalse(issues)
        self.assertEqual(len(runs), 13)   # 12/18-12/22 game-day triggers, then 7:30 AM only
        for bad in (full + records[0], "".join(records[1:]), full.replace("exit 0", "exit 2", 1),
                    full.replace("pinned", "absent", 1),
                    full.replace(" NFL scheduled ", " NFL manual ", 1),
                    full.replace(" NFL scheduled ", " NFL ", 1),
                    full.replace("20261218T133100Z", "20261217T133100Z"),
                    full.replace("20261218T133100Z", "20261219T133100Z")):
            self.assertTrue(inspect_log(bad, end)[1])
        # Runs from the nfl/5 runtime pin the model-only view (NFL_LIVE_MO_<run>_<week>, C23); both names count.
        mo = full.replace("pinned NFL_LIVE_", "pinned NFL_LIVE_MO_")
        self.assertFalse(inspect_log(mo, end)[1])
        self.assertTrue(inspect_log(mo.replace("pinned NFL_LIVE_MO_", "pinned NFL_OTHER_", 1), end)[1])

    def test_model_only_pins_must_equal_the_rebuilt_view(self):
        from scripts import verify_nfl_run as v
        import hashlib
        view = {"files": {"betsheet.csv": b"a", "manifest_model_only.json": b"b"}}
        good = [(n, hashlib.sha256(d).hexdigest()) for n, d in view["files"].items()]
        with patch("gambling.modeldata.nfl_exchange.build_view", return_value=view):
            v.verify_model_only_pins(Path("."), good)
            for bad in (good[:1], good + good[:1], [(good[0][0], "0" * 64), good[1]]):
                with self.assertRaises(ValueError):
                    v.verify_model_only_pins(Path("."), bad)

    def test_archive_must_match_logged_identity(self):
        pair = ("2026-W15", "20261218T133100Z")
        result = dict(run="NFL:2026-W15:20261217T133100Z", source="PUBLIC_FEED_CAPTURE",
                      pipeline="gambling.pipeline.nfl/4")
        with patch.object(Path, "read_text", return_value=""), patch.object(Path, "is_file", return_value=True), \
                patch("scripts.verify_nfl_schedule.inspect_log", side_effect=lambda *_: ([pair], [])), \
                patch("scripts.verify_nfl_schedule.verify_saved", return_value=result):
            report = check(Path("."), date(2026, 12, 18))
            self.assertEqual(report["status"], "REVIEW_REQUIRED")
            self.assertIn("identity", report["issues"][0])
            result["run"] = "NFL:" + ":".join(pair)
            result.update(commit="a"*40, dirty=[])
            for sha in (None, "b"*40):
                self.assertEqual(check(Path("."), date(2026, 12, 18), sha)["status"], "REVIEW_REQUIRED")
            self.assertEqual(check(Path("."), date(2026, 12, 18), "a"*40)["status"], "READY_FOR_OWNER_REVIEW")


class ReviewedRevision(unittest.TestCase):
    """Decision 2026-12-26: with --commit MAIN each run may use its own clean commit if it is reviewed main code."""

    def test_main_mode_accepts_clean_commits_in_this_checkouts_history(self):
        import subprocess
        from scripts.verify_nfl_schedule import MAIN, reviewed_revision
        head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        parent = subprocess.run(["git", "rev-parse", "HEAD~1"], capture_output=True, text=True).stdout.strip()
        for sha in (head, parent):
            self.assertTrue(reviewed_revision(dict(commit=sha, dirty=[]), MAIN, Path("data")), sha)
        self.assertFalse(reviewed_revision(dict(commit=head, dirty=["x.py"]), MAIN, Path("data")))      # dirty
        self.assertFalse(reviewed_revision(dict(commit="f" * 40, dirty=[]), MAIN, Path("data")))       # unknown
        self.assertFalse(reviewed_revision(dict(commit=head[:12], dirty=[]), MAIN, Path("data")))      # not full
        # The single-commit rule is unchanged.
        self.assertTrue(reviewed_revision(dict(commit=head, dirty=[]), head, Path("data")))
        self.assertFalse(reviewed_revision(dict(commit=parent, dirty=[]), head, Path("data")))
        self.assertFalse(reviewed_revision(dict(commit=head, dirty=[]), None, Path("data")))


class DailyChecks(unittest.TestCase):
    """morning_nfl.bat runs these after each scheduled run (2026-12-23)."""

    def test_latest_sealed_run_is_chosen_by_run_id(self):
        import tempfile
        from scripts.verify_nfl_run import latest_run
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for week, run in (("2026-W16", "20261222T133110Z"), ("2026-W16", "20261223T133100Z"),
                              ("2026-W17", "20261229T133100Z"), ("2026-W15", "20261218T133100Z")):
                folder = root / "daily/NFL" / week / run
                folder.mkdir(parents=True)
                if run != "20261229T133100Z":        # unsealed folders are ignored
                    (folder / "run_archive.json").write_text("{}")
            self.assertEqual(latest_run(root).name, "20261223T133100Z")
            with self.assertRaises(SystemExit):
                latest_run(root / "empty")

    def test_through_accepts_a_date_or_yesterday(self):
        from scripts.verify_nfl_schedule import _day
        self.assertEqual(_day("2026-12-29"), date(2026, 12, 29))
        self.assertIsInstance(_day("yesterday"), date)
