"""Synthetic tests: NCAABB verified cash on the daily common rows and the shared tracked start.

Every account snapshot, history run and score here is made up in a temporary directory; no
live database, network or private file is read.
"""
import copy
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC, date, datetime
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

from gambling.betsheets.ncaabb import attach_structural_segment
from gambling.betsheets.ncaabb.running_cash import V4_RELEASE as HISTORY_VERSION
from gambling.betsheets.ncaabb.verified_cash import (
    CASH_FIELDS,
    V4_MODEL_RELEASE,
    TrackedCoverageError,
    add_cash,
    classify,
    tracked_start,
)
from gambling.core.quotes import QuoteSide
from gambling.models.base import (
    BLOCKED,
    NOT_EVALUATED_BY_MODEL,
    PUSH_ZERO_BY_LINE,
    QUALIFIED,
    SCORED,
    UNCONDITIONAL,
    ScoreRow,
)
from gambling.models.ncaabb.v4_legacy import CHAMPION
from gambling.scoring.sheet import assemble

CT = ZoneInfo("America/Chicago")
ROOT = Path(__file__).resolve().parents[1]
V5 = "NCAABB_V5_PROSPECTIVE_FREEZE_2026"
TIP = "2026-12-22T01:00:00Z"
END = datetime(2026, 12, 21, 6, 0, tzinfo=UTC)  # Monday 00:00 CT
FIRST_EXPORT_UTC = "2026-09-20T05:00:00Z"  # Sept 20 00:00 CT
OPENING_UTC = "2026-09-19T05:00:00Z"  # Sept 19 00:00 CT
END_UTC = "2026-12-21T06:00:00Z"


def ct(y, m, d):
    return datetime(y, m, d, tzinfo=CT)


def ticket(ref, settled, net, stake=1100, market="Spread", segment="SEG_A"):
    return dict(ref=ref, state="SETTLED", settled=settled, version=HISTORY_VERSION, market=market,
                segment=segment, net=net, stake=stake, score_ids="s-" + ref, decision="ORIGINAL")


TICKETS = [
    ticket("a", "2026-12-10T03:00:00Z", 1000),   # inside 4W and YTD
    ticket("b", "2026-10-05T03:00:00Z", -1100),  # YTD only
    ticket("pre", "2026-08-15T03:00:00Z", 5000),  # July/August, before tracking: never counted
    ticket("t", "2026-12-12T03:00:00Z", 900, market="Total", segment="SEG_T"),
]


class Fixture:
    """A throwaway accounts snapshot plus the history dict ``ncaabb_history.refresh`` would return."""

    def __init__(self, test, windows, *, span=None, tickets=None, run=7):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        test.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        self.accounts = folder / "accounts.sqlite"
        db = sqlite3.connect(self.accounts)
        db.executescript(
            """create table dq_runs(run_id integer, status text, started_utc text, raw_transactions integer);
            create table import_runs(import_id integer, started_utc text);
            create table raw_transactions(x);
            create table coverage_windows(from_utc text, to_utc text, covers integer, status text);
            create view latest_passed_run as
              select run_id from dq_runs where status='PASSED' order by run_id desc limit 1;"""
        )
        db.execute("insert into dq_runs values(?, 'PASSED', '2026-12-21T07:00:00Z', 0)", (run,))
        db.execute("insert into import_runs values(1, '2026-12-21T06:30:00Z')")
        db.executemany("insert into coverage_windows values(?,?,1,'COMPLETE')", windows)
        db.commit()
        db.close()
        self.config = folder / "ncaabb.json"
        self.config.write_text(json.dumps({"accounts": str(self.accounts)}), encoding="utf-8")
        first, stop, year, end, complete = span or (date(2026, 11, 23), date(2026, 12, 21), ct(2026, 9, 20),
                                                    END, True)
        self.history = dict(run_id=1, dq=7, fingerprint="f" * 64, span=(first, stop, year, end, complete),
                            rows=copy.deepcopy(TICKETS if tickets is None else tickets), )

    def run(self, rows, freshness=None):
        # the fixture's accounts snapshot is deliberately minimal (no ticket table), which the shared freshness check
        # treats as unassessable (fail closed); these tests are about NCAABB windows, so its verdict is supplied
        with patch("gambling.accounts.ncaabb_history.refresh", return_value=copy.deepcopy(self.history)), \
                patch("gambling.accounts.freshness.blocking_reason", return_value=freshness):
            return add_cash(rows, self.config)


