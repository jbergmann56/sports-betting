"""NCAABB shared publish step (ledger.json + inline.html + master sheet). Synthetic rows only, no network/DB.

Run: python -m unittest tests.test_ncaabb_publish
"""
from __future__ import annotations

import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gambling.betsheets.ncaabb import master_sheet, publish as pub

TEMPLATE = Path(pub.TEMPLATE)
REQUIRED = {"utc", "time", "game", "contract", "bet", "market", "odds", "model", "tier", "ev", "external", "full",
            "adjusted", "diagnostic", "role", "status", "signal", "movement", "betStatus", "four", "year", "details"}

POS = dict(
    sport="NCAABB", event_id="CLIX0000", start_time_utc="2026-12-30T23:00:00+00:00",
    start_time_ct="2026-12-30 05:00 PM CT", away="St. Johns", home="Providence", market="Moneyline",
    side="Away", selection="St. Johns", line="", american_odds="-150.0", bookmaker="Bovada",
    quote_status="OFFERED_PREGAME", quote_id="CLIX0000_Moneyline_Away", quote_as_of_utc="2026-12-30T16:00:00+00:00",
    score_as_of_utc="2026-12-30T16:02:00+00:00", model_release_id="NCAABB_V4_PROD_THROUGH2025",
    release_role="", release_wager_authorized="", recorded_role="CHAMPION", original_tier="Lean",
    ev_basis="UNCONDITIONAL", p_win="0.6", p_loss="0.4", p_push="0.0", ev="0.005", full_kelly="0.007",
    adjusted_kelly="0.006", adjusted_kelly_method="V4_EVIDENCE_FACTOR_HEURISTIC",
    status="QUALIFIED_NOT_WAGER_AUTHORIZED", new_vs_previous="NO_PREVIOUS_SHEET",
)
BLOCKED = dict(event_id="CLIX0001", start_time_utc="2026-12-30T21:00:00+00:00", away="Alpha", home="Beta",
               market="Spread", selection="Alpha", line="-3.5", american_odds="-110", model_release_id="NCAABB_V5_X_2026",
               status="BLOCKED", status_reason="STALE_FEATURES", ev="", new_vs_previous="NEW")
SPARSE = dict(event_id="CLIX0002")


