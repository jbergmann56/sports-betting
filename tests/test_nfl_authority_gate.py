"""NFL data gate (F9): stage the Authority V1 package into the store and prove the parity from run pins.

The real archive is private; the tests build a small archive of the same shape from the public test fixtures."""
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from gambling.modeldata import nfl_authority as na
from gambling.modeldata.store import ModelDataError, open_store
from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
MAP = {"inputs/history.csv": "history.csv", "inputs/week11_quotes.csv": "w11_quotes.csv",
       "inputs/quotes.csv": "w12_quotes.csv", "inputs/nov17_quotes.csv": "n17_quotes.csv",
       "inputs/nov18_quotes.csv": "n18_quotes.csv"}


def mini_archive(claim_authority=False, tamper=False) -> bytes:
    files = {name: (FIX / src).read_bytes() for name, src in MAP.items()}
    manifest = {"release": "NFL_BETSHEET_AUTHORITY_V1", "production_authority": claim_authority,
                "wagering_authorized": False,
                "files": {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}}
    if tamper:
        files["inputs/history.csv"] += b"\n"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("authority_manifest.json", json.dumps(manifest))
        for n, b in files.items():
            z.writestr(n, b)
    return buf.getvalue()


class AuthorityGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.store = open_store(self.root / "t.sqlite", migrate=True)

    def tearDown(self):
        self.store.con.close()
        self.tmp.cleanup()

    def stage(self, raw):
        arc = self.root / "a.zip"
        arc.write_bytes(raw)
        return na.stage(self.store, arc, FIX / "expected.json", expected_sha256=hashlib.sha256(raw).hexdigest())

    def test_stage_pins_four_runs_and_is_idempotent(self):
        raw = mini_archive()
        r = self.stage(raw)
        self.assertEqual((r["new_runs"], r["new_versions"], r["conflicts"], r["authority_changes"]), (4, 5, [], "none"))
        self.assertEqual(r["new_pins"], 16)
        again = self.stage(raw)
        self.assertEqual((again["new_sources"], again["new_versions"], again["new_runs"], again["new_pins"]), (0, 0, 0, 0))
        self.assertEqual(again["existing_pins"], 16)

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_parity_reproduces_from_pins(self):
        self.stage(mini_archive())
        p = na.prove(self.store)
        self.assertTrue(p["all_exact"], p)
        self.assertEqual((p["matches"], p["total"]), (157, 157))

    def test_runs_pin_only_slate_releases_and_no_authority(self):
        self.stage(mini_archive())
        for t in na.BOARDS:
            self.assertEqual(set(self.store.run_releases(na.run_id(t))), set(na.RELEASES))

    def test_bad_archives_are_refused(self):
        with self.assertRaises(ModelDataError):
            na.verified_members(mini_archive(), "0" * 64)                      # wrong archive checksum
        raw = mini_archive(claim_authority=True)
        with self.assertRaises(ModelDataError):
            na.verified_members(raw, hashlib.sha256(raw).hexdigest())            # claims authority
        raw = mini_archive(tamper=True)
        with self.assertRaises(ModelDataError):
            na.verified_members(raw, hashlib.sha256(raw).hexdigest())            # member differs from manifest

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_daily_run_is_pinned_as_model_only_view(self):
        from datetime import datetime, timezone
        from gambling.pipeline.nfl import run_nfl_week
        m = run_nfl_week(12, FIX / "w12_quotes.csv", self.root / "out", None, FIX / "history.csv",
                         as_of_utc="2026-11-29T19:00:00Z", now=datetime(2026, 11, 28, 14, 0, tzinfo=timezone.utc))
        r = na.pin_daily_run(self.store, Path(m["run_dir"]))
        self.assertTrue(r["run_id"].startswith("NFL_LIVE_MO_"))
        self.assertEqual(na.pin_daily_run(self.store, Path(m["run_dir"])),
                         dict(r, new_pins=0, existing_pins=r["new_pins"]))
        out = self.root / "mat"
        self.store.materialize_run(r["run_id"], out)
        for name in ("inputs/board.json", "inputs/games_snapshot.csv", "betsheet.csv", "dual_model_bet_sheet.csv"):
            self.assertEqual((out / name).read_bytes(), (Path(m["run_dir"]) / name).read_bytes())
        self.assertFalse((out / "betsheet_v1.csv").exists())
        self.assertFalse((out / "manifest.json").exists())

    def test_reference_inputs_are_versioned_by_content(self):
        games = self.root / "games.csv"
        games.write_text("game_id,week\n2026_14_A_B,14\n", encoding="utf-8")
        a = na.stage_reference(self.store, games, None)
        self.assertEqual((a["new_versions"], a["existing_versions"]), (1, 0))
        self.assertEqual(na.stage_reference(self.store, games, None)["new_versions"], 0)
        games.write_text("game_id,week\n2026_14_A_B,14\n2026_14_C_D,14\n", encoding="utf-8")
        self.assertEqual(na.stage_reference(self.store, games, None)["new_versions"], 1)


if __name__ == "__main__":
    unittest.main()
