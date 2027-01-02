import csv
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
spec = importlib.util.spec_from_file_location("coverage_audit", ROOT / "wayback_v4_slate_coverage.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SlateCoverageTests(unittest.TestCase):
    def test_date_ledger_reproduces_all_schedule_rows(self):
        calculated = audit.summarize(audit.read("historical_market_recovery_index.csv"),
                                     audit.read("wayback_pregame_boards_v4_selection.csv"))
        with (ROOT / "wayback_v4_slate_coverage.csv").open(newline="") as stream:
            stored = csv.reader(stream)
            next(stored)
            self.assertEqual(list(stored), [list(map(str, r)) for r in calculated])

    def test_later_game_captured_after_first_start(self):
        schedule = [dict(season_label="S", date="2024-01-01", game_id=str(hour),
                         start_time_utc=f"2024-01-02T0{hour}:00:00Z") for hour in (1, 3)]
        selected = [dict(season="S", game_id=str(hour), original_url="url", response_sha256="digest",
                         capture_utc=f"202401020{hour-1}0000") for hour in (1, 3)]
        [row] = audit.summarize(schedule, selected)
        self.assertEqual(row, ("S", "2024-01-01", 2, 2, 1, 2, 1, 0))

    def test_alternate_sources_precede_slate_and_restore_two_boards(self):
        from unittest.mock import patch
        with patch.dict("sys.modules", {"wayback_v4_slate_coverage": audit}):
            spec = importlib.util.spec_from_file_location("alternate", ROOT / "wayback_first_start_alternates.py")
            alternate = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(alternate)
        found = list(alternate.alternatives())
        self.assertEqual({r[2] for r in found}, {"2023020358", "2023020359"})
        self.assertTrue(all(r[5] < r[3] <= r[4] for r in found))
        with (ROOT / "wayback_first_start_alternates.csv").open(newline="") as stream:
            reader = csv.reader(stream)
            next(reader)
            self.assertEqual(list(reader), [list(r) for r in found])

    def test_weekly_phase_ledger_reproduces_selection(self):
        from unittest.mock import patch
        with patch.dict("sys.modules", {"wayback_v4_slate_coverage": audit}):
            spec = importlib.util.spec_from_file_location("weekly", ROOT / "wayback_weekly_coverage.py")
            weekly = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(weekly)
        selected = {r["game_id"] for r in audit.read("wayback_pregame_boards_v4_selection.csv")}
        calculated = list(weekly.coverage(audit.read("historical_market_recovery_index.csv"), selected))
        self.assertEqual(sum(r[3] for r in calculated), 4198)
        self.assertEqual(sum(r[4] for r in calculated if r[1] == "regular"), 190)
        with (ROOT / "wayback_weekly_coverage.csv").open(newline="") as stream:
            reader = csv.reader(stream)
            next(reader)
            self.assertEqual(list(reader), [list(map(str, r)) for r in calculated])

    def test_selected_sides_preserve_source_fields_and_schedule(self):
        from unittest.mock import patch
        with patch.dict("sys.modules", {"wayback_v4_slate_coverage": audit}):
            spec = importlib.util.spec_from_file_location("sides", ROOT / "wayback_v4_selected_sides.py")
            sides = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sides)
        rows = sorted(sides.materialize(), key=lambda r: (r["league_start_utc"], r["game_id"],
                                                          sides.EXPECTED.index((r["market"], r["side"]))))
        self.assertEqual(rows, audit.read("wayback_v4_selected_sides.csv"))
        self.assertEqual(len(rows), 1218)
        self.assertEqual(len({(r["game_id"], r["market"], r["side"]) for r in rows}), 1218)

    def test_raw_replay_rejects_changed_price_even_with_matching_ids(self):
        import hashlib
        import json
        import tempfile
        spec = importlib.util.spec_from_file_location("raw", ROOT / "wayback_v4_verify_raw.py")
        raw = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(raw)
        price = {"id": "4", "american": "+100"}
        side = {"id": "3", "type": "A", "price": price, "status": "O", "competitorId": "away"}
        market = {"id": "2", "description": "Moneyline", "outcomes": [side], "status": "O",
                  "period": {"description": "Game", "main": True, "live": False}}
        event = {"id": "1", "live": False, "type": "GAMEEVENT", "sport": "HCKY", "status": "U",
                 "competitors": [{"id": "away", "home": False}], "startTime": 111,
                 "displayGroups": [{"description": "Game Lines", "markets": [market]}]}
        body = json.dumps([{"events": [event]}]).encode()
        row = dict(response_sha256=hashlib.sha256(body).hexdigest(), book_event_id="1", market_id="2",
                   outcome_id="3", price_id="4", book_start_ms="111", market="Moneyline",
                   side="A", american="+100", handicap="")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "response").write_bytes(body)
            self.assertEqual(raw.verify(path, [row]), (1, 0, 1))
            with self.assertRaises(ValueError):
                raw.verify(path, [dict(row, american="+105")])

            for target, field, invalid in [(market, "status", "S"), (side, "status", "S"),
                                           (market["period"], "main", False),
                                           (event["competitors"][0], "home", True)]:
                with self.subTest(field=field, invalid=invalid):
                    original = target[field]
                    target[field] = invalid
                    body = json.dumps([{"events": [event]}]).encode()
                    (path / "response").write_bytes(body)
                    with self.assertRaises(ValueError):
                        raw.verify(path, [dict(row, response_sha256=hashlib.sha256(body).hexdigest())])
                    target[field] = original
