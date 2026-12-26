"""Only sealed win forecasts can price pregame moneylines, with zero allocation."""
import json
import os
import shutil
from io import BytesIO
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HAS_MODELS = bool(find_spec("numpy") and find_spec("scipy"))
if HAS_MODELS:
    from gambling.betsheets.ncaafb import morning_challenger as w8
    from gambling.betsheets.ncaafb import morning_phases as daily
    from gambling.betsheets.ncaafb.morning_view import panel


@unittest.skipUnless(HAS_MODELS, "model dependencies")
class MorningOutlook(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.seal = "2026-12-20T17:56:59Z"
        self.start = "2026-12-21T16:00:00Z"
        self.row = dict(event_id="1", espn_id="2", matchup="A <3 @ B",
                        start_utc=self.start, matchup_status="CONFIRMED")
        self.event = dict(id="2", date=self.start, competitions=[dict(competitors=[
            dict(homeAway="away", id="3"), dict(homeAway="home", id="4")])])
        self.schedule = dict(state="pre", start=self.start)
        self.frozen = dict(self.row, away_id="3", home_id="4", status="FORECAST",
                           active_win=".45", active_margin="-1.25")
        self.info = dict(sealed=self.seal, model_sha256="params", feature_cutoff=self.seal,
                         files={"forward.csv": "digest"})
        self.receipt = dict(selection_utc="2026-12-21T13:00:00Z")
        self.loaded = (self.receipt, [self.row]*10, None, None, None, None, {"2": self.schedule})

    def run_view(self):
        (self.root / "espn_bowls.json").write_text(json.dumps(dict(events=[self.event])))
        return w8.projections(self.root, self.root, self.loaded)

    def test_isolated_game(self):
        with patch.object(w8, "study", return_value=(self.info, {"2": self.frozen})):
            games, meta = self.run_view()
        g, = games
        self.assertEqual((g["Away win"], g["Home win"], g["Away margin"]), (.45, .55, -1.25))
        self.assertEqual((g["production"], meta["forecasts"]), ("NO", 1))
        self.assertFalse({"ev", "full_kelly", "adjusted_kelly", "cash_pnl"} & g.keys())
        html = panel(games, meta)
        self.assertIn("A &lt;3 @ B", html)
        self.assertIn("Away win 45.00%", html)
        self.assertIn("Away margin -1.25 pts", html)

    def test_moneyline_only_and_quote_boundaries(self):
        with patch.object(w8, "study", return_value=(self.info, {"2": self.frozen})):
            game, = self.run_view()[0]
        ref = dict(self.row, period="Full Game", market="Moneyline", side="Away", selection="A <3",
                   line="", odds="+150", quote_id="q", status_reason="Original ML eligibility not met",
                   cash_pnl="9", ev="1", p_win="1", adjusted_kelly="1")
        q = dict(live="0", physical_game="1", quote_status="OFFERED_PREGAME", event_id="1",
                 price_id="q", market_id="m", outcome_id="o", quote_source="Bovada",
                 start_utc=self.start, snapshot_as_of_utc="2026-12-21T12:00:00Z",
                 received_utc="2026-12-21T12:00:01Z")
        def row(ref=ref, q=q, game=game):
            return daily.challenger_row(ref, q, game, self.receipt["selection_utc"], "2026-12-21T13:01:00Z")
        away = row()
        self.assertEqual((away["p_win"], away["p_push"], away["p_loss"]), (.45, 0, .55))
        self.assertAlmostEqual(away["ev"], .125)
        self.assertAlmostEqual(away["full_kelly"], .125 / 1.5)
        self.assertEqual((away["adjusted_kelly"], away["cash_pnl"], away["production"]), (0, "", "NO"))
        home = row(dict(ref, side="Home", selection="B", odds="-200"))
        self.assertAlmostEqual(home["ev"], -.175)
        self.assertEqual(home["p_win"], .55)
        for blocked in (row(q=dict(q, live="1")), row(q=dict(q, price_id="")),
                        row(q=dict(q, snapshot_as_of_utc="2026-12-19T00:00:00Z")),
                        row(q=dict(q, received_utc="2026-12-21T13:00:01Z")),
                        row(game=dict(game, **{"Source status": "BLOCKED_REPEAT_POSTSEASON"})),
                        row(dict(ref, odds="nan")), row(dict(ref, selection="B")),
                        row(dict(ref, market="Spread")), row(dict(ref, market="Total")),
                        row(dict(ref, status_reason="MISSING_OR_INCONSISTENT_PAIR"))):
            self.assertEqual(blocked["numeric_score_status"], "UNSCORED")
            self.assertEqual((blocked["ev"], blocked["p_win"], blocked["adjusted_kelly"]), ("", "", ""))

    def test_blocked_fixtures(self):
        def check(expected):
            with patch.object(w8, "study", return_value=(self.info, {"2": self.frozen})):
                games, meta = self.run_view()
            g, = games
            self.assertEqual(g["Source status"], "BLOCKED_" + expected)
            self.assertEqual(meta["forecasts"], 0)
            self.assertTrue(all(g[k] is None for k in ("Away win", "Home win", "Away margin")))
        self.receipt["selection_utc"] = "2026-12-20T13:00:00Z"
        check("BEFORE_SEAL")
        self.receipt["selection_utc"] = self.start
        check("SCHEDULE")
        self.receipt["selection_utc"] = self.seal
        self.schedule["state"] = "post"
        check("SCHEDULE")
        self.schedule["state"] = "pre"
        self.event["date"] = "2026-12-21T16:05:00Z"
        check("SCHEDULE")
        self.event["date"] = self.start
        self.frozen.update(away_id="4", home_id="3")
        check("TEAM_ORDER")
        self.frozen.update(away_id="3", home_id="4", status="BLOCKED_REPEAT_POSTSEASON")
        check("REPEAT_POSTSEASON")
        self.row["event_id"] = "relisted"
        check("IDENTITY")
        self.row["espn_id"] = "other"
        check("OUTSIDE_COHORT")

    def test_unavailable_and_modified_study(self):
        folder = self.root / w8.FOLDER
        folder.mkdir()
        for expected in ("FileNotFoundError", "ValueError"):
            games, meta = self.run_view()
            self.assertEqual(meta["error"], expected)
            self.assertEqual(games[0]["Source status"], "BLOCKED_MISSING_OR_INVALID_STUDY")
            self.assertIsNone(games[0]["Away win"])
            (folder / "receipt.json").write_text("{}")

    @unittest.skipUnless(os.environ.get("NCAAFB_DATA"), "private original and locked inputs")
    def test_frozen_game_parity(self):
        data = Path(os.environ["NCAAFB_DATA"])
        root = data / "daily/NCAAFB"
        run = root / "2026-12-20/20261220T135033Z_24fd1e67"
        loaded = daily.report.load_run(run, data / "captures")
        games, meta = w8.projections(root, run, loaded)
        self.assertEqual({g["Source status"] for g in games}, {"BLOCKED_BEFORE_SEAL"})
        # Simulate a later selection in memory, never alter or republish the historical board.
        trial = (dict(loaded[0], selection_utc="2026-12-21T13:00:00Z"), *loaded[1:])
        games, meta = w8.projections(root, run, trial)
        self.assertEqual((meta["forecasts"], meta["blocked"]), (31, 4))
        fixed = {r["espn_id"]: r for r in daily.p6.read(root / w8.FOLDER / "forward.csv")}
        for g in games:
            f = fixed.pop(g["espn_id"], None)
            if f is None:
                self.assertEqual(g["Source status"], "BLOCKED_REPEAT_POSTSEASON")
            else:
                self.assertEqual(g["Away win"], float(f["active_win"]))
                self.assertEqual(g["Away margin"], float(f["active_margin"]))
        self.assertFalse(fixed)

    @unittest.skipUnless(os.environ.get("NCAAFB_DATA"), "private daily ledger and frozen forecasts")
    def test_outlook_and_prices_side_by_side(self):
        from openpyxl import load_workbook
        from gambling.config import Paths

        paths = Paths(Path(os.environ["NCAAFB_DATA"]))
        root = paths.data_dir / "daily/NCAAFB"
        source = root / "2026-12-20/20261220T135033Z_24fd1e67"
        old = json.loads((source / "daily_betsheet/receipt.json").read_bytes())
        run = self.root / source.name
        shutil.copytree(source, run, ignore=shutil.ignore_patterns("daily_betsheet"))
        original = w8.projections

        def later(root, run, loaded):
            # Advance only the outlook's test clock. Replay prices at their real archived time.
            trial = (dict(loaded[0], selection_utc="2026-12-21T13:00:00Z"), *loaded[1:])
            return original(root, run, trial)

        with patch.object(daily.report, "now", return_value=old["score_utc"]), \
                patch.object(w8, "projections", side_effect=later):
            daily.publish_daily(paths, run)
        out = run / "daily_betsheet"
        from gambling.betsheets.ncaafb import cash_view
        self.assertEqual(daily.p6.sha(out / "coverage.csv"), old["files"]["coverage.csv"])
        for name in ("all.csv", "positive_ev.csv"):
            # Recreate the pre-cash schema and compare its byte hash with the frozen receipt.
            legacy = daily.p6.read(out / name)
            for row in legacy:
                for field in (*cash_view.HEADERS, cash_view.CASH_STATUS):
                    row.pop(field)
            daily.write_csv(self.root / name, legacy)
            self.assertEqual(daily.p6.sha(self.root / name), old["files"][name])
        games = json.loads((out / "complete_export.json").read_bytes())["reports"][w8.TITLE]
        self.assertEqual(len(games), 35)
        html = (out / "betsheet.html").read_text(encoding="utf-8")
        self.assertIn("Postseason challenger · 31 of 35 games", html)
        board = json.loads(html.split("data-source>")[1].split("</script>")[0])
        self.assertEqual(sum("Postseason challenger · Away win" in row["details"][-1]
                             for row in board["rows"]), 31 * 22)
        book = load_workbook(BytesIO((out / "standardized_betsheet.xlsx").read_bytes()), read_only=True)
        try:
            for cells, game in zip(list(book[w8.TITLE].values)[1:], games, strict=True):
                for value, key in zip(cells[2:5], ("Away win", "Home win", "Away margin")):
                    self.assertAlmostEqual(value, game[key], places=12)
        finally:
            book.close()
