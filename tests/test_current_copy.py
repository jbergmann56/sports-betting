import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from gambling import cli
from gambling.config import Paths
from gambling.pipeline import current_copy


def run_folder(root: Path, names, text="a,b\n1,2\n") -> Path:
    root.mkdir(parents=True)
    for n in names:
        (root / n).write_text(text, encoding="utf-8")
    return root


class CurrentCopy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.daily = self.root / "daily"

    def tearDown(self):
        self.tmp.cleanup()

    def test_standard_sheet_names_and_manifest(self):
        run = run_folder(self.daily / "NBA/runs/2026-12-22/20261222T130000Z",
                         ["master_betsheet_pos_ev.csv", "master_betsheet_pos_ev.xlsx", "betsheet_v1.csv",
                          "betsheet_v1.xlsx", "betsheet.csv", "nba_inline.html"])
        r = current_copy.publish(self.daily, "NBA", run, now_utc="2026-12-22T13:00:00+00:00")
        names = sorted(p.name for p in (self.daily / "NBA").iterdir() if p.is_file())
        self.assertEqual(names, ["NBA_betsheet_all_current.csv", "NBA_betsheet_all_current.xlsx",
                                 "NBA_betsheet_pos_ev_current.csv", "NBA_betsheet_pos_ev_current.xlsx",
                                 "NBA_current.json"])
        # betsheet_v1.csv wins over the older betsheet.csv for the same target
        self.assertTrue(r["files"]["NBA_betsheet_all_current.csv"]["source"].endswith("betsheet_v1.csv"))
        m = json.loads((self.daily / "NBA/NBA_current.json").read_text())
        self.assertEqual(m["run_dir"], str(run))
        self.assertEqual({v["status"] for v in m["files"].values()}, {"UPDATED"})

    def test_newer_run_replaces_copy_and_run_folder_is_untouched(self):
        old = run_folder(self.daily / "NFL/2026-W16/20261222T130000Z", ["master_betsheet_pos_ev.csv"], "old\n")
        new = run_folder(self.daily / "NFL/2026-W16/20261222T223000Z", ["master_betsheet_pos_ev.csv"], "new\n")
        current_copy.publish(self.daily, "NFL", old)
        current_copy.publish(self.daily, "NFL", new)
        self.assertEqual((self.daily / "NFL/NFL_betsheet_pos_ev_current.csv").read_text(), "new\n")
        self.assertEqual((old / "master_betsheet_pos_ev.csv").read_text(), "old\n")
        self.assertFalse([p for p in (self.daily / "NFL").iterdir() if p.name.endswith(".tmp")])

    def test_ncaafb_shared_views(self):
        sources = ("master_betsheet_pos_ev.csv", "three_model_moneylines.csv")
        run = run_folder(self.daily / "NCAAFB/snapshot/daily_betsheet", sources)
        manifest = current_copy.publish(self.daily, "NCAAFB", run)
        for name in sources:
            target = "NCAAFB_" + Path(name).stem + "_current.csv"
            self.assertEqual(manifest["files"][target]["status"], "UPDATED")
            self.assertEqual((self.daily / "NCAAFB" / target).read_bytes(), (run / name).read_bytes())

    def test_ncaafb_names(self):
        run = run_folder(self.daily / "NCAAFB/2026-12-22/20261222T130003Z_x/daily_betsheet",
                         ["standardized_betsheet.xlsx", "positive_ev.csv", "all.csv"])
        current_copy.publish(self.daily, "NCAAFB", run)
        self.assertEqual(sorted(p.name for p in (self.daily / "NCAAFB").iterdir() if p.is_file()),
                         ["NCAAFB_betsheet_all_current.csv", "NCAAFB_betsheet_current.xlsx",
                          "NCAAFB_betsheet_pos_ev_current.csv", "NCAAFB_current.json"])

    def test_file_open_elsewhere_keeps_previous_copy_and_never_raises(self):
        run = run_folder(self.daily / "NBA/r1", ["master_betsheet_pos_ev.csv"], "v1\n")
        current_copy.publish(self.daily, "NBA", run)
        run2 = run_folder(self.daily / "NBA/r2", ["master_betsheet_pos_ev.csv"], "v2\n")
        real = os.replace

        def locked(src, dst):
            if str(dst).endswith("_current.csv"):
                raise PermissionError("in use")
            return real(src, dst)
        with mock.patch.object(current_copy.os, "replace", side_effect=locked):
            r = current_copy.publish(self.daily, "NBA", run2, wait=0)
        self.assertEqual(r["files"]["NBA_betsheet_pos_ev_current.csv"]["status"], "LOCKED")
        self.assertEqual((self.daily / "NBA/NBA_betsheet_pos_ev_current.csv").read_text(), "v1\n")
        self.assertFalse([p for p in (self.daily / "NBA").iterdir() if p.name.endswith(".tmp")])
        with mock.patch.object(current_copy, "publish", side_effect=OSError("disk")):
            self.assertIsNone(current_copy.publish_quietly(self.daily, "NBA", run2))

    def test_nba_report_publishes_current_copy(self):
        paths = Paths(data_dir=self.root)
        run = run_folder(self.root / "daily/NBA/runs/2026-12-22/20261222T223000Z",
                         ["master_betsheet_pos_ev.csv", "betsheet_v1.csv"])
        rc = cli._report_nba_run(SimpleNamespace(no_record=True), paths, None,
                                 {"run_id": "x", "run_dir": str(run), "dates": ["2026-12-22"],
                                  "dates_not_scored": {}, "sheet": {}}, Path("capture"))
        self.assertEqual(rc, 0)
        self.assertTrue((self.root / "daily/NBA/NBA_betsheet_pos_ev_current.csv").is_file())


