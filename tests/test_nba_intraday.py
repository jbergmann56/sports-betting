import unittest
from gambling.pipeline.nba_identity import reconcile
from gambling.pipeline.nba_intraday import compare


class Identity(unittest.TestCase):
    def test_keys_and_scores_preserved(self):
        raw = [dict(game_key="a", date="2026-11-08", away="LA Clippers", home="Miami Heat", away_score="91"),
               dict(game_key="b", date="2026-11-09", home="Los Angeles Clippers", away="Utah Jazz")]
        derived, changes = reconcile(raw)
        self.assertEqual(raw[0]["away"], "LA Clippers")
        self.assertEqual(derived[0], dict(raw[0], away="Los Angeles Clippers"))
        self.assertEqual(len(changes), 1)
        for conflict in (dict(raw[1], date=raw[0]["date"]), dict(raw[1], game_key="a"),
                         dict(raw[1], away="LA Clippers")):
            with self.assertRaises(ValueError):
                reconcile([raw[0], conflict])


class Movement(unittest.TestCase):
    def test_market_and_model_boundaries(self):
        q = dict(event_id="1", market="Spread", side="Away", line="-2", american_odds="-110",
                 quote_as_of_utc="2026-12-18T17:00:00Z", start_time_utc="2026-12-19T00:00:00Z",
                 model_release_id="r4", away="A", home="B", quote_status="OFFERED_PREGAME",
                 ev="0.02", research_ev="", quote_id="a")
        newer = dict(q, quote_id="b", american_odds="-115", ev="-0.01", quote_as_of_utc="2026-12-18T18:00:00Z")
        def one(**kw):
            return compare([q], [dict(newer, **kw)])[0]
        self.assertAlmostEqual(one()["ev_change_pp"], -3)
        self.assertEqual(one()["signal"], "REMOVED")
        self.assertEqual(one(line="-3")["movement"], "LINE_CHANGED")
        self.assertEqual(one(quote_as_of_utc=q["quote_as_of_utc"])["movement"], "STALE")
        self.assertEqual(one(quote_status="NOT_OFFERED")["movement"], "UNAVAILABLE")
        self.assertEqual(one(ev="", research_ev=".03")["ev_change_pp"], None)
        self.assertEqual(compare([q], [])[0]["movement"], "OFF_BOARD")
        self.assertEqual(len(compare([q], [dict(newer, model_release_id="r3")])), 2)


class Refresh(unittest.TestCase):
    def test_no_substitution_or_certification_writes(self):
        from pathlib import Path
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import patch
        from gambling.pipeline import nba_intraday as n
        from gambling.config import Paths
        for ok in (False, True):
            with self.subTest(ok=ok), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                cap = root / "capture"
                cap.mkdir()
                (cap / "quotes.csv").write_text("sport,event_id,start_utc,live\n")
                run = SimpleNamespace(run_dir=cap, run_id="capture", ok=ok)
                with patch.object(n, "capture_bpi", return_value=None), patch.object(n, "fetch_board", return_value=run), patch.object(n.cli, "main", return_value=0) as ingest, \
                        patch.object(n, "run_nba_board") as score:
                    self.assertEqual(n.refresh(Paths(root)), 0 if ok else 1)
                    score.assert_not_called()
                    self.assertEqual(ingest.call_count, int(ok))
                report = next(root.glob("reports/nba-intraday/*"))
                self.assertEqual(n.verify(report)["status"], "INTACT")
                self.assertFalse((root / "logs/morning.log").exists())

    def test_prior_skips_pasted_and_rejects_broken_seal(self):
        import json
        import tempfile
        from pathlib import Path
        from gambling.pipeline import nba_intraday as n
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day = "2026-12-18"
            def source(run, kind):
                folder = root / n.RUNS / day / run / "slates" / day
                folder.mkdir(parents=True)
                (folder / "manifest.json").write_text(json.dumps({"inputs": {"board": {"source_kind": kind}}}))
                n.seal(folder)
                return folder
            original = source("01", "PUBLIC_FEED_CAPTURE")
            source("02", "USER_PASTED")
            self.assertEqual(n.previous(root, day, "03"), original)
            (original / "manifest.json").write_text("{}")
            with self.assertRaises(n.PipelineError):
                n.previous(root, day, "03")

