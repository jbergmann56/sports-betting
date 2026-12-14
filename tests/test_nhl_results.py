"""NHL results candidate dataset: quarantine rules, coverage report, staged registration."""
import tempfile
import unittest
from pathlib import Path

from gambling.db.migrate import apply_migrations, connect
from gambling.modeldata import gate, nhl_results as nr
from gambling.modeldata.store import open_store

HEAD = "date,away,home,away_goals,home_goals,outcome,source\n"
GOOD = [
    "2026-10-01,AAA,BBB,3,2,REG,https://api-web.nhle.com/x",
    "2026-10-01,CCC,DDD,1,2,OT,https://statsnext.com/nhl/games",
    "2026-10-01,EEE,FFF,4,1,REG,https://statsnext.com/nhl/games",
    "2026-10-03,AAA,DDD,5,2,REG,https://statsnext.com/nhl/games",
    "2026-10-03,BBB,CCC,2,3,SO,https://statsnext.com/nhl/games",
    "2026-10-03,EEE,GGG,0,1,REG,https://statsnext.com/nhl/games",
]


def csv_bytes(rows):
    return (HEAD + "\n".join(rows) + "\n").encode()


class NhlResults(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        db = Path(self.tmp.name) / "g.sqlite"
        con = connect(db)
        apply_migrations(con)
        con.close()
        self.store = open_store(db, migrate=False)
        self.db = db

    def tearDown(self):
        self.store.con.close()
        self.tmp.cleanup()

    def test_clean_file_has_no_quarantine_and_reports_coverage_gap(self):
        rep = nr.profile(csv_bytes(GOOD))
        self.assertEqual((rep["rows"], rep["clean_rows"], rep["quarantined_rows"]), (6, 6, 0))
        self.assertEqual(rep["coverage"]["zero_game_days"], ["2026-10-02"])
        self.assertEqual(rep["primary_source_rows"], 1)
        self.assertIn("ABSENT", rep["retrieval_timestamps"])

    def test_deterministic_quarantine_rules(self):
        bad = ["2026-10-04,HHH,III,3,4,SO,u", "2026-10-08,HHH,III,3,4,OT,u",      # repeat matchup and score
               "2026-10-05,JJJ,KKK,2,2,REG,u",                                      # tied final
               "2026-10-05,LLL,MMM,6,2,OT,u",                                       # OT margin
               "2026-10-06,NNN,OOO,x,2,REG,u",                                      # score not a number
               "2026-10-07,PPP,QQQ,1,0,REG,u", "2026-10-07,PPP,RRR,2,1,REG,u"]      # team plays twice
        clean, quarantined = nr.split(nr.parse(csv_bytes(GOOD + bad)))
        self.assertEqual(len(clean), 6)
        reasons = {(q["date"], q["away"]): q["reason"] for q in quarantined}
        self.assertEqual(reasons[("2026-10-04", "HHH")], "SAME_MATCHUP_AND_SCORE_ON_DIFFERENT_DATES")
        self.assertEqual(reasons[("2026-10-05", "JJJ")], "TIED_FINAL_SCORE")
        self.assertEqual(reasons[("2026-10-05", "LLL")], "OT_SO_MARGIN_NOT_ONE")
        self.assertEqual(reasons[("2026-10-06", "NNN")], "INVALID_SCORE")
        self.assertEqual(reasons[("2026-10-07", "PPP")], "TEAM_PLAYS_TWICE_SAME_DATE")
        self.assertEqual(len(quarantined), 7)

    def test_compare_reports_changes_without_applying_them(self):
        prior = nr.parse(csv_bytes(GOOD[:5]))
        cur = nr.parse(csv_bytes([GOOD[0].replace(",3,2,", ",3,4,")] + GOOD[2:]))
        diff = nr.compare(prior, cur)
        self.assertEqual(diff["added"], 1)
        self.assertEqual(diff["score_or_outcome_changed"], [["2026-10-01", "AAA", "BBB"]])
        self.assertEqual(diff["removed"], [["2026-10-01", "CCC", "DDD"]])

    def test_register_is_staged_idempotent_and_changes_no_authority(self):
        before = self.store.fetchall("SELECT * FROM model_release_status")
        data = csv_bytes(GOOD + ["2026-10-04,HHH,III,3,4,SO,u", "2026-10-08,HHH,III,3,4,OT,u"])
        first = nr.register(self.store, data)
        again = nr.register(self.store, data)
        self.assertFalse(first["already_registered"])
        self.assertTrue(again["already_registered"])
        self.assertEqual(first["version_id"], again["version_id"])
        self.assertEqual((first["imported"], first["quarantined"]), (6, 2))
        self.assertEqual(first["status"], "STAGED")
        self.assertEqual(self.store.read_source(first["raw_sha256"]), data)
        self.assertIn(b"SAME_MATCHUP", self.store.read_source(first["quarantine_sha256"]))
        self.assertNotIn(b"HHH", self.store.read_source(first["clean_sha256"]))
        self.assertEqual(self.store.fetchall("SELECT * FROM model_release_status"), before)
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_dataset_versions WHERE dataset_id = ?",
                                             (nr.DATASET_ID,))[0], 1)

    def test_changed_bytes_make_a_new_version_and_keep_the_old(self):
        a = nr.register(self.store, csv_bytes(GOOD))
        b = nr.register(self.store, csv_bytes(GOOD + ["2026-10-09,AAA,BBB,2,1,REG,u"]))
        self.assertNotEqual(a["version_id"], b["version_id"])
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_dataset_versions WHERE dataset_id = ?",
                                             (nr.DATASET_ID,))[0], 2)

    def test_gate_sees_the_dataset_and_still_does_not_publish_it(self):
        nr.register(self.store, csv_bytes(GOOD))
        self.store.con.commit()
        rep = gate.run_gate(self.db, "NHL")
        self.assertEqual(rep["status"], "PASS_WITHOUT_RUN_PINS")
        self.assertEqual([d["dataset_id"] for d in rep["datasets"]], [nr.DATASET_ID])
        self.assertEqual(rep["failed_checks"], [])
        self.assertTrue(rep["database"]["unchanged"])
        self.assertEqual(self.store.status(self.store.chain(nr.DATASET_ID)[0]), "STAGED")

    def test_missing_columns_are_refused(self):
        with self.assertRaises(ValueError):
            nr.parse(b"date,away\n2026-10-01,AAA\n")


if __name__ == "__main__":
    unittest.main()
