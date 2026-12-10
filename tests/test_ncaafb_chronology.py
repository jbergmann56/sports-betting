"""NCAAFB provisional chronology: ESPN observations onto the R13 schedule schema.

Unit cases use a synthetic three-week base. The integration case runs the real R13 base
schedule (inside the pinned archive, set NCAAFB_R13_ARCHIVE) with the committed browser
observations of 2026-12-10 and skips when the archive is absent.
"""
import contextlib
import csv
import hashlib
import io
import json
import os
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

from gambling import cli
from gambling.betsheets.ncaafb import chronology as ch
from gambling.betsheets.ncaafb import commands

FIXTURE = Path(__file__).parent / "fixtures" / "ncaafb" / "espn_browser_obs_w13_w15_20261210.tsv"
HEADER = ["game_id", "season", "week", "season_type", "season_type_id", "start_date", "completed", "neutral_site",
          "home_id", "home_team", "home_division", "home_conference", "home_points",
          "away_id", "away_team", "away_division", "away_conference", "away_points", "notes", "a", "h"]


def row(gid, week, start, away, aid, home, hid, done=False, ap="", hp=""):
    return dict(game_id=gid, season="2026", week=str(week), season_type="regular", season_type_id="2.0",
                start_date=start, completed="True" if done else "False", neutral_site="False",
                home_id=hid, home_team=home, home_division="fbs", home_conference="X", home_points=hp,
                away_id=aid, away_team=away, away_division="fbs", away_conference="X", away_points=ap,
                notes="", a=away.lower(), h=home.lower())


BASE = [
    row("101", 1, "2026-09-05T17:00:00.000Z", "Alpha", "1.0", "Bravo", "2.0", True, "10.0", "7.0"),
    row("102", 1, "2026-09-05T20:00:00.000Z", "Echo", "5.0", "Foxtrot", "6.0", True, "3.0", "24.0"),
    row("201", 2, "2026-09-12T17:00:00.000Z", "Charlie", "3.0", "Delta", "4.0"),
    dict(row("LOCAL_REVIEW:2026:2:echo:foxtrot", 2, "2026-09-12T23:00:00.000Z", "Echo", "", "Foxtrot", ""),
         away_id="", home_id=""),
]


def ev(eid, week, start, aid, hid, done=False, a=None, h=None, stype=2, season=2026, neutral=False, note=""):
    return ch.Event(eid, season, stype, week, start, done, neutral, aid, hid, a, h, note, ch.BROWSER, "test")


class ChronologyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.base = self.tmp / "base.csv"
        with self.base.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, HEADER, lineterminator="\n")
            w.writeheader()
            w.writerows(BASE)
        self.base_sha = hashlib.sha256(self.base.read_bytes()).hexdigest()

    def out_rows(self, path):
        with path.open(encoding="utf-8", newline="") as f:
            return {r["game_id"]: r for r in csv.DictReader(f)}

    def build(self, events, through="2026-09-20T00:00:00Z", name="out.csv"):
        return ch.build(self.base, events, through=through, output=self.tmp / name)

    def test_fills_final_corrects_kickoff_resolves_placeholder_appends_and_skips(self):
        events = [
            ev("201", 2, "2026-09-12T18:00:00Z", 3, 4, True, 21, 14),            # kickoff moved, final
            ev("301", 2, "2026-09-12T23:00:00Z", 5, 6, True, 17, 20),            # the placeholder
            ev("401", 3, "2026-09-26T17:00:00Z", 1, 3),                          # new regular, future
            ev("402", 3, "2026-09-26T17:00:00Z", 2, 999),                        # FCS opponent
            ev("403", 3, "2026-12-20T17:00:00Z", 1, 2, stype=3),                 # postseason
        ]
        receipt = self.build(events)
        rows = self.out_rows(self.tmp / "out.csv")
        self.assertEqual((rows["201"]["completed"], rows["201"]["away_points"], rows["201"]["home_points"]),
                         ("True", "21.0", "14.0"))
        self.assertEqual(rows["201"]["start_date"], "2026-09-12T18:00:00.000Z")
        self.assertIn("301", rows)
        self.assertNotIn("LOCAL_REVIEW:2026:2:echo:foxtrot", rows)
        self.assertEqual((rows["301"]["away_id"], rows["301"]["home_id"]), ("5.0", "6.0"))
        self.assertEqual((rows["401"]["completed"], rows["401"]["a"], rows["401"]["h"]), ("False", "alpha", "charlie"))
        self.assertEqual({s["event_id"]: s["reason"] for s in receipt["skipped"]},
                         {"402": "TEAM_NOT_IN_FBS_BASE", "403": "POSTSEASON_NOT_IN_REGULAR_CHRONOLOGY"})
        self.assertEqual(receipt["counts"], {"finals_applied": 2, "kickoffs_corrected": 1, "placeholders_resolved": 1,
                                             "placeholders_unresolved": 0, "appended": 1, "skipped": 2, "conflicts": 0})
        self.assertEqual((receipt["status"], receipt["production"], receipt["model_authority_changed"]),
                         (ch.STATUS, "NO", False))
        self.assertEqual(hashlib.sha256(self.base.read_bytes()).hexdigest(), self.base_sha)  # base untouched
        self.assertEqual(receipt["base_sha256"], self.base_sha)

    def test_untouched_rows_keep_their_bytes(self):
        self.build([ev("201", 2, "2026-09-12T17:00:00Z", 3, 4, True, 21, 14)])
        rows = self.out_rows(self.tmp / "out.csv")
        self.assertEqual(rows["101"], {k: v for k, v in BASE[0].items()})

    def test_finals_after_through_are_not_applied(self):
        receipt = self.build([ev("201", 2, "2026-09-12T17:00:00Z", 3, 4, True, 21, 14)], through="2026-09-12T16:00:00Z")
        self.assertEqual(self.out_rows(self.tmp / "out.csv")["201"]["completed"], "False")
        self.assertEqual(receipt["counts"]["finals_applied"], 0)

    def test_placeholder_needs_exact_kickoff(self):
        receipt = self.build([ev("301", 2, "2026-09-12T22:00:00Z", 5, 6)])
        self.assertEqual(receipt["counts"]["placeholders_resolved"], 0)
        self.assertEqual(receipt["placeholders_unresolved"][0]["candidates"], 0)
        # the unmatched observation is not appended next to the placeholder either: same week, same teams
        rows = self.out_rows(self.tmp / "out.csv")
        self.assertIn("LOCAL_REVIEW:2026:2:echo:foxtrot", rows)
        self.assertNotIn("301", rows)
        self.assertEqual(receipt["skipped"], [{"event_id": "301", "reason": "POSSIBLE_DUPLICATE_UNRESOLVED_IDENTITY"}])

    def test_conflicting_base_final_stops_and_writes_nothing(self):
        with self.assertRaises(ch.ChronologyError):
            self.build([ev("101", 1, "2026-09-05T17:00:00Z", 1, 2, True, 10, 8)])
        self.assertFalse((self.tmp / "out.csv").exists())

    def test_team_or_week_mismatch_stops(self):
        with self.assertRaises(ch.ChronologyError):
            self.build([ev("201", 2, "2026-09-12T17:00:00Z", 4, 3, True, 21, 14)])  # home/away swapped
        with self.assertRaises(ch.ChronologyError):
            self.build([ev("201", 3, "2026-09-12T17:00:00Z", 3, 4)], name="out2.csv")

    def test_tied_final_stops(self):
        with self.assertRaises(ch.ChronologyError):
            self.build([ev("201", 2, "2026-09-12T17:00:00Z", 3, 4, True, 14, 14)])

    def test_two_different_provider_finals_stop(self):
        with self.assertRaises(ch.ChronologyError):
            ch.merge([ev("201", 2, "2026-09-12T17:00:00Z", 3, 4, True, 21, 14),
                      ev("201", 2, "2026-09-12T17:00:00Z", 3, 4, True, 21, 17)])

    def test_later_non_final_view_keeps_the_final(self):
        merged = ch.merge([ev("201", 2, "2026-09-12T17:00:00Z", 3, 4, True, 21, 14),
                           ev("201", 2, "2026-09-12T17:00:00Z", 3, 4)])
        self.assertTrue(merged["201"].completed)

    def test_output_must_not_exist(self):
        (self.tmp / "out.csv").write_text("x")
        with self.assertRaises(FileExistsError):
            self.build([])

    def test_raw_scoreboard_and_database_source(self):
        body = json.dumps({"events": [{
            "id": "201", "date": "2026-09-12T17:00Z", "season": {"year": 2026, "type": 2}, "week": {"number": 2},
            "competitions": [{"neutralSite": False, "notes": [], "status": {"type": {"completed": True, "state": "post"}},
                              "competitors": [{"homeAway": "home", "team": {"id": "4"}, "score": "14"},
                                              {"homeAway": "away", "team": {"id": "3"}, "score": "21"}]}]}]}).encode()
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE espn_result_captures (capture_id TEXT, sport TEXT, url TEXT, requested_date TEXT, "
                    "retrieved_utc TEXT, body_sha256 TEXT, body_bytes INTEGER, body BLOB, collector TEXT)")
        con.execute("INSERT INTO espn_result_captures VALUES (?,?,?,?,?,?,?,?,?)",
                    ("c" * 64, "NCAAFB", "u", "2026-09-12", "2026-09-13T12:00:00+00:00",
                     hashlib.sha256(body).hexdigest(), len(body), body, "t"))
        events = ch.events_from_db(con)
        con.close()
        self.assertEqual(len(events), 1)
        e = events[0]
        self.assertEqual((e.event_id, e.week, e.away_id, e.home_id, e.away_score, e.home_score, e.evidence),
                         ("201", 2, 3, 4, 21, 14, ch.RAW))
        self.assertEqual(self.build(events)["counts"]["finals_applied"], 1)

    def test_committed_browser_observations_parse(self):
        events = ch.events_from_tsv(FIXTURE)
        self.assertEqual(len(events), 80)
        self.assertEqual({e.evidence for e in events}, {ch.BROWSER})
        weeks = {}
        for e in events:
            weeks[e.week] = weeks.get(e.week, 0) + 1
        self.assertEqual(weeks, {13: 69, 14: 10, 15: 1})
        self.assertEqual(sum(e.completed for e in events), 79)


