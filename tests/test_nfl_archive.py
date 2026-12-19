"""NFL run archive (F8 part 2): sealed week runs, reproduction from stored inputs, backfill of earlier runs."""
import csv
import json
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling import cli
from gambling.pipeline import nfl_archive, nfl_v1, run_archive
from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
ARCHIVE_ONLY = ("features_", "model_inputs_")


def edit_csv(path: Path, column: str, change) -> None:
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        fields, rows = rd.fieldnames, list(rd)
    row = next(r for r in rows if r[column] not in ("", None))
    row[column] = change(row[column])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


class CompareRows(unittest.TestCase):
    def test_outcomes(self):
        a = [{"k": "x", "v": 0.5}]
        self.assertEqual(run_archive.compare_rows(a, [{"k": "x", "v": 0.5}]), "IDENTICAL")
        self.assertEqual(run_archive.compare_rows(a, [{"k": "x", "v": 0.5 + 1e-12}]), "WITHIN_1E-9")
        self.assertTrue(run_archive.compare_rows(a, [{"k": "x", "v": 0.51}]).startswith("DIFFERENT"))
        self.assertTrue(run_archive.compare_rows(a, []).startswith("DIFFERENT"))
        self.assertEqual(run_archive.compare_rows(a, [{"k": "y", "v": 0.5}], ignore=("k",)), "IDENTICAL")
        self.assertEqual(run_archive.compare_rows(Path("does-not-exist.csv"), a), "NOT_STORED")


class ShortSheetColumn(unittest.TestCase):
    def test_pnl_current_to_is_standard_column_15(self):
        self.assertEqual(nfl_v1.SHORT_LABELS.index("P&L Current To"), 14)
        self.assertEqual(nfl_v1.SHORT_LABELS.index("Full Kelly"), 15)


