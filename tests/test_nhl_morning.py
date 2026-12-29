import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nhl import morning as mo, v11_state
from gambling.db.migrate import apply_migrations, connect
from gambling.modeldata.store import open_store


def state_db(path: Path, games, gs=()):
    con = sqlite3.connect(path)
    con.executescript(v11_state.SCHEMA)
    if gs is not None:
        con.executescript(v11_state.GS_SCHEMA)
    for d in games:
        con.execute("INSERT INTO games VALUES (?,?,?,?,?,?,?,?,?,?)", (d, "BOS", "TOR", 1, 2, "REG", "s", None, "x", "e"))
    for d in gs or ():
        con.execute("INSERT INTO gs_snapshots VALUES (?,?,?,?,?,?,?)", (d, "s" + d, "{}", "[]", "s", "e", None))
    con.commit()
    con.close()


class Morning(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_update_window_starts_after_last_game_or_at_ungraded_gs(self):
        db = self.root / "a.sqlite"
        state_db(db, ["2026-12-20", "2026-12-21"])
        self.assertEqual(mo.update_window(db, "2026-12-23"), "2026-12-22")
        self.assertIsNone(mo.update_window(db, "2026-12-22"))
        db2 = self.root / "b.sqlite"
        state_db(db2, ["2026-12-21"], gs=["2026-12-14", "2026-12-17"])
        self.assertEqual(mo.update_window(db2, "2026-12-23"), "2026-12-14")

    def test_head_checkpoint_is_the_unique_tip(self):
        gdb = self.root / "g.sqlite"
        con = connect(gdb)
        apply_migrations(con)
        con.close()
        store = open_store(gdb, migrate=False)
        try:
            with self.assertRaisesRegex(ValueError, "no NHL V11 state"):
                mo.head_checkpoint(store)
            s1 = self.root / "s1.sqlite"
            state_db(s1, ["2026-12-01"], gs=None)
            p = v11_state.register(store, s1, "t")["sha256"]
            s2 = self.root / "s2.sqlite"
            state_db(s2, ["2026-12-01", "2026-12-02"], gs=None)
            c = v11_state.register(store, s2, "t", p)["sha256"]
            self.assertEqual(mo.head_checkpoint(store), c)
        finally:
            store.con.close()

    def test_previous_run_picks_newest_complete_earlier_run(self):
        runs = self.root / "runs"
        for date, rid, status in (("2026-12-22", "20261222T130000Z", "COMPLETE_OFFLINE_RESEARCH"),
                                  ("2026-12-22", "20261222T223000Z", "FAILED"),
                                  ("2026-12-23", "20261223T130000Z", "COMPLETE_PARTIAL_OFFLINE_RESEARCH")):
            d = runs / date / rid / "capture" / "scored"
            d.mkdir(parents=True)
            (d / "paste_run_receipt.json").write_text(json.dumps({"status": status}))
        self.assertEqual(mo.previous_run(runs, "20261223T223000Z").parts[-3], "20261223T130000Z")
        self.assertEqual(mo.previous_run(runs, "20261223T130000Z").parts[-3], "20261222T130000Z")
        self.assertIsNone(mo.previous_run(runs, "20261222T000000Z"))

    def test_puckcast_spec_keeps_only_the_slate_and_names_the_endpoint(self):
        rows = [dict(game_date="2026-12-23", away_team="BOS", home_team="TOR", home_win_prob=0.55,
                     generated_at_utc="2026-12-23T12:00:00Z", model_version="v9"),
                dict(game_date="2026-12-24", away_team="NYR", home_team="NJD", home_win_prob=0.5,
                     generated_at_utc="2026-12-23T12:00:00Z", model_version="v9")]
        spec = mo.puckcast_spec(rows, "2026-12-23", "https://api.puckapi.example/get_predictions")
        self.assertEqual(spec["forecasts"], [{"away": "BOS", "home": "TOR", "market": "ML", "home_p": 0.55}])
        self.assertEqual(spec["source_url"], "https://puckcast.ai/predictions")
        self.assertIn("get_predictions", spec["source_kind"])


    def test_no_games_day_is_a_clean_exit(self):
        orig = mo.fetch_score
        mo.fetch_score = lambda day: json.dumps({"games": []}).encode()
        try:
            rc = mo.main(["--db", str(self.root / "missing.sqlite"), "--data-dir", str(self.root),
                          "--date", "2026-12-24"])
        finally:
            mo.fetch_score = orig
        self.assertEqual(rc, 0)
        (rec,) = self.root.glob("daily/NHL/runs/2026-12-24/*/morning_receipt.json")
        self.assertEqual(json.loads(rec.read_text())["status"], "NO_GAMES")

    def test_no_eligible_pregame_games_is_exit_zero(self):
        orig = mo.run
        mo.run = lambda a: {"run_id": "r", "date": "2026-12-27", "status": "NO_ELIGIBLE_PREGAME_GAMES"}
        try:
            self.assertEqual(mo.main(["--date", "2026-12-27"]), 0)
            mo.run = lambda a: {"run_id": "r", "date": "2026-12-27", "status": "FAILED", "error": "x"}
            self.assertEqual(mo.main(["--date", "2026-12-27"]), 1)
        finally:
            mo.run = orig

    def test_unreadable_schedule_does_not_short_circuit(self):
        orig = mo.fetch_score
        def boom(day):
            raise OSError("offline")
        mo.fetch_score = boom
        try:
            self.assertIsNone(mo.games_on("2026-12-26"))
        finally:
            mo.fetch_score = orig

if __name__ == "__main__":
    unittest.main()