if __name__ == "__main__":
    unittest.main()


class DriveMirror(unittest.TestCase):
    def test_fresh_copies_and_pointer_are_mirrored_and_hash_checked(self):
        import json as _json
        import os as _os
        import tempfile as _tmp
        from pathlib import Path as _P
        from unittest import mock as _mock
        from gambling.pipeline import current_copy
        with _tmp.TemporaryDirectory() as d:
            d = _P(d)
            run = d / "daily" / "NBA" / "runs" / "R1"
            run.mkdir(parents=True)
            (run / "betsheet.csv").write_text("a,b\n1,2\n", encoding="utf-8")
            drive = d / "drive"
            drive.mkdir()
            with _mock.patch.dict(_os.environ, {"GAMBLING_DRIVE_DAILY": str(drive)}):
                r = current_copy.publish(d / "daily", "NBA", run, wait=0)
            self.assertEqual(r["drive_mirror"]["status"], "WRITTEN_LOCAL_DRIVE_FOLDER")
            self.assertEqual((drive / "NBA" / "NBA_betsheet_all_current.csv").read_text(encoding="utf-8"), "a,b\n1,2\n")
            pointer = _json.loads((drive / "NBA" / "NBA_current.json").read_text(encoding="utf-8"))
            self.assertEqual(pointer["run_dir"], str(run))

    def test_no_drive_folder_is_reported_not_failed(self):
        import os as _os
        import tempfile as _tmp
        from pathlib import Path as _P
        from unittest import mock as _mock
        from gambling.pipeline import current_copy
        with _tmp.TemporaryDirectory() as d:
            run = _P(d) / "r"
            run.mkdir()
            (run / "betsheet.csv").write_text("x\n", encoding="utf-8")
            with _mock.patch.dict(_os.environ, {"GAMBLING_DRIVE_DAILY": str(_P(d) / "absent")}):
                r = current_copy.publish(_P(d) / "daily", "NFL", run, wait=0)
            self.assertEqual(r["drive_mirror"], {"status": "NO_DRIVE_FOLDER"})
