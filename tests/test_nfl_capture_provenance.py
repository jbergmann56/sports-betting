"""NFL Phase 1 (2026-12-18): capture-layout provenance in the board intake (gambling/pipeline/nfl_board.py).

* A generated ``board_capture.csv`` (from a pasted board) is refused, never re-imported: re-reading it would turn an
  earlier ``--as-of`` into a file row time (``USER_ASSERTED_PREGAME`` resurrected) and an ``NFLVERSE_SCHEDULE_ET``
  fallback into a ``BOARD`` kickoff. The error points to the original raw board.
* An incomplete feed CSV (missing price ID, snapshot time, event ID, or a naive snapshot time) is refused.
* The frozen Nov 10 Bovada capture still loads as a feed capture and keeps its own IDs and times unchanged.
* Conflicting start times across the sides of one event stop the intake.
* ``received_at_basis`` is ``PROCESSING_TIME_ONLY``; ``--as-of`` on the original raw board is unchanged.
"""
import csv
import tempfile
import unittest
from pathlib import Path

from gambling.models.nfl import live
from gambling.pipeline import nfl_board as nb
from gambling.pipeline.common import PipelineError
from tests.test_pipeline_nfl import AS_OF, NOV10_PREFIX, nov10_capture, z

FIX = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
AS_OF_W12 = "2026-11-28T14:00:00+00:00"
RECEIVED_W12 = "2026-11-28T15:00:00+00:00"
TABLE = """| Game | Away spread | Home spread | Away ML | Home ML | Total | Tip |
|---|---|---|---|---|---|---|
| ATL @ MIN | +6.5 (-105) | -6.5 (-115) | +260 | -320 | 41.5 O/U -110 | 2026-11-29T18:00:00+00:00 |
| Las Vegas Raiders @ Cleveland Browns | +3 (-110) | -3 (-110) | +140 | -165 | 44.5 O/U -110/-105 | |
"""
REFUSED = "refused, not converted"