def payload_of(html: str) -> dict:
    m = re.search(r'<script type="application/json" data-source>(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


class Run:
    """Publish into a temp dir with the master writer stubbed (another developer extends it)."""

    def __init__(self, rows, **kw):
        self.rows, self.kw = rows, kw

    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.patch = mock.patch.object(master_sheet, "write", return_value={"rows": 1})
        self.write = self.patch.start()
        self.result = pub.publish(self.dir, self.rows, **self.kw)
        self.html = (self.dir / "inline.html").read_text(encoding="utf-8")
        self.data = payload_of(self.html)
        return self

    def __exit__(self, *exc):
        self.patch.stop()
        self.tmp.cleanup()


class Template(unittest.TestCase):
    def test_template_contract_still_holds(self):
        t = TEMPLATE.read_text(encoding="utf-8-sig")
        self.assertEqual(t.count("__PAYLOAD__"), 1)
        heads = re.findall(r'<th scope="col"[^>]*>(.*?)</th>', t)
        self.assertEqual(len(heads), 8)
        self.assertIn('View:["Positive EV","All rows"]', t)  # positive EV by default
        for name in ("Role", "Model", "Tier", "Market", "Status", "Signal", "Movement", "Bet status"):
            self.assertIn(name, t)

    def test_output_is_the_exact_template_with_root_and_payload_substituted(self):
        with Run([POS, BLOCKED], run_id="R1") as r:
            root = r.result["inline"]["root_id"]
            payload = pub._compact(r.data)
            expected = TEMPLATE.read_text(encoding="utf-8-sig").replace("sports-board", root).replace("__PAYLOAD__", payload)
            self.assertEqual(r.html, expected)
            self.assertNotIn("sports-board", r.html)
            self.assertIn(f'<section id="{root}">', r.html)
            self.assertTrue(root.startswith("ncaabb-"))

    def test_payload_escapes_less_than_even_in_hostile_text(self):
        row = {**POS, "selection": "</script><img src=x onerror=alert(1)>", "status_reason": "<!-- x -->"}
        with Run([row]) as r:
            body = re.search(r'data-source>(.*?)</script>', r.html, re.S).group(1)
            self.assertNotIn("<", body)
            self.assertIn("\\u003c", body)
            self.assertEqual(r.data["rows"][0]["bet"], row["selection"])  # round-trips exactly
            self.assertEqual(r.html.count("</script>"), 2)  # only the template's own two script closes

    def test_changed_template_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "t.html"
            bad.write_text("<section id=\"sports-board\"></section>", encoding="utf-8")
            with self.assertRaises(ValueError):
                pub.render_inline({"rows": []}, template_path=bad)


class Records(unittest.TestCase):
    def test_every_required_field_present_and_typed(self):
        with Run([POS, BLOCKED, SPARSE]) as r:
            for rec in r.data["rows"]:
                self.assertTrue(REQUIRED <= set(rec), REQUIRED - set(rec))
                self.assertIsInstance(rec["details"], list)
                self.assertTrue(all(isinstance(x, str) for x in rec["details"]))
                self.assertTrue(rec["four"] is None or "bets" in rec["four"])
            first = next(x for x in r.data["rows"] if x["game"] == "St. Johns @ Providence")
            self.assertEqual(first["odds"], -150)
            self.assertIsInstance(first["odds"], int)
            self.assertEqual(first["time"], "2026-12-30 05:00 PM CT")
            self.assertAlmostEqual(first["ev"], 0.005)
            self.assertIs(r.data["showRole"], True)
            self.assertEqual(r.data["benchmark"], "T-Rank")

    def test_blocked_and_sparse_rows_are_kept_with_dashes_not_values(self):
        with Run([POS, BLOCKED, SPARSE]) as r:
            self.assertEqual(len(r.data["rows"]), 3)
            blocked = next(x for x in r.data["rows"] if x["game"] == "Alpha @ Beta")
            self.assertEqual((blocked["status"], blocked["ev"], blocked["full"], blocked["adjusted"]),
                             ("Blocked", None, None, None))
            self.assertEqual(blocked["bet"], "Alpha -3.5")
            self.assertIn("reason STALE_FEATURES", "\n".join(blocked["details"]))
            sparse = next(x for x in r.data["rows"] if x["contract"].startswith('["CLIX0002"'))
            self.assertEqual((sparse["time"], sparse["odds"], sparse["utc"], sparse["role"], sparse["tier"]),
                             (pub.DASH, None, None, pub.DASH, pub.DASH))
            self.assertEqual(r.result["inline"]["blocked_or_unscored_rows"], 1)
            self.assertEqual(r.result["inline"]["positive_rows"], 1)

    def test_unscored_probability_is_never_assumed(self):
        with Run([BLOCKED]) as r:
            line = next(x for x in r.data["rows"][0]["details"] if x.startswith("Probability"))
            self.assertNotIn("50.00%", line)
            self.assertIn("win —", line)

    def test_chronological_order_with_unknown_start_last(self):
        with Run([SPARSE, POS, BLOCKED]) as r:
            self.assertEqual([x["utc"] for x in r.data["rows"]],
                             ["2026-12-30T21:00:00+00:00", "2026-12-30T23:00:00+00:00", None])

    def test_central_time_derived_from_utc_only_when_missing(self):
        row = {**POS, "start_time_ct": ""}
        with Run([row]) as r:
            self.assertEqual(r.data["rows"][0]["time"], "2026-12-30 05:00 PM CT")

    def test_friendly_model_with_full_id_in_details_and_role_status(self):
        v5 = {**POS, "event_id": "E5", "model_release_id": "NCAABB_V5_PROSPECTIVE_FREEZE_2026",
              "release_role": "SHADOW", "v5_shadow_note": "shadow only", "v5_shadow_ev": "0.01"}
        with Run([POS, v5]) as r:
            by = {x["model"]: x for x in r.data["rows"]}
            self.assertEqual(set(by), {"V4", "V5"})
            self.assertEqual(by["V4"]["role"], "Champion")
            self.assertEqual(by["V5"]["role"], "Shadow")
            self.assertEqual(by["V4"]["status"], "Qualified, not wager-authorized")
            self.assertIn("NCAABB_V5_PROSPECTIVE_FREEZE_2026", by["V5"]["details"][0])
            self.assertTrue(any(l.startswith("V5 shadow (research only)") and "v5_shadow_ev=0.01" in l
                                for l in by["V5"]["details"]))
            self.assertFalse(any("V5 shadow" in l for l in by["V4"]["details"]))

    def test_details_cover_clocks_provenance_kelly_permissions_segment_previous(self):
        row = {**POS, "structural_segment": "SEG-7", "prior_line": "1.5", "prior_odds": "-140", "prior_ev": "0.002",
               "quote_id": "Q1", "board_sha256": "abc", "adjusted_kelly_certification": "LEGACY_NOT_PORTFOLIO_CERTIFIED"}
        with Run([row]) as r:
            text = "\n".join(r.data["rows"][0]["details"])
            for needle in ("Quote Q1", "as of 2026-12-30T16:00:00+00:00", "Score as of 2026-12-30T16:02:00+00:00",
                           "board sha256 abc", "Structural segment: SEG-7", "Previous line 1.5",
                           "odds -140", "ev 0.002", "Kelly basis", "LEGACY_NOT_PORTFOLIO_CERTIFIED",
                           "not a wager authorization", "authorization not recorded"):
                self.assertIn(needle, text)
            self.assertTrue(r.data["rows"][0]["diagnostic"])
            self.assertEqual(r.data["rows"][0]["movement"], "Price")  # moneyline: no current line, odds moved

    def test_permission_flags_are_shown_as_recorded_never_inferred(self):
        with Run([{**POS, "release_wager_authorized": "False"}, {**POS, "event_id": "E2", "release_wager_authorized": "True"}]) as r:
            texts = ["\n".join(x["details"]) for x in sorted(r.data["rows"], key=lambda x: x["contract"])]
            self.assertIn("authorization recorded False", texts[0])
            self.assertIn("authorization recorded True", texts[1])

    def test_signal_and_movement_from_new_vs_previous(self):
        with Run([{**POS, "new_vs_previous": "PRICE_CHANGED"}]) as r:
            self.assertEqual((r.data["rows"][0]["signal"], r.data["rows"][0]["movement"]), ("Changed", "Price"))

    def test_odds_and_line_formatting(self):
        with Run([{**POS, "market": "Total", "selection": "Over", "line": "145.5", "american_odds": "+105"}]) as r:
            rec = r.data["rows"][0]
            self.assertEqual((rec["bet"], rec["odds"]), ("Over 145.5", 105))


class Cash(unittest.TestCase):
    CASH = dict(external_ev="0.012", four_bets="3", four_pnl="-12.5", year_bets="9", year_pnl="40",
                cash_as_of="2026-12-28", cash_start="2026-09-20", history_note="note A",
                comparison_note="V4 retro +10")

    def test_original_cash_and_external_ev_from_exact_keys(self):
        with Run([{**POS, **self.CASH}]) as r:
            rec = r.data["rows"][0]
            self.assertEqual(rec["four"], {"bets": 3, "pnl": -12.5})
            self.assertEqual(rec["year"], {"bets": 9, "pnl": 40})
            self.assertAlmostEqual(rec["external"], 0.012)
            text = "\n".join(rec["details"])
            self.assertIn("History: note A", text)
            self.assertIn("Research comparison (not original cash, do not sum): V4 retro +10", text)
            self.assertIs(r.data["comparisonFilter"], True)
            self.assertIn("2026-09-20", r.data["note"])
            self.assertEqual(r.result["inline"]["cash_four_rows"], 1)

    def test_no_cash_invented_and_retro_never_becomes_original(self):
        row = {**POS, "cash_retro_pnl": "99", "cash_retro_n_bets": "5", "cash_pnl": "7", "comparison_note": "x"}
        with Run([row]) as r:
            rec = r.data["rows"][0]
            self.assertEqual((rec["four"], rec["year"], rec["external"]), (None, None, None))
            self.assertNotIn("comparisonFilter", r.data)
            self.assertIn("unavailable", r.data["note"])

    def test_half_supplied_window_is_withheld(self):
        with Run([{**POS, "four_bets": "3", "year_pnl": "5"}]) as r:
            self.assertEqual((r.data["rows"][0]["four"], r.data["rows"][0]["year"]), (None, None))

    def test_ytd_before_tracked_start_is_withheld_with_reason(self):
        row = {**POS, **self.CASH, "cash_start": "2026-09-01"}
        with Run([row]) as r:
            rec = r.data["rows"][0]
            self.assertIsNone(rec["year"])
            self.assertIsNotNone(rec["four"])
            self.assertIn("before the tracked-cash start 2026-09-19", "\n".join(rec["details"]))


class InlineMasterAgreement(unittest.TestCase):
    """The inline board and the master sheet use one cash/qualification/time rule (``master_sheet`` helpers)."""

    def both(self, **over):
        row = {**POS, **over}
        with Run([row]) as r:
            return r.data["rows"][0], master_sheet.build([row])[0], "\n".join(r.data["rows"][0]["details"])

    def test_zero_counts_are_blank_in_both_even_with_zero_pnl(self):
        rec, sheet, _ = self.both(four_bets="0", four_pnl="0", year_bets="0", year_pnl="0.00", cash_start="2026-09-20")
        self.assertEqual((rec["four"], rec["year"]), (None, None))
        self.assertEqual((sheet["4W Bets"], sheet["4W P&L"], sheet["Tracked YTD Bets"], sheet["Tracked YTD P&L"]),
                         (master_sheet.DASH,) * 4)

    def test_positive_count_with_zero_pnl_is_valid_in_both(self):
        rec, sheet, _ = self.both(four_bets="2", four_pnl="0.00", year_bets="3", year_pnl="0", cash_start="2026-09-20")
        self.assertEqual((rec["four"], rec["year"]), ({"bets": 2, "pnl": 0.0}, {"bets": 3, "pnl": 0.0}))
        self.assertEqual((sheet["4W Bets"], sheet["4W P&L"], sheet["Tracked YTD Bets"], sheet["Tracked YTD P&L"]),
                         (2, 0.0, 3, 0.0))

    def test_negative_and_zero_pnl_rows_are_not_suppressed_from_ledger_or_board(self):
        losing = {**POS, "event_id": "L", "year_bets": "4", "year_pnl": "-25"}
        flat = {**POS, "event_id": "F", "year_bets": "1", "year_pnl": "0"}
        with Run([POS, losing, flat]) as r:
            self.assertEqual(len(r.data["rows"]), 3)
            self.assertEqual(json.loads((r.dir / "ledger.json").read_text(encoding="utf-8"))["row_count"], 3)
            self.assertEqual(r.result["inline"]["cash_year_rows"], 2)

    def test_invalid_or_early_start_and_cutoff_agree(self):
        for start in ("2026-09-01", "soon"):
            rec, sheet, text = self.both(year_bets="4", year_pnl="9", cash_start=start, cash_as_of="2026-12-20")
            self.assertIsNone(rec["year"], start)
            self.assertEqual(sheet["Tracked YTD Bets"], master_sheet.DASH, start)
            self.assertIn("Tracked YTD withheld", text)
        rec, sheet, text = self.both(four_bets="1", four_pnl="1", cash_start="2026-09-20", cash_as_of="2026-09-01")
        self.assertEqual(sheet["P&L Current To"], master_sheet.DASH)
        self.assertIn("through —", text)  # a cutoff before the verified start is shown by neither

    def test_central_time_is_the_same_value_in_both(self):
        rec, sheet, _ = self.both(start_time_ct="", start_time_utc="2026-12-31T02:30:00Z")
        self.assertEqual((rec["time"], sheet["Game Time CT"]), ("2026-12-30 08:30 PM CT",) * 2)
        rec, sheet, _ = self.both(start_time_ct="", start_time_utc="2026-12-31T02:30:00")
        self.assertEqual((rec["time"], sheet["Game Time CT"]), (pub.DASH, master_sheet.DASH))

    def test_qualification_detail_matches_the_master_column_for_every_status(self):
        for status in ("PRODUCTION_QUALIFIED", "QUALIFIED_NOT_WAGER_AUTHORIZED", "LEAN", "PASS", "RESEARCH_ONLY",
                       "RESEARCH_POSITIVE_EV"):
            rec, sheet, text = self.both(status=status, release_wager_authorized="True")
            self.assertIn("Qualification (recorded row status, role shown separately): " + sheet["Qualification"], text)
            self.assertEqual(rec["role"], "Champion")  # role stays its own field, whatever the status


class StatusAndSelection(unittest.TestCase):
    def test_research_only_is_labelled_not_blocked_and_flag_never_promotes(self):
        research = {**POS, "event_id": "R", "status": "RESEARCH_ONLY", "model_status": "CONDITIONAL_SCORED",
                    "release_role": "SHADOW", "model_release_id": "NCAABB_V5_PROSPECTIVE_FREEZE_2026",
                    "quote_status": "UNVERIFIED_PASTED", "release_wager_authorized": False}
        lean = {**POS, "event_id": "N", "status": "LEAN", "release_wager_authorized": "True"}
        with Run([research, lean]) as r:
            by = {x["model"] + x["status"]: x for x in r.data["rows"]}
            v5 = by["V5Research only"]
            self.assertEqual((v5["role"], v5["status"]), ("Shadow", "Research only"))
            self.assertIn("Research only (no authorization)", "\n".join(v5["details"]))
            self.assertNotIn("Blocked", "\n".join(v5["details"]))
            self.assertEqual(r.result["inline"]["blocked_or_unscored_rows"], 0)
            self.assertNotIn("Production-qualified", "\n".join(by["V4Lean"]["details"]))

    def test_moneyline_spread_total_bet_text_and_stray_moneyline_line(self):
        cases = [({"market": "Moneyline", "selection": "Alpha", "line": "0.0"}, "Alpha"),
                 ({"market": "Spread", "selection": "Alpha", "line": "-3.5"}, "Alpha -3.5"),
                 ({"market": "Spread", "selection": "Beta", "line": "3"}, "Beta +3"),
                 ({"market": "Spread", "selection": "Alpha -3.5", "line": "-3.5"}, "Alpha -3.5"),
                 ({"market": "Total", "selection": "Under", "line": "145.5"}, "Under 145.5"),
                 ({"market": "Total", "selection": "Over 145.5", "line": "145.5"}, "Over 145.5")]
        for over, expected in cases:
            with Run([{**POS, **over}]) as r:
                self.assertEqual(r.data["rows"][0]["bet"], expected, over)


class ConditionalProbabilityDisplay(unittest.TestCase):
    COND = dict(probability_basis="CONDITIONAL_DECISIVE", ev_basis="CONDITIONAL_DECISIVE", p_win="", p_push="",
                p_loss="", p_win_given_decisive="0.61", push_probability_status="UNKNOWN")

    def line(self, **over):
        with Run([{**POS, **over}]) as r:
            return next(x for x in r.data["rows"][0]["details"] if x.startswith("Probability"))

    def test_conditional_shows_decisive_probability_and_never_derives_loss_or_push(self):
        text = self.line(**self.COND)
        self.assertIn("conditional on a decisive result", text)
        self.assertIn("win given decisive 61.00%", text)
        self.assertIn("push —", text)
        self.assertIn("loss — (not derived)", text)
        self.assertNotIn("39.00%", text)

    def test_conditional_row_that_also_copies_p_win_does_not_derive_loss(self):
        text = self.line(**{**self.COND, "p_win": "0.61"})  # the Phase 4 translation copies p into p_win
        self.assertIn("win given decisive 61.00%", text)
        self.assertNotIn("39.00%", text)

    def test_unconditional_line_matches_the_master_sheet_probabilities(self):
        self.assertIn("win 60.00% · push 0.00% · loss 40.00%", self.line())


class ManualHistoryDetails(unittest.TestCase):
    MANUAL = dict(history_bets="12", history_stake="120.00", history_cash_pnl="5.40",
                  history_pnl_per_bet="0.45", history_roi="4.5%")

    def test_manual_history_is_retained_as_a_labelled_detail_not_a_window(self):
        with Run([{**POS, **self.MANUAL}]) as r:
            rec = r.data["rows"][0]
            text = next(x for x in rec["details"] if x.startswith("Manual historical"))
            for needle in ("bets 12", "stake 120.00", "cash P&L 5.40", "P&L per bet 0.45", "ROI 4.5%",
                           "not verified rolling cash", "do not sum"):
                self.assertIn(needle, text)
            self.assertEqual((rec["four"], rec["year"]), (None, None))
            self.assertEqual((r.result["inline"]["cash_four_rows"], r.result["inline"]["cash_year_rows"]), (0, 0))

    def test_sits_beside_but_apart_from_verified_cash_and_is_absent_when_not_supplied(self):
        with Run([{**POS, **self.MANUAL, "four_bets": "2", "four_pnl": "1.5", "year_bets": "5", "year_pnl": "-2"}]) as r:
            rec = r.data["rows"][0]
            self.assertEqual((rec["four"], rec["year"]), ({"bets": 2, "pnl": 1.5}, {"bets": 5, "pnl": -2}))
            self.assertTrue(any(x.startswith("Manual historical") for x in rec["details"]))
        with Run([POS]) as r:
            self.assertFalse(any(x.startswith("Manual historical") for x in r.data["rows"][0]["details"]))

    def test_changing_manual_history_changes_the_root_id(self):
        def root(**over):
            with Run([{**POS, **over}], run_id="R") as r:
                return r.result["inline"]["root_id"]
        self.assertNotEqual(root(), root(history_roi="1%"))


class Ledger(unittest.TestCase):
    def test_ledger_holds_every_original_row_unmodified_and_hash_matches(self):
        rows = [POS, BLOCKED, {**SPARSE, "ev": float("nan"), "extra_key": "kept"}]
        with Run(rows, run_id="R9") as r:
            raw = (r.dir / "ledger.json").read_bytes()
            ledger = json.loads(raw)
            self.assertEqual(ledger["row_count"], 3)
            self.assertEqual(ledger["rows"][0], POS)
            self.assertEqual(ledger["rows"][1], BLOCKED)
            self.assertIsNone(ledger["rows"][2]["ev"])
            self.assertEqual(ledger["rows"][2]["extra_key"], "kept")
            note = r.result["inline"]
            self.assertEqual(note["ledger_sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(note["html_sha256"], hashlib.sha256((r.dir / "inline.html").read_bytes()).hexdigest())
            self.assertEqual(ledger["run_id"], "R9")

    def test_input_rows_are_not_mutated(self):
        rows = [dict(POS)]
        before = json.dumps(rows, sort_keys=True)
        with Run(rows):
            pass
        self.assertEqual(json.dumps(rows, sort_keys=True), before)

    def test_deterministic_bytes(self):
        with Run([POS, BLOCKED], run_id="R") as a, Run([POS, BLOCKED], run_id="R") as b:
            self.assertEqual(a.result["inline"]["html_sha256"], b.result["inline"]["html_sha256"])
            self.assertEqual(a.result["inline"]["ledger_sha256"], b.result["inline"]["ledger_sha256"])


class RootId(unittest.TestCase):
    def test_stable_per_run_and_content_and_changes_with_history_or_run(self):
        def root(rows, run_id="R"):
            with Run(rows, run_id=run_id) as r:
                return r.result["inline"]["root_id"]
        base = root([POS])
        self.assertEqual(base, root([POS]))
        self.assertNotEqual(base, root([POS], run_id="R2"))
        self.assertNotEqual(base, root([{**POS, "history_note": "changed"}]))
        self.assertNotEqual(base, root([{**POS, "four_bets": "1", "four_pnl": "2"}]))


class Integration(unittest.TestCase):
    def test_master_called_with_shared_arguments_and_notes_returned(self):
        with Run([POS], features_csv=Path("f.csv"), run_id="RID", subtitle="Sub", payload_only=True) as r:
            r.write.assert_called_once()
            args, kw = r.write.call_args
            self.assertEqual(args[0], r.dir)
            self.assertEqual(kw, {"features_csv": Path("f.csv"), "run_id": "RID", "payload_only": True})
            self.assertEqual(set(r.result), {"master_betsheet_pos_ev", "inline"})
            self.assertEqual(r.result["master_betsheet_pos_ev"], {"rows": 1})
            self.assertEqual(r.data["subtitle"], "Sub")

    def test_default_subtitle_and_empty_rows(self):
        with Run([]) as r:
            self.assertEqual(r.data["rows"], [])
            self.assertEqual(r.data["subtitle"], pub.DEFAULT_SUBTITLE)
            self.assertEqual(r.result["inline"]["rows"], 0)

    def test_no_positive_rows_note_points_to_all_rows(self):
        with Run([BLOCKED]) as r:
            self.assertIn("choose All rows", r.data["note"])

    def test_sealed_folder_is_never_rewritten(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(master_sheet, "write") as w:
            (Path(d) / "run_archive.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                pub.publish(Path(d), [POS])
            w.assert_not_called()
            self.assertFalse((Path(d) / "inline.html").exists())

    def test_real_master_sheet_signature_accepts_payload_only_or_is_flagged(self):
        """The master writer is extended by another developer: report (not fail) if payload_only is not there yet."""
        import inspect
        has = "payload_only" in inspect.signature(master_sheet.write).parameters
        if not has:
            self.skipTest("master_sheet.write has no payload_only yet; publish() passes it per the shared contract")


if __name__ == "__main__":
    unittest.main()