class R13BaseIntegrationTests(unittest.TestCase):
    """Real R13 base schedule; needs the pinned archive (NCAAFB_R13_ARCHIVE)."""

    def setUp(self):
        path = os.environ.get("NCAAFB_R13_ARCHIVE")
        if not path or not Path(path).is_file():
            self.skipTest("set NCAAFB_R13_ARCHIVE to the pinned NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip")
        from gambling.betsheets.ncaafb.r13_bridge import verified_members
        files = verified_members(path)
        self.tmp = Path(tempfile.mkdtemp())
        self.base = self.tmp / "base.csv"
        self.base.write_bytes(files["data/feature_audit/cfb_retrospective_schedule.csv"])
        self.files = files

    def test_week13_finals_placeholders_and_championships(self):
        receipt = ch.build(self.base, ch.events_from_tsv(FIXTURE), through="2026-12-10T17:50:50Z",
                           output=self.tmp / "out.csv")
        self.assertEqual(receipt["base_sha256"], "70bf24aa20bba17e95c1821f0af1a04943374a1e13588d70a47e333d697c0f4d")
        self.assertEqual(receipt["counts"], {"finals_applied": 69, "kickoffs_corrected": 44, "placeholders_resolved": 4,
                                             "placeholders_unresolved": 0, "appended": 10, "skipped": 0, "conflicts": 0})
        self.assertEqual(sorted(p["event_id"] for p in receipt["placeholders_resolved"]),
                         ["401860926", "401860927", "401860928", "401860929"])
        self.assertEqual(receipt["output_sha256"], "7449aa865530951c5530d66dc065fb7b81f4b52a1fff826205cabe7880a022e9")

    def test_r13_feature_refresh_accepts_it_in_strict_mode(self):
        try:
            import pandas  # noqa: F401
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("model environment required")
        import sys
        ch.build(self.base, ch.events_from_tsv(FIXTURE), through="2026-12-10T17:50:50Z", output=self.tmp / "out.csv")
        root = self.tmp / "r13"
        for name, data in self.files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_bytes(data)
        sys.path.insert(0, str(root / "src"))
        try:
            from sports_platform.models.cfb_features import compute
            f, receipt = compute(self.tmp / "out.csv", 15, "2026-12-10T18:00:00Z", "2026-12-10T17:50:50Z")
        finally:
            sys.path.remove(str(root / "src"))
            for m in [m for m in sys.modules if m.startswith("sports_platform")]:
                del sys.modules[m]
        self.assertFalse(receipt["retrospective"])
        self.assertEqual(len(f), 387)
        army_navy = f[f.week == 15].iloc[0]
        self.assertEqual((army_navy.game_id, army_navy.a, army_navy.h), ("401862844", "navy", "army"))
        self.assertAlmostEqual(army_navy.z, 0.044357, places=6)
        self.assertAlmostEqual(army_navy.pfpa, 56.5, places=9)


class NcaafbCliGroupTests(unittest.TestCase):
    def test_tools_import_and_help(self):
        self.assertEqual(set(commands.TOOLS), {"chronology", "score", "r13", "ml"})
        for tool in commands.TOOLS:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(["ncaafb", tool, "--help"]), 0, tool)
            self.assertIn(f"python -m gambling ncaafb {tool}", out.getvalue(), tool)

    def test_chronology_through_the_cli(self):
        tmp = Path(tempfile.mkdtemp())
        base = tmp / "base.csv"
        with base.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, HEADER, lineterminator="\n")
            w.writeheader()
            w.writerows(BASE)
        obs = tmp / "obs.tsv"
        cols = ["event_id", "season", "season_type", "week", "start_utc", "state", "completed", "neutral", "away_id",
                "away_name", "away_score", "home_id", "home_name", "home_score", "note", "capture_date",
                "capture_text_sha256"]
        obs.write_text("\t".join(cols) + "\n" + "\t".join(
            ["201", "2026", "2", "2", "2026-09-12T17:00Z", "post", "true", "false", "3", "Charlie U", "21", "4",
             "Delta U", "14", "", "20260912", "0" * 64]) + "\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = cli.main(["ncaafb", "chronology", "--base", str(base), "--observations", str(obs),
                             "--through", "2026-09-13T00:00:00Z", "--output", str(tmp / "out.csv")])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())["counts"]["finals_applied"], 1)
        self.assertTrue((tmp / "out.csv.receipt.json").is_file())


if __name__ == "__main__":
    unittest.main()
