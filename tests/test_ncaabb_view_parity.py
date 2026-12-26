"""Synthetic tests: manual NCAABB features carried into the shared canonical inline board.

Covers reviewed comparison packets (optional History views, Verified original first), prior positive CSV
(``--previous``) movement, the inferred-week subtitle warning and the blocked-only default view.
No network, no database, no private data. The master-sheet writer is stubbed where ``publish`` is called.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from gambling.betsheets.ncaabb import from_research as fr
from gambling.betsheets.ncaabb import master_sheet
from gambling.betsheets.ncaabb import publish as pub
from tests import test_ncaabb_daily_score as daily_base
from tests.test_ncaabb_both_routes import FROM_RESEARCH, PUBLISH
from tests.test_ncaabb_from_research import Base, game, make_payload

PREV_HEADERS = ["Game ID", "Market", "Side", "Model", "Line", "Odds", "EV", "Bet"]
V4_SPREAD = ("ESPN_401", "Spread", "Away", "V4")
V4_TOTAL = ("ESPN_401", "Total", "Over", "V4")


def payload_of(html: str) -> dict:
    return json.loads(re.search(r'<script type="application/json" data-source>(.*?)</script>', html, re.S).group(1))


def pick(rows, key):
    return next(r for r in rows if (r["event_id"], r["market"], r["side"], r["model_label"]) == key)


class Previous(Base):
    def previous(self, rows, headers=PREV_HEADERS):
        path = self.dir / "previous.positive.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(headers)
            w.writerows(rows)
        return path

    def test_prior_fields_use_the_delivery_key(self):
        prev = self.previous([[*V4_SPREAD, "-2.5", "EVEN", "0.031", "Alpha -2.5"],
                              [*V4_TOTAL, "150.5", "-115", "0.02", "Over 150.5"]])
        out = fr.translate(make_payload(self.games), self.board(), previous=prev)
        spread, total = pick(out, V4_SPREAD), pick(out, V4_TOTAL)
        self.assertEqual((spread["prior_line"], spread["prior_odds"], spread["prior_ev"], spread["prior_bet"]),
                         (-2.5, 100.0, 0.031, "Alpha -2.5"))
        self.assertEqual(spread["prior_status"], fr.PRIOR_MATCHED)
        # Same side on the other model, and every other market, must not borrow the prior row.
        other = pick(out, ("ESPN_401", "Spread", "Away", "V5"))
        self.assertEqual((other["prior_status"], other.get("prior_line")), (fr.PRIOR_MISSING, None))
        self.assertEqual(total["prior_odds"], -115.0)

    def test_no_previous_adds_no_prior_fields(self):
        out = fr.translate(make_payload(self.games), self.board())
        self.assertFalse([r for r in out if any(k.startswith("prior_") for k in r)])

    def test_bad_previous_is_refused(self):
        dup = self.previous([[*V4_SPREAD, "-3", "100", "0.01", "x"], [*V4_SPREAD, "-3", "100", "0.01", "x"]])
        with self.assertRaisesRegex(ValueError, "duplicate identity"):
            fr.translate(make_payload(self.games), self.board(), previous=dup)
        short = self.previous([["ESPN_401", "Spread"]], headers=["Game ID", "Market"])
        with self.assertRaisesRegex(ValueError, "lacks required columns"):
            fr.translate(make_payload(self.games), self.board(), previous=short)
        blank = self.previous([["", "Spread", "Away", "V4", "-3", "100", "0.01", "x"]])
        with self.assertRaisesRegex(ValueError, "missing identity"):
            fr.translate(make_payload(self.games), self.board(), previous=blank)

    def movement(self, line, odds):
        prev = self.previous([[*V4_SPREAD, line, odds, "0.03", "Alpha"]])
        rows = fr.translate(make_payload(self.games), self.board(), previous=prev)
        data = pub.build_payload(rows)
        by = {(x["game"], x["market"], x["bet"], x["model"]): x for x in data["rows"]}
        return by[("Alpha @ Beta", "Spread", "Alpha -3", "V4")], data

    def test_movement_in_the_shared_record_matches_delivery(self):
        self.assertEqual(self.movement("-3", "EVEN")[0]["movement"], "Unchanged")
        self.assertEqual(self.movement("-2.5", "EVEN")[0]["movement"], "Line")  # line wins over price
        self.assertEqual(self.movement("-3", "-110")[0]["movement"], "Price")
        rec, data = self.movement("-3", "EVEN")
        text = "\n".join(rec["details"])
        self.assertIn("Previous line -3", text)
        self.assertIn("odds 100", text)
        self.assertIn("ev 0.03", text)
        # A positive row with no match on the prior sheet is labeled, not left blank.
        unmatched = [x for x in data["rows"] if x["model"] == "V5" and x["market"] == "Spread"]
        self.assertTrue(unmatched)
        self.assertEqual({x["movement"] for x in unmatched}, {"No previous signal"})

    def test_original_board_signal_is_not_overwritten(self):
        prev = self.previous([[*V4_SPREAD, "-3", "100", "0.03", "Alpha"]])
        with_prev = pick(fr.translate(make_payload(self.games), self.board(), previous=prev), V4_SPREAD)
        without = pick(fr.translate(make_payload(self.games), self.board()), V4_SPREAD)
        self.assertEqual(with_prev["new_vs_previous"], without["new_vs_previous"])


class Comparisons(Base):
    def rows(self, **kw):
        return fr.translate(make_payload(self.games, **kw), self.board())

    def test_structured_windows_indexed_by_source_row(self):
        payload = make_payload(self.games, comparisons=True)
        out = fr.translate(payload, self.board())
        for r, values in zip(out, payload["comparisons"]):
            self.assertEqual(r["comparison_cash"]["matched"]["four"],
                             None if values[0] is None else {"bets": 1, "pnl": 2.5})
            self.assertEqual(r["comparison_cash"]["similar"]["year"],
                             None if values[6] is None else {"bets": 9, "pnl": 1.5})
            self.assertTrue(r["comparison_note"])  # text note is still carried separately
        blocked = [r for r in out if r["status"] == "BLOCKED"]
        self.assertTrue(blocked)
        self.assertTrue(all(all(w is None for side in r["comparison_cash"].values() for w in side.values())
                            for r in blocked))
        v4 = pick(out, V4_SPREAD)
        self.assertEqual((v4["four_bets"], v4["four_pnl"]), (3, 12.5))  # verified original is untouched
        self.assertEqual((v4["year_bets"], v4["year_pnl"]), (7, -4.25))

    def test_no_packet_means_no_structured_field(self):
        self.assertTrue(all(r["comparison_cash"] is None for r in self.rows()))

    def test_zero_count_or_partial_window_is_unavailable_and_negative_count_refused(self):
        payload = make_payload(self.games, comparisons=True)
        i = next(n for n, r in enumerate(payload["allContracts"]) if r[11] is not None)
        payload["comparisons"][i] = [0, 0.0, 4, None, 5, 6.0, 9, 1.5]
        cash = fr.translate(payload, self.board())[i]["comparison_cash"]
        self.assertEqual((cash["matched"]["four"], cash["matched"]["year"]), (None, None))
        payload["comparisons"][i][0] = -1
        with self.assertRaisesRegex(ValueError, "non-negative integer"):
            fr.translate(payload, self.board())


class Run:
    """Publish into a temp dir with the master writer stubbed."""

    def __init__(self, rows, **kw):
        self.rows, self.kw = rows, kw

    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.patch = mock.patch.object(master_sheet, "write", return_value={"rows": len(self.rows)})
        self.write = self.patch.start()
        self.result = pub.publish(self.dir, self.rows, **self.kw)
        self.html = (self.dir / "inline.html").read_text(encoding="utf-8")
        self.data = payload_of(self.html)
        return self

    def __exit__(self, *exc):
        self.patch.stop()
        self.tmp.cleanup()


class HistoryViews(Base):
    def test_verified_original_is_first_and_every_row_has_all_views(self):
        rows = self.run_translate(comparisons=True)
        with Run(rows) as r:
            views = r.data["cashViews"]
            self.assertEqual(list(views), ["Verified original", "Similar tickets", "Retrospective segment"])
            self.assertEqual(views["Verified original"], "verified")
            self.assertEqual(set(r.data["cashNotes"]), set(views.values()))
            for note in r.data["cashNotes"].values():
                self.assertNotIn("sum", note.replace("Never add", ""))
            scored = [x for x in r.data["rows"] if x["ev"] is not None]
            for rec in r.data["rows"]:
                for name in views.values():
                    self.assertEqual(len(rec[name]), 2, (rec["game"], name))  # template destructures [four, year]
                self.assertEqual(rec["verified"], [rec["four"], rec["year"]])  # default view equals original cash
            v4 = next(x for x in scored if x["model"] == "V4" and x["market"] == "Spread")
            self.assertEqual(v4["verified"], [{"bets": 3, "pnl": 12.5}, {"bets": 7, "pnl": -4.25}])
            self.assertEqual(v4["matched"], [{"bets": 1, "pnl": 2.5}, {"bets": 4, "pnl": -3.0}])
            self.assertEqual(v4["similar"], [{"bets": 5, "pnl": 6.0}, {"bets": 9, "pnl": 1.5}])
            blocked = next(x for x in r.data["rows"] if x["ev"] is None)
            self.assertEqual((blocked["matched"], blocked["similar"]), ([None, None], [None, None]))

    def test_research_views_never_reach_original_cash_or_the_master_sheet(self):
        rows = self.run_translate(comparisons=True)
        before = json.dumps(rows, sort_keys=True)
        with Run(rows) as r:
            self.assertEqual(json.dumps(r.write.call_args.args[1], sort_keys=True), before)
            self.assertEqual(json.dumps(rows, sort_keys=True), before)
            for rec in r.data["rows"]:
                if rec["model"] == "V5":
                    self.assertIsNone(rec["four"])  # shadow has no original cash even though it has a research view
            self.assertTrue(any(x["matched"][0] for x in r.data["rows"] if x["model"] == "V5"))
            ledger = json.loads((r.dir / "ledger.json").read_text(encoding="utf-8"))
            self.assertIn("comparison_cash", ledger["rows"][0])

    def test_labeled_text_note_is_kept_with_the_do_not_add_warning(self):
        with Run(self.run_translate(comparisons=True)) as r:
            text = "\n".join(next(x for x in r.data["rows"] if x["ev"] is not None)["details"])
            self.assertIn("Research comparison (not original cash, do not sum)", text)
            self.assertIn("never add", text)

    def test_no_packet_keeps_the_template_exact_without_views(self):
        with Run(self.run_translate()) as r:
            self.assertNotIn("cashViews", r.data)
            self.assertFalse([x for x in r.data["rows"] if "matched" in x or "verified" in x])
            template = pub.TEMPLATE.read_text(encoding="utf-8-sig")
            root = r.result["inline"]["root_id"]
            self.assertEqual(r.html, template.replace("sports-board", root).replace("__PAYLOAD__", pub._compact(r.data)))

    def test_view_css_is_added_only_with_a_packet_and_template_file_is_unchanged(self):
        before = pub.TEMPLATE.read_bytes()
        with Run(self.run_translate(comparisons=True)) as r:
            self.assertIn("/* Standalone display of the optional NCAABB history comparison. */", r.html)
            self.assertEqual(r.html.count("</style>"), 1)
            self.assertNotIn("sports-board", r.html)
        self.assertEqual(pub.TEMPLATE.read_bytes(), before)


class WeekWarning(Base):
    def rows(self, week, **kw):
        games = [{**g, "season_week": week} for g in self.games]
        return fr.translate(make_payload(games, **kw), self.board(games))

    def test_inferred_week_warning_is_in_the_visible_subtitle_and_note(self):
        data = pub.build_payload(self.rows("8"), subtitle="NCAABB 2026-12-18 - inferred (research only)")
        self.assertIn("Week 8 transition uncertified", data["subtitle"])
        self.assertIn("inferred-week research only", data["subtitle"])
        self.assertTrue(data["note"].startswith("Week 8 transition uncertified."))
        rec = next(x for x in data["rows"] if x["ev"] is not None)
        self.assertIn("Week 8 transition uncertified. Any scores are inferred-week research only.", rec["details"])

    def test_warning_not_duplicated_and_absent_before_week_8(self):
        rows = self.rows("8")
        data = pub.build_payload(rows, subtitle="x · Week 8 transition uncertified")
        self.assertEqual(data["subtitle"].count("Week 8 transition uncertified"), 1)
        calm = pub.build_payload(self.rows("7"), subtitle="x")
        self.assertEqual(calm["subtitle"], "x")
        self.assertNotIn("uncertified", calm["note"])

    def test_non_integer_week_is_refused(self):
        with self.assertRaisesRegex(ValueError, "season_week"):
            self.rows("eight")


class BlockedOnlyDefault(Base):
    def blocked_rows(self):
        games = [{**g, "block_reason": "Missing rating"} for g in self.games]
        return fr.translate(make_payload(games), self.board(games))

    def test_all_blocked_opens_on_all_rows_with_a_reason_note(self):
        rows = self.blocked_rows()
        self.assertFalse([r for r in rows if r["ev"] is not None])
        with Run(rows) as r:
            self.assertIn('View:["All rows","Positive EV"]', r.html)
            self.assertNotIn('View:["Positive EV","All rows"]', r.html)
            self.assertTrue(r.data["note"].startswith("No model rows scored. Expand a matchup for the reason."))
            self.assertTrue(any("Missing rating" in "\n".join(x["details"]) for x in r.data["rows"]))
            template = pub.TEMPLATE.read_text(encoding="utf-8-sig")
            self.assertEqual(r.html.replace('View:["All rows","Positive EV"]', 'View:["Positive EV","All rows"]'),
                             template.replace("sports-board", r.result["inline"]["root_id"]).replace(
                                 "__PAYLOAD__", pub._compact(r.data)))

    def test_scored_rows_keep_positive_ev_first(self):
        with Run(self.run_translate()) as r:
            self.assertIn('View:["Positive EV","All rows"]', r.html)
            self.assertNotIn("No model rows scored", r.data["note"])

    def test_empty_board_is_not_reordered(self):
        html, _ = pub.render_inline({"rows": []})
        self.assertIn('View:["Positive EV","All rows"]', html)


class ForwardsPrevious(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name)
        run_dir = self.out / "run"
        run_dir.mkdir()
        report = dict(mode="archive", expected_export_rows=2, eligible=0)
        (run_dir / "report.json").write_text(json.dumps(report))
        (run_dir / "board.csv").write_text("game_id\nESPN_401\n")
        self.output = self.out / "board.xlsx"
        daily_base.write_delivery(run_dir, self.output, "BLOCKED - x")
        self.delivery = daily_base.daily_score.verify_delivery(self.output, report, True)
        self.calls = []

    def publish(self, **kw):
        calls = self.calls

        def translate(payload, board_csv, previous=None):
            calls.append(previous)
            return [{"event_id": "e1"}]

        def publish(run_dir, rows, **kwargs):
            (Path(run_dir) / "inline.html").write_text("<html></html>")
            return {}

        fakes = {FROM_RESEARCH: types.SimpleNamespace(translate=translate),
                 PUBLISH: types.SimpleNamespace(publish=publish)}
        with mock.patch.dict(sys.modules, fakes):
            return daily_base.daily_score.publish_shared(
                self.out, self.output, self.delivery, "rid", "sub", True, **kw)

    def test_previous_is_forwarded_to_translate(self):
        prev = self.out / "previous.positive.csv"
        self.publish(previous=prev)
        self.assertEqual(self.calls, [prev])

    def test_no_previous_keeps_the_two_argument_call(self):
        def old_translate(payload, board_csv):  # a translator that predates ``previous`` still works
            self.calls.append("old")
            return []

        with mock.patch.dict(sys.modules, {FROM_RESEARCH: types.SimpleNamespace(translate=old_translate),
                                           PUBLISH: types.SimpleNamespace(publish=lambda d, r, **k: {})}):
            daily_base.daily_score.publish_shared(self.out, self.output, self.delivery, "rid", "sub", True)
        self.assertEqual(self.calls, ["old"])

    def test_run_passes_the_manual_previous_to_the_shared_publication(self):
        daily_score = daily_base.daily_score
        basedir = self.out / "case"
        basedir.mkdir()
        root, pins = daily_base.write_root(basedir)
        paste = basedir / "paste.txt"
        paste.write_text(daily_base.PASTE)
        history = basedir / "history.json"
        history.write_text("{}")
        previous = basedir / "previous.positive.csv"
        previous.write_text("Game ID,Market,Side,Model,Line,Odds,EV,Bet\n")
        sources = basedir / "sources"
        daily_base.write_sources(sources, "2026-12-11T01:20:00Z")
        seen = []

        def export(run_dir, output, history_arg, **kwargs):
            seen.append(kwargs.get("previous"))
            daily_base.write_delivery(run_dir, output, "RESEARCH ONLY - shadow", 0.01)

        def build(day, quotes, src, prior, mode, *, now=None):
            return daily_base.rows("9")

        def translate(payload, board_csv, previous=None):
            seen.append(previous)
            return [{"event_id": "e1"}]

        def publish(run_dir, rows, **kwargs):
            (Path(run_dir) / "inline.html").write_text("<html></html>")
            return {}

        with (
            mock.patch.object(daily_score, "PINS", pins),
            mock.patch.object(daily_score, "export", export),
            mock.patch.dict(sys.modules, daily_features=types.SimpleNamespace(build=build)),
            mock.patch.dict(sys.modules, {FROM_RESEARCH: types.SimpleNamespace(translate=translate),
                                          PUBLISH: types.SimpleNamespace(publish=publish)}),
        ):
            daily_score.run(daily_base.DAY, "inferred", paste, sources, "2026-12-11T01:30:00Z", root,
                            basedir / "out", history, payload_only=True, previous=previous)
        self.assertEqual(seen, [previous, previous])  # the same file reaches export and the shared translation

    def test_translate_signature_accepts_optional_previous(self):
        import inspect

        params = inspect.signature(fr.translate).parameters
        self.assertEqual(list(params), ["payload", "board_csv", "previous"])
        self.assertIsNone(params["previous"].default)


if __name__ == "__main__":
    unittest.main()
