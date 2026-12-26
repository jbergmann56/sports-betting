"""Evidence-trust regressions for the NCAABB capture comparison bundle.

Synthetic, offline, stdlib only. Run: python -m unittest tests.test_ncaabb_comparison_pins

Pins: v5_shadow.model_sha256 must equal the frozen V5 parameters digest from phase4_pins.json;
trank.source_url must be https on barttorvik.com or a subdomain; null ids, malformed timestamps
and non-offered captured rows are rejected. Rejections leave every row untouched.
"""
from __future__ import annotations

import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.ncaabb import capture_comparisons as cc
from gambling.betsheets.ncaabb.capture_comparisons import ComparisonError, apply_comparisons, load_bundle

START, QUOTE = "2026-12-23T23:00:00+00:00", "2026-12-23T21:49:54+00:00"
CAPTURE_SHA = "c" * 64
FROZEN = "59e68d1af7a74378dcda6a132ca7362d1119e6373a5352993ff1c01b2f16d7e2"
PINS = Path(cc.__file__).resolve().parents[1] / "ncaabb_operational" / "phase4_pins.json"


def _row(market, side, line, odds, event="E1", **extra):
    return dict(sport="NCAABB", quote_status="OFFERED_PREGAME", event_id=event, start_time_utc=START, market=market, side=side, line=line,
                american_odds=odds, quote_id=f"BOVADA:{event}_{market}_{side}", quote_as_of_utc=QUOTE,
                model_release_id="NCAABB_V4_PROD_THROUGH2025", release_role="CHAMPION", status="LEAN", ev=0.01,
                **extra)


def rows():
    return [_row("Moneyline", "Away", None, -150.0), _row("Moneyline", "Home", None, 130.0),
            _row("Spread", "Away", -3.0, -110.0)]


def _rec(row, **extra):
    base = {k: row[k] for k in ("quote_id", "event_id", "market", "side", "line", "american_odds",
                                "start_time_utc", "quote_as_of_utc")}
    return {**base, **extra}


def v5_section(board, **kw):
    rec = _rec(board[2], data_cutoff_utc="2026-12-23T21:30:00+00:00", probability=0.55, tier="Lean")
    return {"release_id": cc.V5_RELEASE, "model_sha256": FROZEN, "snapshot_id": "snap1", "records": [rec], **kw}


def trank_section(board, **kw):
    recs = [_rec(board[0], forecast_as_of_utc="2026-12-23T21:30:00+00:00", probability=0.58),
            _rec(board[1], forecast_as_of_utc="2026-12-23T21:30:00+00:00", probability=0.42)]
    return {"source_name": "T-Rank", "source_url": "https://barttorvik.com/trank.php", "source_sha256": "b" * 64,
            "retrieved_utc": "2026-12-23T21:40:00+00:00", "records": recs, **kw}


def bundle_data(board, v5=None, trank=None):
    return {"schema": cc.SCHEMA, "slate_date": "2026-12-23", "capture_quotes_sha256": CAPTURE_SHA,
            "v5_shadow": v5 or v5_section(board), "trank": trank or trank_section(board)}


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.board = rows()

    def apply(self, data, board=None):
        path = self.dir / "bundle.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        bundle = load_bundle(path, hashlib.sha256(path.read_bytes()).hexdigest(), CAPTURE_SHA, "2026-12-23")
        return apply_comparisons(self.board if board is None else board, bundle)

    def assertBlocked(self, data, board=None, text=None):
        board = self.board if board is None else board
        before = copy.deepcopy(board)
        with self.assertRaises(ComparisonError) as ctx:
            self.apply(data, board)
        self.assertEqual(board, before, "a blocked bundle must not touch any row")
        if text:
            self.assertIn(text, str(ctx.exception))


class FrozenV5Digest(Base):
    def test_constant_matches_phase4_pins(self):
        pins = json.loads(PINS.read_text(encoding="utf-8"))
        self.assertEqual(pins["overlay/run28/v5/NCAABB_V5_FREEZE_PARAMETERS.json"], cc.V5_FROZEN_PARAMETERS_SHA256)
        self.assertEqual(cc.V5_FROZEN_PARAMETERS_SHA256, FROZEN)
        self.assertIn(FROZEN, cc.__doc__)

    def test_frozen_digest_accepted(self):
        summary = self.apply(bundle_data(self.board))
        self.assertEqual(summary["v5_shadow"]["model_sha256"], FROZEN)
        self.assertEqual(self.board[2]["v5_shadow_model_sha256"], FROZEN)

    def test_arbitrary_digests_rejected(self):
        for bad in ("a" * 64, "0" * 64, FROZEN[:-1] + ("0" if FROZEN[-1] != "0" else "1"),
                    # the V4 joblib digest is a real pin, but not the V5 parameters digest
                    "0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90"):
            with self.subTest(bad=bad):
                self.assertBlocked(bundle_data(self.board, v5=v5_section(self.board, model_sha256=bad)),
                                   text="frozen V5 parameters digest")

    def test_malformed_digest_rejected(self):
        for bad in (None, "", FROZEN[:-1], FROZEN + "0", 5):
            with self.subTest(bad=bad):
                self.assertBlocked(bundle_data(self.board, v5=v5_section(self.board, model_sha256=bad)))