def quote(event, market, side, selection, line, odds, qid):
    return QuoteSide("NCAABB", event, TIP, "Away U", "Home U", market, side, selection, line, odds, qid,
                     "2026-12-21T20:00:00Z", "OFFERED_PREGAME")


def scored(release, qid, segment=None, p=0.6):
    diag = {"full_segment": segment} if segment else {}
    return ScoreRow(release, qid, SCORED, p, 1 - p, 0.0, probability_basis=UNCONDITIONAL,
                    push_probability_status=PUSH_ZERO_BY_LINE, action_class=QUALIFIED, recorded_role="CHAMPION",
                    original_tier="T1", diagnostics=diag)


def live_rows():
    """Real ``assemble`` output (V4 champion + a V5 shadow) with segments attached from the scores."""
    quotes = [
        quote("E1", "Spread", "Away", "Away U -3.5", -3.5, -110, "q1a"),
        quote("E1", "Spread", "Home", "Home U +3.5", 3.5, -110, "q1h"),
        quote("E1", "Total", "Over", "Over 140.5", 140.5, -110, "q1o"),
        quote("E1", "Total", "Under", "Under 140.5", 140.5, -110, "q1u"),
        quote("E2", "Spread", "Away", "Away U -1.5", -1.5, -110, "q2a"),
        quote("E2", "Spread", "Home", "Home U +1.5", 1.5, -110, "q2h"),
    ]
    scores = [
        scored(CHAMPION, "q1a", "SEG_A"),
        ScoreRow(CHAMPION, "q1h", NOT_EVALUATED_BY_MODEL, recorded_role="CHAMPION",
                 reason="MODEL_EVALUATES_SELECTED_SIDE_ONLY"),
        scored(CHAMPION, "q1o", "SEG_T"),
        ScoreRow(CHAMPION, "q1u", NOT_EVALUATED_BY_MODEL, recorded_role="CHAMPION",
                 reason="MODEL_EVALUATES_SELECTED_SIDE_ONLY"),
        ScoreRow(CHAMPION, "q2a", BLOCKED, reason="PREPARER_BLOCKED"),
        ScoreRow(CHAMPION, "q2h", BLOCKED, reason="PREPARER_BLOCKED"),
        scored(V5, "q1a", "SEG_A"),   # a shadow release with the same segment text and quote
        scored(V5, "q1o", None),      # a shadow release that records no segment
    ]
    rows = assemble(quotes, scores, None, releases=[CHAMPION, V5])
    return attach_structural_segment(rows, scores), scores


def pick(rows, release, quote_id):
    (row,) = [r for r in rows if r["model_release_id"] == release and r["quote_id"] == quote_id]
    return row


class SegmentJoin(unittest.TestCase):
    def test_exact_release_and_quote_only(self):
        rows, _ = live_rows()
        self.assertEqual(pick(rows, CHAMPION, "q1a")["structural_segment"], "SEG_A")
        self.assertEqual(pick(rows, CHAMPION, "q1o")["structural_segment"], "SEG_T")
        self.assertEqual(pick(rows, V5, "q1a")["structural_segment"], "SEG_A")  # its own score's value
        self.assertIsNone(pick(rows, V5, "q1o")["structural_segment"])  # not copied from the V4 score
        for qid in ("q1h", "q1u", "q2a", "q2h"):  # not evaluated / blocked
            self.assertIsNone(pick(rows, CHAMPION, qid)["structural_segment"], qid)
        self.assertIsNone(pick(rows, V5, "q2a")["structural_segment"])  # unscored, no adapter row

    def test_scores_untouched(self):
        rows, scores = live_rows()
        plain = assemble([quote("E1", "Spread", "Away", "Away U -3.5", -3.5, -110, "q1a")], scores, None,
                         releases=[CHAMPION, V5])
        again = [{k: v for k, v in r.items() if k != "structural_segment"} for r in rows
                 if r["quote_id"] == "q1a"]
        self.assertEqual(plain, again)

    def test_package_imports_without_pandas(self):
        code = ("import sys; import gambling.betsheets.ncaabb.verified_cash as v, gambling.betsheets.ncaabb; "
                "print('pandas' in sys.modules)")
        out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(out.stdout.strip(), "False")


