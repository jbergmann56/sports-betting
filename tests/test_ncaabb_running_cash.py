"""Synthetic tests for the NCAABB verified running-cash board adapter."""

import copy
import json
import unittest
from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

from gambling.betsheets.ncaabb.running_cash import (
    BASE_HEADERS,
    HEADERS,
    LEVEL_EMPTY,
    LEVEL_UNSUPPORTED,
    LEVEL_VERIFIED,
    PROTECTED_COLUMNS,
    V4_RELEASE,
    apply_history,
)

CT = ZoneInfo("America/Chicago")
MONDAY = date(2026, 12, 21)
FIRST = date(2026, 11, 23)
YEAR = datetime(2026, 1, 1, tzinfo=CT)
END = datetime(2026, 12, 21, 6, 0, tzinfo=UTC)  # Mon 00:00 CT


def contract(
    model="V4", market="Spread", segment="SEG_A", ev=0.05, game="G1", side="Away"
):
    row = [None] * len(BASE_HEADERS)
    row[0], row[1], row[2], row[3] = "7:00 PM", "A / B", market, side
    row[7], row[17], row[24] = model, segment, game
    row[9], row[11] = (0.55, ev) if segment else (None, None)
    row[8] = "TIER1" if segment else None
    row[19] = "Market fallback"  # stale legacy value must be replaced
    row[20], row[25] = 99, 123.0
    return row


def board(*rows):
    rows = list(rows)
    return {
        "headers": list(BASE_HEADERS),
        "allContracts": rows,
        "positiveSignals": [],
        "boardDate": "2026-12-21",
    }


def record(
    ref,
    settled="2026-12-10T03:00:00Z",
    net=1000,
    stake=1100,
    state="SETTLED",
    version=V4_RELEASE,
    market="Spread",
    segment="SEG_A",
    score_ids="s1",
):
    return {
        "ref": ref,
        "state": state,
        "settled": settled,
        "version": version,
        "market": market,
        "segment": segment,
        "net": net,
        "stake": stake,
        "score_ids": score_ids,
    }


_OMIT = object()


def run(
    payload,
    records,
    complete=True,
    end=END,
    first=FIRST,
    monday=MONDAY,
    year=YEAR,
    four_complete=_OMIT,
):
    if four_complete is _OMIT:  # exercise the true default, not an explicit None
        return apply_history(payload, records, first, monday, year, end, complete)
    return apply_history(
        payload,
        records,
        first,
        monday,
        year,
        end,
        complete,
        four_complete=four_complete,
    )


CROSS_YEAR = {
    "first": date(2026, 12, 14),
    "monday": date(2027, 1, 11),
    "year": datetime(2027, 1, 1, tzinfo=CT),
    "end": datetime(2027, 1, 11, 6, tzinfo=UTC),
}


