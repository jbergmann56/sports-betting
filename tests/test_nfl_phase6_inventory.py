"""Private regression fixture for the December 25 NFL Phase 6 coverage snapshot."""
import json
import os
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path


class OriginalCoverage(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("NFL_PHASE6_SNAPSHOT"), "Private December 25 NFL snapshot required")
    def test_original_contract_inventory(self):
        # Import research dependencies only when the private snapshot is available.
        from gambling.pipeline.run_archive import verify
        from scripts.research.nfl_phase6 import ID, december_coverage, digest, load_csv

        data = Path(os.environ["NFL_PHASE6_SNAPSHOT"]).resolve()
        boards, sources, captures, events = [], {}, {}, set()
        weeks = Counter()
        uri = (data / "gambling.sqlite").as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            db.execute("BEGIN")
            runs = db.execute("""SELECT run_key,run_id,slate_date,betsheet_sha256,capture_sha256
                FROM pipeline_runs WHERE sport='NFL' AND slate_date IN ('2026-W14','2026-W15','2026-W16')
                AND run_id <= '20261225T133107Z' ORDER BY run_id""").fetchall()
            self.assertEqual(len(runs), 34)
            for key, run, week, sheet, capture in runs:
                folder = data / "daily/NFL" / week / run
                meta = json.loads((folder / "manifest.json").read_bytes())
                self.assertEqual((meta["slate_date"], meta["run_id"]), (week, run))
                self.assertEqual(verify(folder)["status"], "INTACT")
                self.assertEqual(digest(folder / "betsheet.csv"), sheet)
                rows = [json.loads(row) for row, in db.execute(
                    "SELECT row_json FROM pipeline_sheet_rows WHERE run_key=? ORDER BY row_no", (key,))]
                self.assertEqual(load_csv(folder / "betsheet.csv"), rows)
                if meta["inputs"]["board"]["source_kind"] != "PUBLIC_FEED_CAPTURE":
                    continue
                self.assertEqual(digest(folder / "inputs/board_raw.csv"), capture)
                boards.append(rows)
                captures.setdefault(capture, rows)
                events.update((r["event_id"], r["market"]) for r in rows
                              if r["quote_status"] == "OFFERED_PREGAME" and r["release_role"] in ID)
                report = december_coverage([rows])
                weeks[week] += report["game_market_runs"]
                sources[run] = report["game_market_runs"]
        self.assertEqual((len(boards), len(captures), len(events)), (33, 32, 141))
        self.assertEqual(weeks, {"2026-W14": 375, "2026-W15": 573, "2026-W16": 185})
        self.assertEqual(list(sources.items())[-4:], [
            ("20261222T133110Z", 44), ("20261223T133107Z", 48),
            ("20261224T133106Z", 48), ("20261225T133107Z", 45)])
        report = december_coverage(boards)
        self.assertEqual(report["game_market_runs"], 1133)
        self.assertEqual(report["same_contract"], 0)
        self.assertFalse(report["prospective_admission"])
        self.assertEqual(report["counts"], {
            "Moneyline/neither": 350, "Moneyline/champion_only": 9, "Moneyline/challenger_only": 18,
            "Spread/neither": 221, "Spread/champion_only": 28, "Spread/challenger_only": 127,
            "Spread/opposite_sides": 1, "Total/neither": 332, "Total/champion_only": 47})
        unique = december_coverage(captures.values())
        self.assertEqual((unique["game_market_runs"], unique["same_contract"]), (1094, 0))