class NfeloNeverStopsTheRun(unittest.TestCase):
    def test_failed_download_or_malformed_file_is_a_warning(self):
        from types import SimpleNamespace
        from unittest import mock
        from gambling.models.nfl import nfelo

        def malformed(dest, commit=None):
            Path(dest).mkdir(parents=True)
            (Path(dest) / "nfelo_games.csv").write_text("unexpected\n1\n", encoding="utf-8")
            (Path(dest) / "nfelo_source.json").write_text("{}", encoding="utf-8")

        for fetch in (mock.Mock(side_effect=OSError("offline")), malformed):
            with tempfile.TemporaryDirectory() as d, mock.patch.object(nfelo, "fetch", fetch):
                self.assertIsNone(cli._nfl_nfelo(SimpleNamespace(nfelo=None, fetch_nfelo=True),
                                                 SimpleNamespace(data_dir=Path(d))))

    def test_blank_published_value_is_unavailable(self):
        from types import SimpleNamespace
        from gambling.pipeline.nfl import _nfelo_baseline
        q = SimpleNamespace(quote_id="q", away="CAR", home="TB", market="Moneyline", side="Home", line=None,
                            start_utc="2026-11-29T18:00:00Z")
        src = {"commit": "c" * 40, "retrieved_utc": "2026-11-28T12:00:00+00:00"}
        out = _nfelo_baseline({"source": src, "rows": {(12, "CAR", "TB"): {"nfelo_home_probability_close": ""}}}, [q], 12)
        self.assertEqual(out["q"]["status"], "NFELO_VALUE_UNAVAILABLE")
        self.assertIsNone(out["q"].get("p_win"))


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class SealedWeekRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from gambling.models.nfl import nfelo
        from gambling.pipeline.nfl import run_nfl_week
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        src = cls.root / "nfl" / "nfelo" / "20261128T120000Z"
        src.mkdir(parents=True)
        (src / "nfelo_games.csv").write_text(
            "game_id,nfelo_home_probability_close,nfelo_home_line_close,nfelo_home_cover_prob_close,"
            "nfelo_away_cover_prob_close\n2026_12_CAR_TB,0.6,-3.0,0.5,0.5\n", encoding="utf-8")
        kw = dict(as_of_utc="2026-11-29T19:00:00Z", nfelo=nfelo.load(src / "nfelo_games.csv"))
        cls.first, cls.second = (run_nfl_week(12, FIX / "w12_quotes.csv", cls.root, None, FIX / "history.csv",
                                              now=datetime(2026, 11, 29, 19, h, tzinfo=timezone.utc), **kw)
                                 for h in (14, 15))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def copy(self, m, name) -> Path:
        dest = self.root / "copies" / name / Path(m["run_dir"]).name
        shutil.copytree(m["run_dir"], dest)
        return dest

    def test_run_is_sealed_and_self_contained(self):
        run = Path(self.second["run_dir"])
        self.assertEqual(run_archive.verify(run)["status"], "INTACT")
        for cut in self.second["releases"]["runs"]:
            for kind in nfl_archive.SCORER_FILES:
                self.assertTrue((run / nfl_archive.feature_name(kind, cut)).is_file())
        self.assertEqual(self.second["inputs"]["nfelo_stored"]["status"], "STORED")
        ctx = run / "inputs" / "context"
        self.assertTrue((ctx / "previous_positive_ev.csv").is_file())
        self.assertEqual(json.loads((ctx / "accounts.json").read_text())["status"], "ACCOUNTS_DB_NOT_SUPPLIED")
        self.assertIn("environment", self.second)
        self.assertIn("code_uncommitted_changes", self.second)

    def test_reproduces_and_leaves_the_run_untouched(self):
        run = Path(self.second["run_dir"])
        r = nfl_archive.reproduce_nfl_run(run)
        self.assertEqual(r["result"], "REPRODUCED", r)
        self.assertEqual(set(r["checks"].values()), {"IDENTICAL"}, r["checks"])
        self.assertEqual(run_archive.verify(run)["status"], "INTACT")

    def test_changed_sheet_value_is_detected(self):
        run = self.copy(self.first, "sheet")
        edit_csv(run / "betsheet.csv", "p_win", lambda v: str(float(v) + 0.01))
        r = nfl_archive.reproduce_nfl_run(run)
        self.assertEqual((r["result"], r["archive"]), ("NOT_REPRODUCED", "MODIFIED"))
        self.assertTrue(r["checks"]["bet_sheet_values"].startswith("DIFFERENT"))

    def test_changed_contract_or_conditional_basis_is_detected(self):
        run = self.copy(self.first, "changed-fields")
        edit_csv(run / "betsheet_v1.csv", "contract_id", lambda _: "changed")
        edit_csv(run / "betsheet.csv", "ev_basis", lambda _: "invalid")
        report = nfl_archive.reproduce_nfl_run(run)
        self.assertEqual(report["result"], "NOT_REPRODUCED")
        for field in ("contract_ids", "bet_sheet_values"):
            self.assertTrue(report["checks"][field].startswith("DIFFERENT"))

    def test_changed_input_stops_before_scoring(self):
        run = self.copy(self.first, "input")
        with open(run / "inputs" / "games_snapshot.csv", "ab") as f:
            f.write(b"\n")
        r = nfl_archive.reproduce_nfl_run(run)
        self.assertEqual((r["result"], r["inputs"]["mismatched"]), ("NOT_REPRODUCED", ["games_snapshot.csv"]))
        self.assertNotIn("checks", r)

    def unsealed(self, name) -> Path:
        """The run as the pipeline wrote it before the archive existed."""
        run = self.copy(self.first, name)
        (run / run_archive.ARCHIVE_INDEX).unlink()
        shutil.rmtree(run / "inputs" / "context")
        shutil.rmtree(run / "work")
        for p in list(run.glob("*.csv")) + list((run / "inputs").glob("nfelo_*")):
            if p.name.startswith(ARCHIVE_ONLY) or p.name in nfl_archive.NFELO_FILES:
                p.unlink()
        return run

    def test_backfill_adds_without_overwriting_then_seals(self):
        run = self.unsealed("backfill")
        before = {p: p.read_bytes() for p in run.rglob("*") if p.is_file()}
        self.assertEqual(nfl_archive.reproduce_nfl_run(run)["result"], "REPRODUCED")
        r = nfl_archive.backfill_nfl_run(run, self.root)
        self.assertEqual(r["status"], "BACKFILLED", r)
        self.assertTrue(all(p.read_bytes() == b for p, b in before.items()))
        self.assertTrue((run / "inputs" / "nfelo_games.csv").is_file())
        self.assertEqual(run_archive.verify(run)["status"], "INTACT")
        self.assertEqual(nfl_archive.backfill_nfl_run(run, self.root)["status"], "ALREADY_SEALED")

    def test_a_run_that_does_not_reproduce_is_not_sealed(self):
        run = self.unsealed("bad")
        edit_csv(run / "betsheet.csv", "p_win", lambda v: str(float(v) + 0.01))
        before = sorted(p for p in run.rglob("*"))
        self.assertEqual(nfl_archive.backfill_nfl_run(run, self.root)["status"], "ERROR")
        self.assertEqual(sorted(p for p in run.rglob("*")), before)

    def test_cli(self):
        self.assertEqual(cli.main(["archive", "verify", self.second["run_dir"]]), 0)
        self.assertEqual(cli.main(["reproduce", self.second["run_dir"]]), 0)


if __name__ == "__main__":
    unittest.main()