class Eligibility(unittest.TestCase):
    def row(self, **changes):
        base = dict(model_release_id=CHAMPION, model_status="SCORED", market="Spread", p_win="0.6",
                    p_win_given_decisive=None, ev=0.05, american_odds=-110, structural_segment="SEG_A")
        return dict(base, **changes)

    def test_live_schema_is_recognised(self):
        # Live V4 rows are unconditional: p_win_given_decisive is blank, market is title case.
        found, why = classify(self.row())
        self.assertIsNone(why)
        self.assertEqual((found["market"], found["probability"], found["segment"]), ("Spread", 0.6, "SEG_A"))
        found, _ = classify(self.row(market=" spread ", p_win=None, p_win_given_decisive="0.55"))
        self.assertEqual((found["market"], found["probability"]), ("Spread", 0.55))
        self.assertEqual(classify(self.row(market="total"))[0]["market"], "Total")
        self.assertEqual(classify(self.row(market="moneyline", ev="-0.02"))[0]["ev"], -0.02)

    def test_not_original_scored_v4(self):
        for changes in (
            dict(model_release_id=V5), dict(model_release_id=None), dict(model_release_id="NCAABB_V4_THROUGH2025"),
            dict(model_status="CONDITIONAL_SCORED"), dict(model_status="BLOCKED"), dict(model_status=None),
            dict(ev=None), dict(ev=""), dict(ev=float("nan")), dict(p_win=None), dict(p_win="x"),
            dict(american_odds=None), dict(market="parlay"), dict(market=None),
            dict(structural_segment=None), dict(structural_segment="  "),
            dict(retrospective=True), dict(source_kind="retrospective_archive"),
        ):
            found, why = classify(self.row(**changes))
            self.assertIsNone(found, changes)
            self.assertTrue(why, changes)