def read_rows(p: Path) -> tuple[list[str], list[dict]]:
    with open(p, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def write_rows(p: Path, fields: list[str], rows: list[dict]) -> Path:
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return p


class GeneratedManualCaptureIsRefused(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = live.read_games(FIX / "history.csv")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)
        self.raw = self.d / "board_raw.md"
        self.raw.write_text(TABLE, encoding="utf-8")

    def _generated(self, name="board_capture.csv", **kw) -> Path:
        loaded = nb.load_board(self.raw, games=self.games, week=12, **kw)
        dest = self.d / name
        nb.write_capture(loaded["rows"], dest)
        return dest

    def test_original_raw_board_as_of_semantics_are_unchanged(self):
        loaded = nb.load_board(self.raw, games=self.games, week=12, as_of_utc=AS_OF_W12)
        self.assertEqual(loaded["source_kind"], nb.USER_PASTED)
        lv = next(g for g in loaded["per_game"].values() if g["away"] == "LV")
        atl = next(g for g in loaded["per_game"].values() if g["away"] == "ATL")
        self.assertEqual((lv["start_source"], atl["start_source"]), (nb.START_SCHEDULE, nb.START_BOARD))
        self.assertEqual({g["freshness"] for g in loaded["per_game"].values()}, {nb.FRESH_USER_PREGAME})
        self.assertEqual({tuple(g["quote_time_basis"]) for g in loaded["per_game"].values()}, {(nb.BASIS_AS_OF,)})
        self.assertIsNone(loaded["received_at_basis"])
        self.assertEqual(loaded["capture_layout_provenance_gaps"], [])
        # each normalized row names where its start came from
        self.assertEqual({r[nb.START_SOURCE_COLUMN] for r in loaded["rows"] if r["description"].startswith("Las")},
                         {nb.START_SCHEDULE})

    def test_reimport_of_generated_capture_is_refused_with_or_without_times(self):
        gen = self._generated(as_of_utc=AS_OF_W12)
        for kw in ({}, {"as_of_utc": AS_OF_W12}, {"received_at_utc": RECEIVED_W12},
                   {"as_of_utc": AS_OF_W12, "received_at_utc": RECEIVED_W12}):
            for week in (12, None):
                with self.subTest(kw=kw, week=week), self.assertRaisesRegex(PipelineError, REFUSED) as cm:
                    nb.load_board(gen, games=self.games, week=week, **kw)
                msg = str(cm.exception)
                self.assertIn("board_raw", msg)
                self.assertIn("MANUAL_SOURCE_MARKER", msg)
                self.assertIn("INTAKE_GENERATED_FILE", msg)
                self.assertIn("OFFERED_SIDE_WITHOUT_PRICE_ID", msg)

    def test_reimport_of_received_only_generated_capture_is_refused(self):
        gen = self._generated(received_at_utc=RECEIVED_W12)        # blank quote times
        with self.assertRaisesRegex(PipelineError, "ROW_WITHOUT_SNAPSHOT_TIME"):
            nb.load_board(gen, games=self.games, week=12, received_at_utc=RECEIVED_W12)

    def test_markers_stripped_still_refused_without_price_ids(self):
        gen = self._generated(as_of_utc=AS_OF_W12)
        fields, rows = read_rows(gen)
        fields = [f for f in fields if f != nb.START_SOURCE_COLUMN]
        for r in rows:
            r.pop(nb.START_SOURCE_COLUMN, None)
            r.update(source_attempt_id="edited", status_detail="", source_variant="")
        bare = write_rows(self.d / "bare.csv", fields, rows)
        with self.assertRaisesRegex(PipelineError, "OFFERED_SIDE_WITHOUT_PRICE_ID") as cm:
            nb.load_board(bare, games=self.games, week=12, as_of_utc=AS_OF_W12)
        self.assertNotIn("MANUAL_SOURCE_MARKER", str(cm.exception))

    def test_received_at_basis_is_processing_time_only(self):
        self.assertEqual(nb.RECEIVED_BASIS, "PROCESSING_TIME_ONLY")
        loaded = nb.load_board(self.raw, games=self.games, week=12, received_at_utc=RECEIVED_W12)
        self.assertEqual(loaded["received_at_basis"], "PROCESSING_TIME_ONLY")
        self.assertEqual({g["receipt_status"] for g in loaded["per_game"].values()}, {nb.MISSING_RECEIPT})
        self.assertEqual({g["freshness"] for g in loaded["per_game"].values()}, {nb.FRESH_UNVERIFIED})
        self.assertEqual({r["snapshot_as_of_utc"] for r in loaded["rows"]}, {""})     # never filled in


class FeedCaptureProvenance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.d = Path(cls.tmp.name)
        with z() as f:
            (cls.d / "games.csv").write_bytes(f.read(NOV10_PREFIX + "scoring/games_snapshot.csv"))
        cls.games = live.read_games(cls.d / "games.csv")
        cls.cap = nov10_capture(cls.d / "nov10_quotes.csv")
        cls.fields, cls.raw = read_rows(cls.cap)
        cls.loaded = nb.load_board(cls.cap, games=cls.games)
        cls.eid = sorted(cls.loaded["per_game"])[0]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _variant(self, name, change) -> Path:
        rows = [dict(r) for r in self.raw]
        change(rows)
        return write_rows(self.d / name, self.fields, rows)

    def _offered(self, rows):
        return next(r for r in rows if r["event_id"] == self.eid and r["quote_status"] == "OFFERED_PREGAME")

    def test_frozen_nov10_capture_is_a_feed_capture_with_its_own_ids_and_times(self):
        loaded = self.loaded
        self.assertEqual((loaded["source_kind"], loaded["format"], loaded["week"]), (nb.PUBLIC_FEED_CAPTURE, "capture_csv", 10))
        self.assertEqual(loaded["capture_layout_provenance_gaps"], [])
        self.assertEqual({g["start_source"] for g in loaded["per_game"].values()}, {nb.START_BOVADA})
        self.assertEqual({g["freshness"] for g in loaded["per_game"].values()}, {nb.FRESH_CAPTURE})
        kept = [r for r in self.raw if r["event_id"] in loaded["per_game"]]
        self.assertEqual(len(loaded["rows"]), len(kept))
        for r, src in zip(loaded["rows"], kept):
            for k in self.fields:          # every original column, IDs and times included, unchanged
                self.assertEqual(r[k], src[k], (k, r["event_id"]))
            self.assertEqual(r[nb.START_SOURCE_COLUMN], nb.START_BOVADA)
        self.assertTrue(all(r["price_id"] for r in loaded["rows"] if r["quote_status"] == "OFFERED_PREGAME"))
        self.assertEqual({r["snapshot_as_of_utc"] for r in loaded["rows"]}, {AS_OF.isoformat()})

    def test_generated_copy_of_a_feed_capture_is_refused(self):
        gen = self.d / "feed_board_capture.csv"
        if not gen.exists():
            nb.write_capture(self.loaded["rows"], gen)
        with self.assertRaisesRegex(PipelineError, "INTAKE_GENERATED_FILE"):
            nb.load_board(gen, games=self.games)

    def test_incomplete_feed_csv_is_refused(self):
        def blank_price(rows):
            self._offered(rows)["price_id"] = ""

        def blank_snapshot(rows):
            self._offered(rows)["snapshot_as_of_utc"] = ""

        def naive_snapshot(rows):
            self._offered(rows)["snapshot_as_of_utc"] = "2026-11-10T13:27:12"

        def bad_snapshot(rows):
            self._offered(rows)["snapshot_as_of_utc"] = "Nov 10 morning"

        def blank_event(rows):
            self._offered(rows)["event_id"] = ""

        def manual_marker(rows):
            self._offered(rows)["source_attempt_id"] = "USER_PASTED"

        for name, change, gap in (("price", blank_price, "OFFERED_SIDE_WITHOUT_PRICE_ID"),
                                  ("snap", blank_snapshot, "ROW_WITHOUT_SNAPSHOT_TIME"),
                                  ("naive", naive_snapshot, "SNAPSHOT_TIME_NOT_TIMEZONE_AWARE"),
                                  ("notiso", bad_snapshot, "SNAPSHOT_TIME_NOT_ISO"),
                                  ("event", blank_event, "ROW_WITHOUT_EVENT_ID"),
                                  ("marker", manual_marker, "MANUAL_SOURCE_MARKER")):
            p = self._variant(f"incomplete_{name}.csv", change)
            for kw in ({}, {"as_of_utc": AS_OF.isoformat()}, {"received_at_utc": "2026-11-10T14:00:00+00:00"}):
                with self.subTest(case=name, kw=kw), self.assertRaisesRegex(PipelineError, REFUSED) as cm:
                    nb.load_board(p, games=self.games, week=10, **kw)
                self.assertIn(gap, str(cm.exception))
                self.assertIn("board_raw", str(cm.exception))

    def test_conflicting_kickoffs_on_sides_of_one_event_stop_the_intake(self):
        def shifted(rows):
            self._offered(rows)["start_utc"] = "2026-11-16T01:15:00+00:00"

        def blanked(rows):
            self._offered(rows)["start_utc"] = ""

        for name, change in (("shifted", shifted), ("blanked", blanked)):
            p = self._variant(f"kickoff_{name}.csv", change)
            with self.subTest(case=name), self.assertRaisesRegex(PipelineError, "conflicting start times"):
                nb.load_board(p, games=self.games, week=10)

    def test_naive_capture_start_time_is_refused(self):
        def naive(rows):
            for r in rows:
                if r["event_id"] == self.eid:
                    r["start_utc"] = "2026-11-16T01:15:00"
        p = self._variant("kickoff_naive.csv", naive)
        with self.assertRaisesRegex(PipelineError, "UTC offset"):
            nb.load_board(p, games=self.games, week=10)


class ChatgptTipConflicts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = live.read_games(FIX / "history.csv")

    def test_conflicting_or_unreadable_tip_ct_across_sides_stops_the_intake(self):
        fields, rows = read_rows(FIX / "w12_quotes.csv")
        champ = [r for r in rows if r["model"] == "CHAMPION"]
        key = champ[0]["game_key"]
        with tempfile.TemporaryDirectory() as d:
            for name, value, pattern in (("conflict", "2026-11-29 15:25 CT", "conflicting start times"),
                                         ("unreadable", "Sunday noon", None)):
                changed = [dict(r) for r in rows]
                hit = next(r for r in changed if r["game_key"] == key and r["model"] == "CHAMPION"
                           and r["market"] == "Total")
                hit["tip_ct"] = value
                if pattern is None:              # every side unreadable: not a conflict, but never guessed
                    for r in changed:
                        if r["game_key"] == key:
                            r["tip_ct"] = value
                    pattern = "never guessed"
                p = write_rows(Path(d) / f"{name}.csv", fields, changed)
                with self.subTest(case=name), self.assertRaisesRegex(PipelineError, pattern):
                    nb.load_board(p, games=self.games, week=12, as_of_utc=AS_OF_W12)


if __name__ == "__main__":
    unittest.main()
