"""Synthetic tests: tracked-start windows for NCAABB running cash and delivery.

``gambling.accounts.ncaabb_attribution.windows`` returns the owner's tracked cash
start (2026-09-19 or 2026-09-20 CT in 2026, January 1 afterwards). These tests
use those realistic windows without touching any database file.
"""

import copy
import json
import sqlite3
import tempfile
import unittest
from datetime import UTC, date, datetime
from pathlib import Path
from unittest.mock import patch

from gambling.betsheets.ncaabb.running_cash import (
    BASE_HEADERS,
    HEADERS,
    apply_history as running_apply,
)
from gambling.betsheets.ncaabb_operational import delivery
from tests.test_ncaabb_delivery import game
from tests.test_ncaabb_running_cash import CT, board, contract, record

TRACK_19 = datetime(2026, 9, 19, tzinfo=CT)
TRACK_20 = datetime(2026, 9, 20, tzinfo=CT)
FIRST = date(2026, 11, 16)
MONDAY = date(2026, 12, 14)
END = datetime(2026, 12, 14, 6, 0, tzinfo=UTC)  # Mon 00:00 CT, before the Dec 18 tip

PRE_START = "2026-09-19T04:00:00Z"  # Sep 18 23:00 CT, before the tracked start
AT_START = "2026-09-19T05:00:00Z"  # Sep 19 00:00 CT exactly
OCT_14 = "2026-10-15T04:59:59Z"  # Oct 14 23:59:59 CT
OCT_15 = "2026-10-15T05:00:00Z"  # Oct 15 00:00 CT exactly
IN_4W = "2026-12-01T18:00:00Z"


def run(year, records, **kw):
    payload = board(contract())
    kw.setdefault("end", END)
    running_apply(payload, records, FIRST, MONDAY, year, kw.pop("end"), True, **kw)
    return payload


def ytd(payload):
    return payload["allContracts"][0][28:30]


def four(payload):
    return payload["allContracts"][0][26:28]


class RunningCashTrackedStartTests(unittest.TestCase):
    records = [
        record("pre", settled=PRE_START, net=700, stake=800),
        record("start", settled=AT_START, net=1000),
        record("four", settled=IN_4W, net=-300, stake=400),
    ]

    def test_september_19_start_counts_only_from_start(self):
        payload = run(TRACK_19, self.records)
        self.assertEqual(payload["headers"], list(HEADERS))
        row = payload["allContracts"][0]
        self.assertEqual(ytd(payload), [2, 7.0])  # excludes the Sep 18 CT ticket
        self.assertEqual(four(payload), [1, -3.0])
        # historical (all-time) fields keep exact cents, including pre-start cash
        self.assertEqual((row[20], row[21], row[25]), (3, 23.0, 14.0))

    def test_september_20_first_export_start(self):
        payload = run(
            TRACK_20, [*self.records, record("sep20", settled="2026-09-20T05:00:00Z")]
        )
        self.assertEqual(ytd(payload), [2, 7.0])  # opening-day ticket excluded
        self.assertEqual(four(payload), [1, -3.0])

    def test_explicit_four_complete_with_tracked_start(self):
        payload = run(TRACK_19, self.records, four_complete=False)
        self.assertEqual(four(payload), [None, None])
        self.assertEqual(ytd(payload), [2, 7.0])

    def test_frozen_january_first_replay_still_valid(self):
        payload = run(datetime(2026, 1, 1, tzinfo=CT), self.records)
        self.assertEqual(ytd(payload), [3, 14.0])

    def test_cross_year_window_with_january_start(self):
        payload = board(contract())
        running_apply(
            payload,
            [
                record("dec", settled="2026-12-20T18:00:00Z", net=500),
                record("jan", settled="2027-01-05T18:00:00Z", net=200),
            ],
            date(2026, 12, 14),
            date(2027, 1, 11),
            datetime(2027, 1, 1, tzinfo=CT),
            datetime(2027, 1, 11, 6, tzinfo=UTC),
            True,
            four_complete=True,
        )
        self.assertEqual(four(payload), [2, 7.0])
        self.assertEqual(ytd(payload), [1, 2.0])

    def test_only_allowed_starts(self):
        bad = [
            datetime(2026, 9, 21, tzinfo=CT),
            datetime(2026, 9, 18, tzinfo=CT),
            datetime(2026, 9, 19, 1, tzinfo=CT),
            datetime(2026, 10, 15, tzinfo=CT),
            datetime(2026, 1, 2, tzinfo=CT),
            datetime(2025, 9, 19, tzinfo=CT),  # same calendar day, wrong year
            datetime(2026, 9, 19),  # naive
        ]
        for year in bad:
            payload = board(contract())
            before = copy.deepcopy(payload)
            with self.subTest(year=year), self.assertRaises(ValueError):
                running_apply(payload, [], FIRST, MONDAY, year, END, True)
            self.assertEqual(payload, before)

    def test_tracked_start_must_share_cutoff_year(self):
        with self.assertRaises(ValueError):
            running_apply(
                board(contract()),
                [],
                date(2026, 12, 14),
                date(2027, 1, 11),
                TRACK_19,
                datetime(2027, 1, 11, 6, tzinfo=UTC),
                True,
                four_complete=True,
            )


def history_rows():
    items = [
        ("pre", PRE_START, 700, 800),
        ("start", AT_START, 1000, 1100),
        ("oct14", OCT_14, 50, 100),
        ("oct15", OCT_15, 2000, 1000),
        ("four", IN_4W, -300, 400),
    ]
    rows = []
    for ref, settled, net, stake in items:
        rows.append(
            dict(
                record(ref, settled=settled, net=net, stake=stake),
                decision="ORIGINAL",
                four=settled == IN_4W,
                year=True,
            )
        )
    return rows


class DeliveryApplyHistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = Path(self.tmp.name) / "ncaabb.json"
        self.config.write_text(json.dumps({"accounts": "accounts.sqlite"}))
        self.board = [game()]

    def history(self, year=TRACK_19):
        return dict(
            rows=history_rows(),
            span=(FIRST, MONDAY, year, END, True),
            dq=7,
            fingerprint="f" * 64,
        )

    def payload(self):
        return dict(
            headers=list(BASE_HEADERS),
            allContracts=[contract()],
            provenance=[],
        )

    def fake_read(self, start="2026-09-19T05:00:00Z"):
        def read(_path):
            db = sqlite3.connect(":memory:")
            db.execute(
                "create table coverage_windows(from_utc,to_utc,covers,status)"
            )
            db.execute(
                "insert into coverage_windows values(?,?,1,'COMPLETE')",
                (start, "2026-12-14T06:00:00Z"),
            )
            return db

        return read

    def apply(self, payload, history, report_start):
        with (
            patch("gambling.accounts.ncaabb_attribution.read", self.fake_read()),
            patch("gambling.accounts.ncaabb_attribution.require_current", lambda _db: 7),
        ):
            delivery.apply_history(payload, history, self.config, report_start, self.board)
        return payload

    def test_tracked_start_without_request_labels_columns(self):
        history = self.history()
        payload = self.apply(self.payload(), history, None)
        self.assertEqual(
            payload["headers"][26:30],
            [
                "4W bets",
                "4W P&L ($)",
                "YTD bets from 2026-09-19",
                "YTD P&L ($) from 2026-09-19",
            ],
        )
        row = payload["allContracts"][0]
        self.assertEqual(row[26:28], [1, -3.0])
        # YTD excludes the Sep 18 CT ticket; exact cents are preserved
        self.assertEqual(row[28:30], [4, (1000 + 50 + 2000 - 300) / 100])
        self.assertEqual(history["span"][2], TRACK_19)

    def test_request_before_tracked_start_is_clamped(self):
        history = self.history()
        payload = self.apply(self.payload(), history, "2026-01-01")
        self.assertEqual(payload["headers"][28], "YTD bets from 2026-09-19")
        row = payload["allContracts"][0]
        self.assertEqual(row[28:30], [4, (1000 + 50 + 2000 - 300) / 100])
        note = dict(payload["provenance"])["Reporting start"]
        self.assertIn("before the tracked start", note)
        self.assertEqual(history["span"][2], TRACK_19)

    def test_september_20_tracked_start_is_respected(self):
        history = self.history(TRACK_20)
        payload = self.apply(self.payload(), history, "2026-09-19")
        self.assertEqual(payload["headers"][28], "YTD bets from 2026-09-20")
        self.assertEqual(payload["allContracts"][0][28], 3)  # oct14, oct15, four
        self.assertEqual(history["span"][2], TRACK_20)

    def test_partial_start_counts_once_and_keeps_four_week(self):
        history = self.history()
        payload = self.apply(self.payload(), history, "2026-10-15")
        row = payload["allContracts"][0]
        self.assertEqual(row[28:30], [2, (2000 - 300) / 100])  # Oct 15 CT onward only
        self.assertEqual(row[26:28], [1, -3.0])  # four-week window unaffected
        self.assertEqual(row[20], 5)  # all-time verified bets unchanged
        self.assertEqual(
            payload["headers"][28:30],
            ["YTD bets from 2026-10-15", "YTD P&L ($) from 2026-10-15"],
        )
        self.assertEqual(history["span"][2], datetime(2026, 10, 15, tzinfo=CT))
        self.assertTrue(history["span"][4])
        self.assertEqual(len(payload["headers"]), len(HEADERS))
        flags = {r["ref"]: r["year"] for r in history["rows"]}
        self.assertEqual(
            flags, dict(pre=False, start=False, oct14=False, oct15=True, four=True)
        )

    def test_partial_start_requires_coverage(self):
        with (
            patch(
                "gambling.accounts.ncaabb_attribution.read",
                self.fake_read("2026-11-01T05:00:00Z"),
            ),
            patch("gambling.accounts.ncaabb_attribution.require_current", lambda _db: 7),
            self.assertRaisesRegex(ValueError, "not covered"),
        ):
            delivery.apply_history(
                self.payload(), self.history(), self.config, "2026-10-15", self.board
            )


class DisplayReleaseIdTests(unittest.TestCase):
    def test_v5_display_id_matches_registry(self):
        rows = []
        for market, sides in (
            ("Spread", ("Away", "Home")),
            ("Moneyline", ("Away", "Home")),
            ("Total", ("Over", "Under")),
        ):
            for side in sides:
                for model in ("V4", "V5"):
                    row = [None] * 30
                    row[:5] = ["4:00 PM", "A / B", market, side, "A -3"]
                    row[7], row[15], row[24] = model, "BLOCKED", "ESPN_1"
                    rows.append(row)
        payload = dict(
            boardDate="2026-12-18",
            cashAsOf="earlier archive",
            cashAttribution="Unavailable",
            allContracts=rows,
            headers=list(range(30)),
            provenance=[],
        )
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "board"
            delivery.deliver(payload, [game()], out, None, {})
            html = out.with_suffix(".html").read_text(encoding="utf8")
        self.assertIn("NCAABB_V5_PROSPECTIVE_SHADOW", html)
        self.assertNotIn("PROSPECTIVE_FREEZE_2026", html)
        self.assertIn("NCAABB_V4_PROD_THROUGH2025", html)


if __name__ == "__main__":
    unittest.main()