class AddCash(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture(self, [(FIRST_EXPORT_UTC, END_UTC)])
        self.rows, _ = live_rows()

    def test_values_windows_and_summary(self):
        before = copy.deepcopy(self.rows)
        info = self.fx.run(self.rows)
        row = pick(self.rows, CHAMPION, "q1a")
        self.assertEqual((row["four_bets"], row["four_pnl"]), (1, 10.0))  # ticket a only
        self.assertEqual((row["year_bets"], row["year_pnl"]), (2, -1.0))  # a + b; August ticket never counted
        self.assertEqual((row["cash_as_of"], row["cash_start"]), ("2026-12-21", "2026-09-20"))
        self.assertIn("fffffffffffff"[:12], row["history_note"])
        self.assertIn("2026-09-20 CT (first verified export day; 2026-09-19 unknown", row["history_note"])
        total = pick(self.rows, CHAMPION, "q1o")  # SEG_T: one ticket, in the four-week window only
        self.assertEqual((total["four_bets"], total["four_pnl"], total["year_bets"], total["year_pnl"]),
                         (1, 9.0, 1, 9.0))
        self.assertEqual((info["status"], info["fingerprint"], info["cash_as_of"], info["verified_start"]),
                         ("VERIFIED", "f" * 64, "2026-12-21", "2026-09-20"))
        self.assertEqual((info["rows"], info["eligible"], info["with_four"], info["with_year"]), (12, 2, 2, 2))
        json.dumps(info, allow_nan=False)
        self.assertNotIn("a", info.get("refs", ()))
        # model and quote columns are untouched by the cash join
        for old, new in zip(before, self.rows, strict=True):
            self.assertEqual(old, {k: v for k, v in new.items() if k not in CASH_FIELDS})

    def test_other_rows_stay_null(self):
        self.fx.run(self.rows)
        others = [r for r in self.rows if not (r["model_release_id"] == CHAMPION and r["quote_id"] in ("q1a", "q1o"))]
        self.assertEqual(len(others), 10)
        for r in others:  # V5 (even with the same segment text), blocked, not evaluated, unscored
            self.assertEqual([r[k] for k in CASH_FIELDS[:-1]], [None] * 6, (r["model_release_id"], r["quote_id"]))
            self.assertTrue(r["history_note"])

    def test_failed_freshness_assessment_withholds_ncaabb_cash(self):
        summary = self.fx.run(self.rows, freshness="SOURCE_UNAVAILABLE")
        self.assertEqual(summary["status"], "BLOCKED")
        self.assertIn("SOURCE_UNAVAILABLE", summary["reason"])
        row = pick(self.rows, CHAMPION, "q1o")
        self.assertEqual([row[k] for k in ("four_bets", "four_pnl", "year_bets", "year_pnl")], [None] * 4)
        self.assertIn("SOURCE_UNAVAILABLE", row["history_note"])

    def test_minimal_accounts_snapshot_is_unassessable_and_withholds_cash(self):
        from gambling.accounts import freshness
        freshness._MEMO.clear()
        with patch("gambling.accounts.ncaabb_history.refresh", return_value=copy.deepcopy(self.fx.history)):
            summary = add_cash(self.rows, self.fx.config)        # real freshness check on the stripped snapshot
        self.assertEqual(summary["status"], "BLOCKED")
        self.assertIn("SOURCE_UNAVAILABLE", summary["reason"])

    def test_no_ticket_is_none_not_zero(self):
        self.fx.history["rows"] = [t for t in self.fx.history["rows"] if t["segment"] != "SEG_T"]
        self.fx.run(self.rows)
        total = pick(self.rows, CHAMPION, "q1o")
        self.assertEqual([total[k] for k in ("four_bets", "four_pnl", "year_bets", "year_pnl")], [None] * 4)
        self.assertEqual((total["cash_as_of"], total["cash_start"]), ("2026-12-21", "2026-09-20"))
        self.assertIn("not a zero", total["history_note"])

    def test_segment_without_record_is_not_matched_by_market(self):
        pick(self.rows, CHAMPION, "q1a")["structural_segment"] = "SEG_OTHER"  # same market, different segment
        self.fx.run(self.rows)
        row = pick(self.rows, CHAMPION, "q1a")
        self.assertEqual([row[k] for k in ("four_bets", "four_pnl", "year_bets", "year_pnl")], [None] * 4)

    def test_blocked_when_cutoff_is_after_first_tip(self):
        late = Fixture(self, [(FIRST_EXPORT_UTC, END_UTC)],
                       span=(date(2026, 11, 23), date(2026, 12, 21), ct(2026, 9, 20),
                             datetime(2026, 12, 22, 2, 0, tzinfo=UTC), True))
        info = late.run(self.rows)
        self.assertEqual(info["status"], "BLOCKED")
        self.assertIn("after the first tip", info["reason"])
        for r in self.rows:
            self.assertEqual([r[k] for k in CASH_FIELDS[:-1]], [None] * 6)
            self.assertIn("unavailable", r["history_note"])

    def test_blocked_without_tip_times(self):
        for r in self.rows:
            r["start_time_utc"] = None
        self.assertEqual(self.fx.run(self.rows)["status"], "BLOCKED")

    def test_empty_history_gives_no_cash(self):
        self.fx.history["rows"] = []
        info = self.fx.run(self.rows)
        self.assertEqual((info["status"], info["with_four"], info["with_year"]), ("VERIFIED", 0, 0))
        self.assertIsNone(pick(self.rows, CHAMPION, "q1a")["four_bets"])

    def test_opening_day_when_complete(self):
        fx = Fixture(self, [(OPENING_UTC, END_UTC)], span=(date(2026, 11, 23), date(2026, 12, 21),
                                                           ct(2026, 9, 19), END, True))
        info = fx.run(self.rows)
        self.assertEqual(info["verified_start"], "2026-09-19")
        self.assertEqual(pick(self.rows, CHAMPION, "q1a")["cash_start"], "2026-09-19")
        self.assertNotIn("unknown", pick(self.rows, CHAMPION, "q1a")["history_note"])

    def test_four_week_before_tracked_start_is_withheld(self):
        fx = Fixture(self, [(FIRST_EXPORT_UTC, "2026-10-12T05:00:00Z")],
                     span=(date(2026, 9, 14), date(2026, 10, 12), ct(2026, 9, 20),
                           datetime(2026, 10, 12, 5, 0, tzinfo=UTC), True),
                     tickets=[ticket("x", "2026-09-17T03:00:00Z", 700), ticket("y", "2026-10-02T03:00:00Z", 100)])
        fx.run(self.rows)
        row = pick(self.rows, CHAMPION, "q1a")
        self.assertIsNone(row["four_bets"])  # window opens Sept 14, before tracking
        self.assertEqual((row["year_bets"], row["year_pnl"]), (1, 1.0))  # only the post-start ticket

    def test_interior_gap_withholds_year_keeps_four_week(self):
        fx = Fixture(self, [(FIRST_EXPORT_UTC, "2026-11-01T05:00:00Z"), ("2026-11-03T06:00:00Z", END_UTC)],
                     span=(date(2026, 11, 23), date(2026, 12, 21), ct(2026, 9, 20), END, False))
        info = fx.run(self.rows)
        row = pick(self.rows, CHAMPION, "q1a")
        self.assertEqual((row["four_bets"], row["four_pnl"]), (1, 10.0))
        self.assertEqual((row["year_bets"], row["year_pnl"]), (None, None))
        self.assertIn("year_withheld", info)
        self.assertIsNone(info["verified_start"])
        self.assertIn("withheld", row["history_note"])

    def test_january_reset(self):
        end = datetime(2027, 1, 11, 6, 0, tzinfo=UTC)
        fx = Fixture(self, [(FIRST_EXPORT_UTC, "2027-01-11T06:00:00Z")],
                     span=(date(2026, 12, 14), date(2027, 1, 11), ct(2027, 1, 1), end, True),
                     tickets=[ticket("old", "2026-12-20T03:00:00Z", 400), ticket("new", "2027-01-05T03:00:00Z", 200)])
        for r in self.rows:
            r["start_time_utc"] = "2027-01-12T01:00:00Z"
        info = fx.run(self.rows)
        row = pick(self.rows, CHAMPION, "q1a")
        self.assertEqual(info["verified_start"], "2027-01-01")
        self.assertEqual((row["year_bets"], row["year_pnl"]), (1, 2.0))  # 2026 ticket is not 2027 YTD
        self.assertEqual((row["four_bets"], row["four_pnl"]), (2, 6.0))  # 4W spans the reset


class TrackedStart(unittest.TestCase):
    def check(self, windows, year, **kw):
        fx = Fixture(self, windows, span=(date(2026, 11, 23), date(2026, 12, 21), year, END, True), **kw)
        return tracked_start(fx.history, fx.config)

    def test_first_verified_export_day(self):
        self.assertEqual(self.check([(FIRST_EXPORT_UTC, END_UTC)], ct(2026, 9, 20)), ct(2026, 9, 20))

    def test_opening_day_when_covered(self):
        self.assertEqual(self.check([(OPENING_UTC, END_UTC)], ct(2026, 9, 19)), ct(2026, 9, 19))
        self.assertEqual(self.check([("2026-09-01T05:00:00Z", END_UTC)], ct(2026, 9, 19)), ct(2026, 9, 19))

    def test_overlapping_windows_are_one_span(self):
        windows = [(FIRST_EXPORT_UTC, "2026-11-01T05:00:00Z"), ("2026-10-01T05:00:00Z", END_UTC)]
        self.assertEqual(self.check(windows, ct(2026, 9, 20)), ct(2026, 9, 20))

    def test_january_first_central(self):
        end = datetime(2027, 1, 11, 6, 0, tzinfo=UTC)
        fx = Fixture(self, [(FIRST_EXPORT_UTC, "2027-01-11T06:00:00Z")],
                     span=(date(2026, 12, 14), date(2027, 1, 11), ct(2027, 1, 1), end, True))
        self.assertEqual(tracked_start(fx.history, fx.config), ct(2027, 1, 1))

    def test_interior_gap_fails_closed(self):
        windows = [(FIRST_EXPORT_UTC, "2026-11-01T05:00:00Z"), ("2026-11-03T06:00:00Z", END_UTC)]
        with self.assertRaises(TrackedCoverageError):
            self.check(windows, ct(2026, 9, 20))

    def test_late_first_window_fails_closed(self):
        with self.assertRaises(TrackedCoverageError):  # nothing known about Sept 19-21: no inferred start
            self.check([("2026-09-22T05:00:00Z", END_UTC)], ct(2026, 9, 19))

    def test_january_gap_fails_closed(self):
        end = datetime(2027, 1, 11, 6, 0, tzinfo=UTC)
        fx = Fixture(self, [(FIRST_EXPORT_UTC, "2026-12-31T06:00:00Z"), ("2027-01-02T06:00:00Z", "2027-01-11T06:00:00Z")],
                     span=(date(2026, 12, 14), date(2027, 1, 11), ct(2027, 1, 1), end, False))
        with self.assertRaises(TrackedCoverageError):
            tracked_start(fx.history, fx.config)

    def test_inconsistent_history_and_stale_account_run_are_errors(self):
        fx = Fixture(self, [(FIRST_EXPORT_UTC, END_UTC)])
        fx.history["span"] = (*fx.history["span"][:2], ct(2026, 9, 19), *fx.history["span"][3:])
        with self.assertRaisesRegex(ValueError, "disagrees"):
            tracked_start(fx.history, fx.config)
        fx = Fixture(self, [(FIRST_EXPORT_UTC, END_UTC)])
        fx.history["dq"] = 6
        with self.assertRaisesRegex(ValueError, "Account run changed"):
            tracked_start(fx.history, fx.config)

    def test_export_board_uses_the_shared_helper(self):
        text = (ROOT / "gambling/betsheets/ncaabb_operational/export_board.py").read_text(encoding="utf-8")
        self.assertIn("verified_cash import TrackedCoverageError, tracked_start", text)
        self.assertNotIn('"2026-09-20"', text)


if __name__ == "__main__":
    unittest.main()
