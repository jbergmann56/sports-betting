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
                with patch.object(n, "fetch_board", return_value=run), patch.object(n.cli, "main", return_value=0) as ingest, \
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
