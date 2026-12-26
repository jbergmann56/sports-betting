"""Synthetic regression cases for the read-only NHL comparison."""
import json
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nhl import master_sheet
from scripts.research.nhl_sheet_parity import check_views, compare
from tests.test_nhl_pasted_betsheet import DATE, GAME, SCHEDULE, pb
from tests.test_nhl_master_sheet import row


class SheetParity(unittest.TestCase):
    def setUp(self):
        board, _ = pb.parse(GAME.encode(), DATE, SCHEDULE)
        rows, saved = [], []
        for market, side, line, odds in [
            ("ML", "MTL", "", -112), ("ML", "VGK", "", -108),
            ("PL", "MTL -1.5", "-1.5", 235), ("PL", "VGK +1.5", "1.5", -285),
            ("OU", "Over", "6.5", -103), ("OU", "Under", "6.5", -117),
        ]:
            for model in ("Day-0 Champion", "Week 8 Structural", "V15 Conditional Count"):
                missing = model.startswith("V15") and market != "OU"
                role = "CHAMPION" if model.startswith("Day") else "RESEARCH_CHALLENGER"
                r = row(game="MTL @ VGK", start_utc=board[0]["start_utc"], market=market,
                        selection=side, line=line, american_odds=str(odds), model=model, role=role,
                        internal_ev="" if missing else "0.02", p_win="" if missing else ".5",
                        p_push="" if missing else "0", full_kelly_diagnostic="" if missing else ".02",
                        scoring_status="UNSUPPORTED" if missing else "RESEARCH", forecast_version="fixture")
                rows.append(r)
                saved.append(dict(game=r["game"], date=DATE, time_ct="3:00 PM", market=market, selection=side,
                                  odds=odds, line=line, source_model=model, source_role=role, source_tier=r["tier"],
                                  role="Champion" if model.startswith("Week") else "Challenger",
                                  release="fixture", scoring_status=r["scoring_status"], quote_status=r["quote_status"],
                                  ev=None if missing else .02, full_kelly=None if missing else .02,
                                  p_win=None if missing else .5, p_push=None if missing else 0,
                                  puckcast_ev=None, adjusted_kelly=None, production_authorized=False))
        self.rows = rows
        self.data = dict(board=board, info=dict(date=DATE), all_rows=saved,
                         positive=[r for r in saved if r["ev"]])

    def test_real_master_and_display_readers(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "chat.json"
            path.write_text(json.dumps(self.data))
            master_sheet.write(Path(d), self.rows)
            report = check_views(path, d)
            self.assertEqual((report["status"], report["master_active"], report["display_signals"]),
                             ("SCORES_MATCH", 14, 14))
            master = Path(d) / "master_betsheet_pos_ev.csv"
            master.write_bytes(master.read_bytes().replace(b"0.02", b"0.09"))
            with self.assertRaisesRegex(ValueError, "master value mismatch"):
                check_views(path, d)

    def test_row_order_does_not_matter(self):
        self.assertEqual(compare(self.data, self.rows[::-1])["status"], "SCORES_MATCH")

    def test_missing_is_not_zero(self):
        self.rows[0]["adjusted_kelly"] = "0"
        self.assertEqual(compare(self.data, self.rows)["differences"], {"adjusted_kelly": 1})

    def test_corruption(self):
        for field, replacement in (("internal_ev", ".021"), ("role", "RESEARCH"),
                                   ("tier", "Pass"), ("forecast_version", "other"), ("puckcast_ev", "0")):
            with self.subTest(field=field):
                rows = [dict(r) for r in self.rows]
                rows[0][field] = replacement
                self.assertEqual(compare(self.data, rows)["status"], "DIFFERENT")

    def test_rejects_unsafe_or_incomplete_rows(self):
        for field, value in (("american_odds", "120"), ("authorized_stake_usd", "1"), ("p_push", "NaN")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                compare(self.data, [dict(self.rows[0], **{field: value}), *self.rows[1:]])
        with self.assertRaises(ValueError):
            compare(self.data, self.rows[:-1])
        with self.assertRaises(ValueError):
            compare(self.data, self.rows + self.rows[:1])
        self.data["positive"].pop()
        with self.assertRaises(ValueError):
            compare(self.data, self.rows)


class DeliveryEvidence(unittest.TestCase):
    def test_identifiers(self):
        from scripts.research.nhl_sheet_parity import identity_gaps
        full = dict(run_id="a", source_sha256="digest", renderer_commit="abc")
        self.assertEqual(identity_gaps(full, full, "digest"), [])
        self.assertEqual(identity_gaps(full, {}, "digest"), list(full))
        for field in full:
            with self.subTest(field=field), self.assertRaises(ValueError):
                identity_gaps(full, dict(full, **{field: "other"}), "digest")

    def test_saved_views_and_clock(self):
        from unittest.mock import patch
        from gambling.betsheets.nhl import display_delivery as dd
        from scripts.research.nhl_sheet_parity import check_delivery
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rows = [row(model="Day-0 Champion", start_utc="2026-12-19T04:00:00Z", tip_ct="10:00 PM CT"),
                    row(model="Week 8 Structural", start_utc="2026-12-19T00:00:00Z", tip_ct="6:00 PM CT")]
            master_sheet.write(base, rows, run_id="fixture")
            source = base / "source.csv"
            source.write_bytes((base / "betsheet_v1.csv").read_bytes())
            plan = dict(all_rows_path=source.name, inputs={source.name: dd.delivery.digest(source)},
                        counts=dict(all_rows=2, positive_rows=2, gs_rows=0))
            with patch.object(dd.delivery, "load_verified", return_value=(plan, dict(date="2026-12-18"), {})):
                dd.publish(base)
                short = base / "master_betsheet_pos_ev.csv"
                header, *body = short.read_text().splitlines()
                for reverse in (True, False):
                    ordered = sorted(body, key=lambda s: "10:00 PM" in s, reverse=reverse)
                    short.write_text("\n".join([header, *ordered]) + "\n")
                    self.assertEqual(check_delivery(base)["chronological"], not reverse)
                for name, msg in [("master_betsheet_pos_ev.csv", "master forecast"),
                                  (dd.FILENAME, "saved display"), ("betsheet_v1.csv", "all-row export")]:
                    path = base / name
                    original = path.read_bytes()
                    path.write_bytes(original.replace(b"0.05", b"0.09"))
                    with self.assertRaisesRegex(ValueError, msg):
                        check_delivery(base)
                    path.write_bytes(original)

    def test_history_windows_and_line_scope(self):
        from scripts.research.nhl_sheet_parity import history_sensitivity
        r = dict(market="OU", selection="Over", line=6, source_model="m", tier="A",
                 cash_cutoff="2026-12-14", four_week_bets=1, four_week_cash=0, ev=.01)
        data = dict(info={}, all_rows=[r])
        ticket = dict(model="m", tier="A", market="OU", selection="Over", line="6.0", ticket="one",
                      settled_ct="2026-12-14", net_cents="0", dated_only="True")
        for change in (dict(selection="Under"), dict(line="6.5")):
            out = history_sensitivity(data, [ticket, ticket, dict(ticket, ticket="two", **change)])
            self.assertEqual(out["affected_positive"], dict(completed_weeks=1, pooled_sides_lines=1))
            self.assertFalse(out["verified_cash"])
        with self.assertRaisesRegex(ValueError, "ambiguous settlement"):
            history_sensitivity(data, [ticket, dict(ticket, net_cents="1")])
        with self.assertRaisesRegex(ValueError, "does not reproduce"):
            history_sensitivity(data, [])