class RunningCashTests(unittest.TestCase):
    def test_adds_headers_and_exact_history(self):
        payload = board(contract())
        records = [
            record("r1"),  # in 4W and YTD
            record("r2", settled="2026-02-01T18:00:00Z", net=-1100),  # YTD only
            record("r3", settled="2025-12-01T18:00:00Z", net=500, stake=600),
        ]  # prior year
        result = run(payload, records)
        self.assertIs(result, payload)
        self.assertEqual(payload["headers"], list(HEADERS))
        row = payload["allContracts"][0]
        self.assertEqual(len(row), 30)
        self.assertEqual(row[19], LEVEL_VERIFIED)
        self.assertEqual(row[20], 3)
        self.assertEqual(row[21], 28.0)
        self.assertAlmostEqual(row[22], 4.0 / 3)
        self.assertAlmostEqual(row[23], 400 / 2800)
        self.assertEqual(row[25], 4.0)
        self.assertEqual(row[26:30], [1, 10.0, 2, -1.0])
        json.dumps(payload, allow_nan=False)

    def test_four_week_boundaries_use_central_dates(self):
        payload = board(contract())
        records = [
            record("before", settled="2026-11-23T05:59:59Z"),  # Nov 22 CT
            record("start", settled="2026-11-23T06:00:00Z", net=200),
            record("last", settled="2026-12-21T05:59:59Z", net=300),
        ]
        run(payload, records)
        self.assertEqual(payload["allContracts"][0][26:28], [2, 5.0])

    def test_requires_exact_version_market_segment_and_score_ids(self):
        payload = board(contract())
        records = [
            record("ok"),
            record("v", version="NCAABB_V5_SHADOW"),
            record("nov", version=None),
            record("m", market="Total"),
            record("seg", segment="SEG_A "),
            record("noseg", segment=None),
            record("ids", score_ids=None),
            record("blank", score_ids="  "),
            record("void", state="VOID", net=0),
            record("open", state="OPEN", settled=None, net=0),
        ]
        run(payload, records)
        self.assertEqual(payload["allContracts"][0][20], 1)

    def test_unsupported_and_empty_rows_are_null_without_fallback(self):
        payload = board(
            contract(model="V5"),
            contract(segment=None, ev=None, side="Home"),
            contract(segment="SEG_B", game="G2"),
        )
        run(payload, [record("r1")])
        v5, unscored, empty = payload["allContracts"]
        self.assertEqual(v5[19], LEVEL_UNSUPPORTED)
        self.assertEqual(unscored[19], LEVEL_UNSUPPORTED)
        self.assertEqual(empty[19], LEVEL_EMPTY)
        for row in (v5, unscored, empty):
            self.assertEqual(
                [row[i] for i in (20, 21, 22, 23, 25, 26, 27, 28, 29)], [None] * 9
            )

    def test_incomplete_coverage_nulls_periods_but_keeps_available_history(self):
        payload = board(contract())
        run(payload, [record("r1")], complete=False)
        row = payload["allContracts"][0]
        self.assertEqual(row[20], 1)
        self.assertEqual(row[26:30], [None] * 4)

    def test_cutoff_before_window_end_nulls_four_week(self):
        payload = board(contract())
        run(payload, [record("r1")], end=datetime(2026, 12, 15, tzinfo=UTC))
        row = payload["allContracts"][0]
        self.assertEqual(row[26:28], [None, None])
        self.assertEqual(row[28:30], [1, 10.0])

    def test_window_crossing_january_is_not_asserted(self):
        payload = board(contract())
        run(
            payload,
            [record("r1", settled="2027-01-03T18:00:00Z")],
            first=date(2026, 12, 14),
            monday=date(2027, 1, 11),
            year=datetime(2027, 1, 1, tzinfo=CT),
            end=datetime(2027, 1, 11, 6, tzinfo=UTC),
        )
        self.assertEqual(payload["allContracts"][0][26:30], [None, None, 1, 10.0])

    def test_four_complete_true_permits_four_week_when_ytd_incomplete(self):
        payload = board(contract())
        run(payload, [record("r1")], complete=False, four_complete=True)
        self.assertEqual(payload["allContracts"][0][26:30], [1, 10.0, None, None])

    def test_four_complete_true_permits_cross_year_window(self):
        payload = board(contract())
        records = [
            record("dec", settled="2026-12-20T18:00:00Z", net=500),
            record("jan", settled="2027-01-03T18:00:00Z"),
        ]
        run(payload, records, four_complete=True, **CROSS_YEAR)
        self.assertEqual(payload["allContracts"][0][26:30], [2, 15.0, 1, 10.0])
        payload = board(contract())
        run(payload, records, complete=False, four_complete=True, **CROSS_YEAR)
        self.assertEqual(payload["allContracts"][0][26:30], [2, 15.0, None, None])

    def test_four_complete_true_still_requires_cutoff_through_window_end(self):
        payload = board(contract())
        run(
            payload,
            [record("r1")],
            four_complete=True,
            end=datetime(2026, 12, 21, 5, 59, 59, tzinfo=UTC),
        )
        self.assertEqual(payload["allContracts"][0][26:30], [None, None, 1, 10.0])

    def test_four_complete_false_withholds_four_week_only(self):
        payload = board(contract())
        run(payload, [record("r1")], complete=True, four_complete=False)
        row = payload["allContracts"][0]
        self.assertEqual(row[20], 1)
        self.assertEqual(row[26:30], [None, None, 1, 10.0])

    def test_four_complete_explicit_none_matches_default(self):
        cases = [
            ({}, "2026-12-10T03:00:00Z"),
            ({"complete": False}, "2026-12-10T03:00:00Z"),
            ({"end": datetime(2026, 12, 15, tzinfo=UTC)}, "2026-12-10T03:00:00Z"),
            (CROSS_YEAR, "2027-01-03T18:00:00Z"),
        ]
        for kwargs, settled in cases:
            default, explicit = board(contract()), board(contract())
            run(default, [record("r1", settled=settled)], **kwargs)
            run(explicit, [record("r1", settled=settled)], four_complete=None, **kwargs)
            self.assertEqual(default, explicit)

    def test_four_complete_must_be_keyword_none_or_bool(self):
        for bad in (1, 0, "true", 1.0):
            payload = board(contract())
            before = copy.deepcopy(payload)
            with self.assertRaises(ValueError):
                run(payload, [record("r1")], four_complete=bad)
            self.assertEqual(payload, before)
        with self.assertRaises(TypeError):
            apply_history(board(contract()), [], FIRST, MONDAY, YEAR, END, True, True)

    def test_empty_period_is_null_not_zero(self):
        payload = board(contract())
        run(payload, [record("r1", settled="2026-03-01T18:00:00Z")])
        self.assertEqual(payload["allContracts"][0][26:30], [None, None, 1, 10.0])

    def test_identical_duplicates_counted_once_and_inconsistent_fail_closed(self):
        payload = board(contract())
        run(payload, [record("r1"), record("r1")])
        self.assertEqual(payload["allContracts"][0][20], 1)
        payload = board(contract())
        before = copy.deepcopy(payload)
        with self.assertRaises(ValueError):
            run(payload, [record("r1"), record("r1", net=999)])
        self.assertEqual(payload, before)

    def test_does_not_mutate_scores_or_records_and_refreshes_positives(self):
        neg = contract(ev=-0.02, side="Home")
        payload = board(contract(), neg)
        payload["positiveSignals"] = [list(neg)]  # stale
        protected = [[r[i] for i in PROTECTED_COLUMNS] for r in payload["allContracts"]]
        records = [record("r1")]
        records_before = copy.deepcopy(records)
        run(payload, records)
        self.assertEqual(records, records_before)
        self.assertEqual(
            protected,
            [[r[i] for i in PROTECTED_COLUMNS] for r in payload["allContracts"]],
        )
        self.assertEqual(payload["positiveSignals"], [payload["allContracts"][0]])
        self.assertEqual(
            payload["allContracts"][1][20], 1
        )  # negative-EV scored row still gets history

    def test_rerun_on_extended_payload_is_idempotent(self):
        payload = board(contract())
        run(payload, [record("r1")])
        once = copy.deepcopy(payload)
        run(payload, [record("r1")])
        self.assertEqual(payload, once)

    def test_invalid_inputs_fail_closed(self):
        bad = [
            lambda p: run(p, [record("r1", net=1.5)]),
            lambda p: run(p, [record("r1", stake=True)]),
            lambda p: run(p, [record("r1", state="CASHED_OUT")]),
            lambda p: run(p, [record("r1", settled="2026-12-10T03:00:00")]),
            lambda p: run(
                p, [record("r1", settled="2026-12-22T00:00:00Z")]
            ),  # after cutoff
            lambda p: run(p, [dict(record("r1"), extra=1)]),
            lambda p: run(p, [record("")]),
            lambda p: run(p, [], complete=1),
            lambda p: run(p, [], monday=date(2026, 12, 22), first=date(2026, 11, 24)),
            lambda p: run(p, [], first=date(2026, 11, 30)),
            lambda p: run(p, [], monday=datetime(2026, 12, 21)),
            lambda p: run(p, [], year=datetime(2026, 1, 1)),
            lambda p: run(p, [], year=datetime(2026, 1, 2, tzinfo=CT)),
            lambda p: run(p, [], end=datetime(2025, 12, 31, tzinfo=CT)),
        ]
        for call in bad:
            payload = board(contract())
            before = copy.deepcopy(payload)
            with self.assertRaises(ValueError):
                call(payload)
            self.assertEqual(payload, before)

    def test_unexpected_headers_or_row_width_rejected(self):
        payload = board(contract())
        payload["headers"][20] = "Bets"
        with self.assertRaises(ValueError):
            run(payload, [])
        payload = board(contract())
        payload["allContracts"][0].append(None)
        with self.assertRaises(ValueError):
            run(payload, [])


if __name__ == "__main__":
    unittest.main()