class OfficialIdentity(unittest.TestCase):
    def test_mismatch_is_blocked(self):
        import sqlite3
        import tempfile
        from pathlib import Path
        from contextlib import closing
        from gambling.pipeline.nba_identity import crosscheck
        rows = [dict(date="2026-11-13", away="Oklahoma City Thunder", home="Los Angeles Clippers",
                     away_score=112, home_score=113)]
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "fixture.sqlite"
            with closing(sqlite3.connect(db)) as c:
                c.execute("CREATE TABLE official_game_results(sport,game_date,away_team,home_team,away_score,home_score,away_id,home_id)")
                c.execute("INSERT INTO official_game_results VALUES ('NBA','2026-11-13','Oklahoma City Thunder','LA Clippers',112,113,'25','12')")
                c.commit()
                self.assertEqual(crosscheck(rows, db)["espn_id_12"], 1)
                with self.assertRaises(ValueError):
                    crosscheck([dict(rows[0], home_score=110)], db)
                c.execute("UPDATE official_game_results SET home_id='13'")
                c.commit()
                with self.assertRaises(ValueError):
                    crosscheck(rows, db)


class PregameCutoff(unittest.TestCase):
    def setUp(self):
        from datetime import datetime
        import tempfile
        from pathlib import Path
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.now = datetime.fromisoformat("2026-12-19T23:00:04+00:00")
        self.future = dict(sport="NBA", event_id="next", market_id="m", outcome_id="o",
                           price_id="p", live="0", quote_status="OFFERED_PREGAME",
                           snapshot_as_of_utc="2026-12-19T22:57:11+00:00",
                           start_utc="2026-12-20T00:00:00+00:00")
        self.started = dict(self.future, event_id="por", start_utc="2026-12-19T23:00:00+00:00")

    def select(self, *rows):
        import csv
        from gambling.pipeline import nba_intraday as n
        src = self.folder / "quotes.csv"
        with src.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.future))
            writer.writeheader()
            writer.writerows(rows)
        before = src.read_bytes()
        report = {}
        path = n.pregame_input(src, self.folder, self.now, report)
        self.assertEqual(src.read_bytes(), before)
        return n.read(path), report

    def test_tip_boundary_and_live_event_excluded_before_scoring(self):
        rows, report = self.select(self.started, dict(self.started, price_id="p2"), self.future,
                                   dict(self.future, event_id="exact", start_utc=self.now.isoformat()),
                                   dict(self.future, event_id="early", live="1"),
                                   dict(self.future, event_id="early", live="0"))
        self.assertEqual(rows, [self.future])
        self.assertEqual(report["excluded_events"], {"por": "STARTED", "exact": "STARTED", "early": "LIVE"})
        self.assertEqual(report["excluded_rows"], 5)

    def test_started_only(self):
        self.assertEqual(self.select(self.started)[0], [])

    def test_unavailable_side_preserved(self):
        missing = dict(self.future, quote_status="NOT_OFFERED", price_id="")
        self.assertEqual(self.select(self.started, self.future, missing)[0], [self.future, missing])

    def test_unknown_tip_or_id_not_silently_removed(self):
        from gambling.pipeline import nba_intraday as n
        for key in ("start_utc", "event_id"):
            with self.subTest(key=key), self.assertRaises(n.PipelineError):
                self.select(dict(self.future, **{key: ""}))

    def test_refresh_hands_the_capture_board_time_to_espn_bpi(self):
        """The scored quotes are a filtered copy in the report folder, so the BPI chronology reference (our Bovada
        request time) must come from the capture's own manifest (2026-12-27: the 4:30 PM run had no BPI at all)."""
        import csv
        import json
        from types import SimpleNamespace
        from unittest.mock import patch
        from gambling.config import Paths
        from gambling.pipeline import nba_intraday as n
        root = self.folder / "bpi"
        root.mkdir()
        with (root / "quotes.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.future))
            writer.writeheader()
            writer.writerow(dict(self.future, snapshot_as_of_utc="2026-12-19T22:59:50+00:00"))
        (root / "manifest.json").write_text(json.dumps({"started_utc": "2026-12-19T22:59:55+00:00"}))
        cap = SimpleNamespace(run_dir=root, ok=True, run_id="bpi", config=SimpleNamespace(max_age_seconds=900))
        fake = {"run_id": "r", "run_dir": str(root), "dates_not_scored": {}}
        with patch.object(n, "capture_bpi", return_value=None), patch.object(n, "fetch_board", return_value=cap), \
                patch.object(n.cli, "main", return_value=0), patch.object(n, "run_nba_board", return_value=fake) as score, \
                patch.object(n, "write_changes", return_value={}), patch.object(n.cli, "_report_nba_run", return_value=0), \
                patch.object(n, "datetime", wraps=n.datetime) as clock:
            clock.now.return_value = self.now
            self.assertEqual(n.refresh(Paths(root)), 0)
        kw = score.call_args.kwargs
        self.assertEqual(kw["espn_bpi_root"], Paths(root).captures)
        self.assertEqual(kw["espn_bpi_board_started"], "2026-12-19T22:59:55+00:00")

    def test_refresh_relinks_before_scoring(self):
        """Import day: the 4:30 PM run relinks (as the 7:00 run does) before it scores, so its cash is current."""
        import csv
        import json
        from types import SimpleNamespace
        from unittest.mock import MagicMock, patch
        from gambling.config import Paths
        from gambling.pipeline import nba_intraday as n
        root = self.folder / "relink"
        root.mkdir()
        with (root / "quotes.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.future))
            writer.writeheader()
            writer.writerow(dict(self.future, snapshot_as_of_utc="2026-12-19T22:59:50+00:00"))
        (root / "manifest.json").write_text(json.dumps({"started_utc": "2026-12-19T22:59:55+00:00"}))
        cap = SimpleNamespace(run_dir=root, ok=True, run_id="relink", config=SimpleNamespace(max_age_seconds=900))
        fake = {"run_id": "r", "run_dir": str(root), "dates_not_scored": {}}
        order = MagicMock()
        order.links.return_value, order.score.return_value = 0, fake
        with patch.object(n, "capture_bpi", return_value=None), patch.object(n, "fetch_board", return_value=cap), \
                patch.object(n.cli, "main", return_value=0), patch.object(n.cli, "_refresh_links", order.links), \
                patch.object(n, "run_nba_board", order.score), \
                patch.object(n, "write_changes", return_value={}), patch.object(n.cli, "_report_nba_run", return_value=0), \
                patch.object(n, "datetime", wraps=n.datetime) as clock:
            clock.now.return_value = self.now
            self.assertEqual(n.refresh(Paths(root)), 0)
        self.assertEqual([c[0] for c in order.mock_calls], ["links", "score"])

    def test_refresh_no_started_games_or_invalid_upcoming_prices(self):
        import csv
        import json
        from types import SimpleNamespace
        from unittest.mock import patch
        from gambling.config import Paths
        from gambling.pipeline import nba_intraday as n
        for name, overrides, expected in (
            ("past", None, "NO_PREGAME"),
            ("missing", {"price_id": ""}, "BLOCKED"),
            ("stale", {"snapshot_as_of_utc": "2026-12-19T22:40:00+00:00"}, "BLOCKED"),
            ("future", {"snapshot_as_of_utc": "2026-12-19T23:00:10+00:00"}, "BLOCKED"),
            ("unavailable", {"quote_status": "NOT_OFFERED"}, "NO_PRICES"),
        ):
            with self.subTest(name=name):
                root = self.folder / name
                root.mkdir()
                with (root / "quotes.csv").open("w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=list(self.future))
                    writer.writeheader()
                    writer.writerow(self.started)
                    if overrides is not None:
                        writer.writerow(dict(self.future, **overrides))
                cap = SimpleNamespace(run_dir=root, ok=True, run_id=name,
                                      config=SimpleNamespace(max_age_seconds=900))
                with patch.object(n, "capture_bpi", return_value=None), patch.object(n, "fetch_board", return_value=cap), patch.object(
                        n.cli, "main", return_value=0), patch.object(n, "run_nba_board") as score, patch.object(
                        n, "datetime", wraps=n.datetime) as clock:
                    clock.now.return_value = self.now
                    self.assertEqual(n.refresh(Paths(root)), int(expected == "BLOCKED"))
                    score.assert_not_called()
                report = next(root.glob("reports/nba-intraday/*"))
                self.assertEqual(n.verify(report)["status"], "INTACT")
                self.assertEqual(json.loads((report / "report.json").read_bytes())["status"], expected)
