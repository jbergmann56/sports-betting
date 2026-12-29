"""C23 model-only exchange: no account data reaches the shared store; the view reproduces from the store alone."""
import csv
import json
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.modeldata import nfl_exchange as ex
from gambling.modeldata.store import ModelDataError, open_store
from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class ModelOnlyExchange(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from gambling.pipeline.nfl import run_nfl_week
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        m = run_nfl_week(12, FIX / "w12_quotes.csv", cls.root / "out", None, FIX / "history.csv",
                         as_of_utc="2026-11-29T19:00:00Z", now=datetime(2026, 11, 29, 19, 14, tzinfo=timezone.utc))
        cls.run_dir = Path(m["run_dir"])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self.store = open_store(self.root / f"{self.id()}.sqlite", migrate=True)

    def tearDown(self):
        self.store.con.close()

    def test_contract_split_is_93_model_fields(self):
        self.assertEqual((len(ex.MODEL_ONLY_V1_COLUMNS), len(ex.ACCOUNT_V1_FIELDS)), (93, 28))  # nfl/5: +13 cash-window fields

    def test_view_has_no_account_data_and_declares_lineage(self):
        v = ex.build_view(self.run_dir)
        self.assertEqual(ex.guard(v["files"]), [])
        self.assertNotIn("betsheet_v1.csv", v["files"])
        self.assertNotIn("manifest.json", v["files"])
        self.assertFalse(any(n.startswith("inputs/context/accounts") for n in v["files"]))
        header = v["files"]["betsheet_v1_model_only.csv"].decode().split("\n", 1)[0].split(",")
        self.assertEqual(tuple(header), ex.MODEL_ONLY_V1_COLUMNS)
        m = v["manifest"]
        self.assertNotIn("accounts", m)
        self.assertNotIn("path", json.dumps(m["inputs"]))
        self.assertTrue(m["model_only_view"]["seal"].startswith("NOT_THE_ORIGINAL_SEAL"))
        self.assertTrue(m["model_only_view"]["files"]["betsheet_v1_model_only.csv"]["derived"])

    def test_guard_refuses_account_content(self):
        self.assertTrue(ex.guard({"x.csv": b"quote_id,cash_pnl\n1,2\n"}))
        self.assertTrue(ex.guard({"m.json": json.dumps({"accounts": {"run_id": 6}}).encode()}))
        self.assertTrue(ex.guard({"m.json": json.dumps({"p": "C:\\\\Users\\\\me"}).encode()}))

    def test_guard_cases_from_the_pr79_verification(self):
        self.assertTrue(ex.guard({"inputs/board_raw.csv": b"event,price\n1,-110 bovada_reference=123\n"}))
        self.assertTrue(ex.guard({"m.json": json.dumps({"note": "D:/private/accounts.csv"}).encode()}))
        self.assertTrue(ex.guard({"m.json": json.dumps({"note": "\\\\nas\\share\\x"}).encode()}))
        self.assertTrue(ex.guard({"m.json": json.dumps({"cash_wager_authorized": True}).encode()}))
        self.assertTrue(ex.guard({"m.json": json.dumps({"v": {"x": "cash_pnl 12.5"}}).encode()}))
        self.assertEqual(ex.guard({"m.json": json.dumps({"release_wager_authorized": True,
                                                          "url": "https://raw.githubusercontent.com/a"}).encode()}), [])

    def test_previous_run_reference_is_the_id_only(self):
        v = ex.build_view(self.run_dir)
        if "inputs/context/previous_run.json" in v["files"]:
            self.assertEqual(set(json.loads(v["files"]["inputs/context/previous_run.json"])), {"run_id"})

    def test_only_intact_runs_are_exported(self):
        broken = self.root / "broken"
        shutil.copytree(self.run_dir, broken)
        (broken / "betsheet.csv").write_text("changed\n", encoding="utf-8")
        with self.assertRaises(ModelDataError):
            ex.build_view(broken)

    def test_pin_is_idempotent_and_reproduces_from_the_store(self):
        r = ex.pin_model_only_run(self.store, self.run_dir)
        self.assertEqual(ex.pin_model_only_run(self.store, self.run_dir)["new_pins"], 0)
        proof = ex.prove_model_only_run(self.store, r["run_id"])
        self.assertEqual(proof["result"], "REPRODUCED_FROM_STORE", json.dumps(proof, indent=1, default=str)[:2000])
        self.assertEqual(proof["semantic"]["status"], "EXACT")
        self.assertEqual(proof["checks"]["contract_ids"], "IDENTICAL")
        self.assertEqual(proof["v1_model_only"]["status"], "EXACT")
        inv = ex.inventory_store(self.store)
        self.assertEqual(inv["affected_runs"], [])

    def test_cli_repin_writes_a_missed_pin_once(self):
        """`python -m gambling.modeldata nfl-pin <run>` redoes a "PIN NOT WRITTEN" run (12/28 disk full)."""
        import contextlib
        import io
        from gambling.modeldata.__main__ import main
        db = self.root / f"{self.id()}-cli.sqlite"
        open_store(db, migrate=True).con.close()
        runs = []
        for _ in range(2):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--db", str(db), "nfl-pin", str(self.run_dir)]), 0)
            runs.append(json.loads(out.getvalue()))
        first, second = runs
        self.assertEqual((first["new_pins"], first["existing_pins"]), (first["files"], 0))
        self.assertEqual((second["new_pins"], second["existing_pins"]), (0, first["files"]))

    def test_inventory_finds_earlier_raw_pins_with_account_values(self):
        with open(self.run_dir / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        rows[0]["cash_pnl"] = "12.5"
        import io
        buf = io.StringIO(newline="")
        w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        data = buf.getvalue().encode()
        with self.store.tx():
            self.store.register_source(data, "betsheet_v1.csv", "MODEL_INTERNAL", "old raw pin", "t")
            self.store.register_run("NFL_LIVE_OLD", "LIVE", ["NFL_REV2_CAL_SLATE_20261208"], {}, {}, sport="NFL")
            self.store.pin_input("NFL_LIVE_OLD", "betsheet_v1.csv", "EXPECTED_OUTPUT", ex.digest(data))
        inv = ex.inventory_store(self.store)
        self.assertEqual(inv["affected_runs"], ["NFL_LIVE_OLD"])
        self.assertFalse(inv["values_reported"])
        self.assertNotIn("12.5", json.dumps(inv))


if __name__ == "__main__":
    unittest.main()
