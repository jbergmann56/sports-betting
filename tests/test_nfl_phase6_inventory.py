"""Private regression fixture for the December 25–26 NFL Phase 6 snapshots."""
import json
import os
import re
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path


class OriginalCoverage(unittest.TestCase):
    def test_published_evidence_digest_format(self):
        report = Path(__file__).resolve().parents[1] / "docs/research/nfl/2026-12-25-phase6-inventory.md"
        hashes = re.findall(r"\b[0-9a-fA-F]{41,}\b", report.read_text(encoding="utf-8"))
        self.assertEqual(len(hashes), 3)
        for value in hashes:
            self.assertRegex(value, r"^[0-9a-f]{64}$")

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

    @unittest.skipUnless(os.environ.get("NFL_PHASE6_SNAPSHOT"), "Private December 26 NFL snapshot required")
    def test_slate_cutoff_evidence(self):
        """Separate the historical label, mathematical inputs and first prior sealed copy."""
        from scripts.research.nfl_phase6 import digest, instant, load_csv

        data = Path(os.environ["NFL_PHASE6_SNAPSHOT"]).resolve()
        counts, prior, exceptions = Counter(), {}, set()
        with closing(sqlite3.connect((data / "gambling.sqlite").as_uri() + "?mode=ro", uri=True)) as db:
            runs = db.execute("""SELECT run_id,slate_date FROM pipeline_runs WHERE sport='NFL'
                AND slate_date IN ('2026-W14','2026-W15','2026-W16')
                AND run_id <= '20261226T133107Z' ORDER BY run_id""").fetchall()
        for run, week in runs:
            folder = data / "daily/NFL" / week / run
            meta = json.loads((folder / "manifest.json").read_bytes())
            if meta["inputs"]["board"]["source_kind"] != "PUBLIC_FEED_CAPTURE":
                continue
            seal = json.loads((folder / "run_archive.json").read_bytes())
            files = {item["path"]: item["sha256"] for item in seal["files"]}
            features = folder / "features_slate_boundary.csv"
            inputs = folder / "model_inputs_slate_boundary.csv"
            for path in (features, inputs):
                self.assertEqual(digest(path), files[path.name])
            self.assertEqual(digest(folder / "manifest.json"), files["manifest.json"])
            version = meta["pipeline"].split("/")[-1]
            cutoff = meta["week"] - 1
            teams = {r["team"]: r for r in load_csv(features)}
            self.assertEqual(len(teams), 32)
            self.assertEqual({int(r["through_week"]) for r in teams.values()}, {cutoff})
            board = load_csv(inputs)
            # v3 stored the old Week 10 driver's constant even for later slates.
            expected = 9 if version == "3" else cutoff
            self.assertEqual({int(r["feature_cutoff_week"]) for r in board}, {expected})
            counts[version + "_runs"] += 1
            counts[version + "_rows"] += len(board)
            lines = {r["game_id"]: float(r["line"]) for r in board
                     if r["market"] == "Spread" and r["sign"] == "-1"}
            for row in board:
                away, home = teams[row["away"]], teams[row["home"]]
                sign = int(row["sign"])
                off = sign * (float(away["off_slope"]) + float(home["off_slope"]))
                defense = sign * (float(away["defense_slope"]) + float(home["defense_slope"]))
                if row["market"] == "Total":
                    rel = (off + defense) / 2
                    gap = sign * (float(away["off"]) + float(home["off"]) - float(row["total"]))
                else:
                    rel = sign * (float(home["srs_slope"]) - float(away["srs_slope"]))
                    gap = sign * (float(home["srs"]) - float(away["srs"]) + 1.5 - lines[row["game_id"]])
                own = float((home if sign == 1 else away)["srs_slope"])
                for field, value in dict(off=off, defense=defense, rel=rel, gap=gap, own=own).items():
                    self.assertAlmostEqual(float(row[field]), value, delta=1e-10, msg=f"{run} {field}")
            key = digest(features)
            quote = instant(meta["inputs"]["capture_quotes_csv"]["quote_as_of_utc_min"])
            if key not in prior or prior[key] >= quote:
                exceptions.add(run)
            if "model_inputs" in meta and not (folder / "backfill.json").exists():
                self.assertEqual(meta["model_inputs"][features.name], key)
                sealed = max(instant(seal["sealed_utc"]), instant(meta["finished_utc"]))
                prior[key] = min(prior.get(key, sealed), sealed)
        self.assertEqual(counts, {"3_runs": 15, "3_rows": 1020, "4_runs": 16, "4_rows": 1056,
                                  "5_runs": 3, "5_rows": 258})
        self.assertEqual(exceptions, {"20261210T142515Z", "20261210T152936Z",
                                      "20261215T133110Z", "20261222T133110Z"})