class TrankDomain(Base):
    def test_barttorvik_and_subdomains_accepted(self):
        for url in ("https://barttorvik.com", "https://barttorvik.com/trank.php?date=20261223",
                    "https://www.barttorvik.com/trank.php", "https://api.data.barttorvik.com:443/x"):
            with self.subTest(url=url):
                board = rows()
                self.apply(bundle_data(board, trank=trank_section(board, source_url=url)), board)
                self.assertEqual(board[0]["trank_forecast_status"], "AVAILABLE_RESEARCH_BENCHMARK")

    def test_false_domains_rejected(self):
        for url in ("http://barttorvik.com/trank.php", "ftp://barttorvik.com/", "//barttorvik.com/",
                    "barttorvik.com", "https://example.invalid/trank", "https://barttorvik.com.evil.example/",
                    "https://notbarttorvik.com/", "https://evilbarttorvik.com/", "https://barttorvik.co/",
                    "https://barttorvik.com.cn/", "https://evil.example/barttorvik.com",
                    "https://evil.example/?u=https://barttorvik.com", "https://evil.example#barttorvik.com",
                    "https://barttorvik.com@evil.example/", "https://evil.example@barttorvik.com/",
                    "https://barttorvik.com:8443/", "https://barttorvik.com:443@evil.example/",
                    "https://evil.example\\@barttorvik.com/", "https://.barttorvik.com/", "https://barttorvik.com./",
                    "https://..barttorvik.com/", " https://barttorvik.com/", "https://barttorvik.com/ x",
                    "https://b\u0430rttorvik.com/", "HTTPS://barttorvik.com/", "https://", "", "   ", None, 7,
                    ["https://barttorvik.com"]):
            with self.subTest(url=url):
                self.assertBlocked(bundle_data(self.board, trank=trank_section(self.board, source_url=url)))


class NullIdsTimestampsAndOfferedRows(Base):
    def test_null_or_blank_ids_rejected(self):
        for field in ("quote_id", "event_id"):
            for bad in (None, "", "  ", 5):
                with self.subTest(section="v5", field=field, bad=bad):
                    v5 = v5_section(self.board)
                    v5["records"][0][field] = bad
                    self.assertBlocked(bundle_data(self.board, v5=v5))
                with self.subTest(section="trank", field=field, bad=bad):
                    tr = trank_section(self.board)
                    tr["records"][0][field] = bad
                    self.assertBlocked(bundle_data(self.board, trank=tr))
        for bad in (None, "", "  ", 3):
            with self.subTest(snapshot_id=bad):
                self.assertBlocked(bundle_data(self.board, v5=v5_section(self.board, snapshot_id=bad)))

    def test_null_captured_event_id_never_matches_the_string_none(self):
        board = rows()
        board[2]["event_id"] = None
        data = bundle_data(board)
        data["v5_shadow"]["records"][0]["event_id"] = "None"
        self.assertBlocked(data, board=board)

    def test_malformed_timestamps_rejected(self):
        bad_values = (None, "", "not-a-date", "2026-12-23", "2026-12-23T21:30:00", 20261223, 1.5,
                      " 2026-12-23T21:30:00+00:00", "2026-13-40T21:30:00+00:00", ["2026-12-23T21:30:00+00:00"])
        for bad in bad_values:
            with self.subTest(field="data_cutoff_utc", bad=bad):
                v5 = v5_section(self.board)
                v5["records"][0]["data_cutoff_utc"] = bad
                self.assertBlocked(bundle_data(self.board, v5=v5))
            with self.subTest(field="quote_as_of_utc", bad=bad):
                v5 = v5_section(self.board)
                v5["records"][0]["quote_as_of_utc"] = bad
                self.assertBlocked(bundle_data(self.board, v5=v5))
            with self.subTest(field="retrieved_utc", bad=bad):
                self.assertBlocked(bundle_data(self.board, trank=trank_section(self.board, retrieved_utc=bad)))
            with self.subTest(field="forecast_as_of_utc", bad=bad):
                tr = trank_section(self.board)
                tr["records"][0]["forecast_as_of_utc"] = bad
                self.assertBlocked(bundle_data(self.board, trank=tr))

    def test_non_offered_captured_rows_rejected(self):
        for label, change in (("live", {"quote_status": "OFFERED_LIVE"}), ("quote_status NOT_OFFERED", {"quote_status": "NOT_OFFERED"}),
                              ("quote_status SUSPENDED", {"quote_status": "SUSPENDED"}),
                              ("quote_status NOT_PREGAME", {"quote_status": "NOT_PREGAME"}),
                              ("quote_status blank", {"quote_status": None}),
                              ("status QUOTE_NOT_OFFERED", {"status": "QUOTE_NOT_OFFERED"}),
                              ("status NOT OFFERED", {"status": "NOT OFFERED"})):
            for idx, which in ((2, "v5"), (0, "trank")):
                with self.subTest(case=label, section=which):
                    board = rows()
                    board[idx].update(change)
                    self.assertBlocked(bundle_data(board), board=board)

    def test_row_without_price_rejected(self):
        for idx in (0, 2):
            board = rows()
            board[idx]["american_odds"] = None
            self.assertBlocked(bundle_data(rows()), board=board)

    def test_offered_rows_still_accepted(self):
        board = rows()
        for r in board:
            r["quote_status"] = "OFFERED_PREGAME"
        self.apply(bundle_data(board), board)
        self.assertEqual(board[2]["v5_shadow_status"], "AVAILABLE_RESEARCH_ONLY")
        self.assertEqual(board[0]["trank_forecast_status"], "AVAILABLE_RESEARCH_BENCHMARK")


if __name__ == "__main__":
    unittest.main()
