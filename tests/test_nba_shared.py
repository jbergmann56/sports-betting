"""Shared NBA delivery guards. Never use the live account or score a new board."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from gambling.pipeline import run_archive
from scripts import nba_shared as shared


class SharedDelivery(unittest.TestCase):
    def test_central_run_and_invalid_path(self):
        self.assertEqual(shared.run_folder(Path("runs"), "20261221T041651Z"),
                         Path("runs/2026-12-20/20261221T041651Z"))
        with self.assertRaises(ValueError):
            shared.run_folder(Path("runs"), "../20261221T041651Z")

    def test_price_audit(self):
        paste = dict(description="A @ B", market="Spread", side="Away", line="+1.5",
                     odds_american="-110", snapshot_as_of_utc="paste", quote_status="OFFERED_PREGAME")
        book = dict(source_kind="PUBLIC_FEED_CAPTURE", away="A", home="B", market="Spread",
                    side="Away", line=1.5, american_odds=-110, event_id="1", quote_id="BOVADA:2",
                    quote_as_of_utc="public", quote_status="OFFERED_PREGAME", bookmaker="Bovada")

        def audit(*quotes):
            return list(shared.compare_prices([paste], quotes))[0]

        self.assertEqual(audit(book, dict(book, model="shadow"))[-1], "MATCH")
        self.assertEqual(audit(book)[5:11], ["paste", 1.5, -110, "1", "BOVADA:2", "public"])
        self.assertEqual(audit(dict(book, american_odds=-105))[-1], "DIFFERENT")
        self.assertEqual(audit(book, dict(book, event_id="3"))[-1], "AMBIGUOUS")
        self.assertEqual(audit(dict(book, bookmaker="Other"))[-1], "UNAVAILABLE")
        self.assertEqual(audit(dict(book, source_kind="PASTE"))[-1], "NO_PUBLIC_QUOTE")
        self.assertEqual(audit(dict(book, side="Home"))[-1], "NO_PUBLIC_QUOTE")
        paste["quote_status"] = "MISSING"
        self.assertEqual(audit(book)[-1], "MISSING_PASTED_QUOTE")

    def test_seal_and_ledger_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "betsheet_v1.json"
            ledger.write_text(json.dumps(dict(run_id=root.name, contract="betsheet_run_v1", rows=[])))
            meta = dict(run_id=root.name, sport="NBA", slates={},
                        sheet=dict(rows=0, json_sha256=shared.sha(ledger)))
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps(meta))
            run_archive.seal(root)
            self.assertEqual(shared.read_run(root)[1], [])
            ledger.write_text("{}")
            with self.assertRaisesRegex(ValueError, "Unverified run"):
                shared.read_run(root)

    def test_capture_csv_cannot_override_sealed_prices(self):
        with tempfile.TemporaryDirectory() as tmp, patch("gambling.db.ingest.load_capture") as load:
            load.return_value.manifest = {"sports": {"NBA": {"status": "OK"}}}
            load.return_value.board = [dict(sport="NBA", event_id="1", description="A @ B",
                                            start_utc="start", live=False, physical_game=True,
                                            provenance={}, quotes=[dict(odds_american=-110)])]
            (Path(tmp) / "quotes.csv").write_text("odds_american\n+200\n")
            with self.assertRaisesRegex(ValueError, "Quotes differ"):
                shared.capture_csv(tmp)

    def test_sealed_forecast_snapshot(self):
        from gambling.pipeline import nba_forecastcard as fc
        day = "2026-12-26"
        page = fc.load_page(b"unavailable", day + "T12:45Z", fc.PAGE_URL.format(date=day), 503)
        with tempfile.TemporaryDirectory() as tmp:
            folder = fc.save_snapshot(tmp, day, page)
            self.assertEqual(fc.recent_snapshot(tmp, day, day + "T13:00Z")["error"], "HTTP 503")
            self.assertIsNone(fc.recent_snapshot(tmp, day, day + "T12:44Z"))
            self.assertIsNone(fc.recent_snapshot(tmp, day, day + "T13:16Z"))
            (folder / "page.html").write_bytes(b"modified")
            self.assertIsNone(fc.recent_snapshot(tmp, day, day + "T13:00Z"))
