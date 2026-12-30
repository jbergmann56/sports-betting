"""Cash-history freshness and reconciliation (gambling.accounts.freshness), on synthetic accounts databases,
backups and weekly exports. No real account data; every expected number is computed from the fixture."""
import csv
import hashlib
import json
import lzma
import os
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from gambling.accounts import freshness as f
from gambling.accounts.cash_windows import CT
from gambling.accounts.importer import open_accounts_db
from gambling.accounts.sheet_links import LINKER

CUTOFF = "2026-12-22T16:11:45+00:00"        # Tuesday export, mid-morning CT -> last complete day Mon 12/21


def _ct(y, m, d, h=20, mi=0):
    return datetime(y, m, d, h, mi, tzinfo=CT).astimezone(timezone.utc).isoformat()


def _ticket(ref, pnl, settled, sport="NHL", **kw):
    t = dict(run_id=1, bovada_reference=ref, ticket_status="SETTLED", lifecycle="[]", raw_transaction_ids="[]",
             placed_utc=(datetime.fromisoformat(settled) - timedelta(hours=3)).isoformat(), settled_utc=settled,
             bet_type="Single", legs=1, legs_json="[{}]", sport=sport, market="Total", market_scope="MODEL_MARKET",
             is_live=0, away="A", home="B", selection="Over 6.5", direction="Over", price_american=-110.0,
             risk_cents=1100, result="WIN" if (pnl or 0) > 0 else "LOSS", net_pnl_cents=pnl,
             net_pnl_basis="RAW_LIFECYCLE", baseline_status="NOT_IN_BASELINE", period="AFTER_BASELINE")
    t.update(kw)
    return t


def standard_tickets():
    """A season of NHL tickets across the tracked year plus the four weeks, with voids, an open ticket,
    a multi-leg ticket and another sport."""
    out = [_ticket("Y1", 2500, _ct(2026, 9, 25)), _ticket("Y2", -1100, _ct(2026, 10, 30)),
           _ticket("W1a", 1000, _ct(2026, 11, 24, 1)),                       # Tue 11/24 01:00 CT: first 4W day
           _ticket("W0", -700, _ct(2026, 11, 23, 23, 30)),                   # Mon 11/23 23:30: before the 4W
           _ticket("W1b", -1100, _ct(2026, 11, 30, 23, 59)),                 # Mon 11/30 23:59: still week 1
           _ticket("W2a", 0, _ct(2026, 12, 2), ticket_status="VOID", result="VOID"),   # void: settled, $0
           _ticket("W2b", 910, _ct(2026, 12, 5)),
           _ticket("W3a", -1100, _ct(2026, 12, 9)), _ticket("W3b", 1500, _ct(2026, 12, 14, 0, 5)),
           _ticket("W4a", 1234, _ct(2026, 12, 15, 0, 1)), _ticket("W4b", -1100, _ct(2026, 12, 21, 23, 0)),
           _ticket("P1", 0, _ct(2026, 12, 22, 5), ticket_status="OPEN", result="OPEN", settled_utc=None,
                   net_pnl_cents=None),
           _ticket("T1", 333, _ct(2026, 12, 22, 2)),                          # Tue 12/22: after the 4W, in YTD
           _ticket("M1", 5000, _ct(2026, 12, 10), sport="MULTI", market="MULTI", legs=2, bet_type="Parlay"),
           _ticket("B1", 900, _ct(2026, 12, 10), sport="NBA")]
    return out


def build_db(path: Path, tickets=None, *, import_id=1, cutoff=CUTOFF, link_for=1, cover_from="2026-09-20T05:00:00+00:00",
             spans=None):
    con = open_accounts_db(path)
    con.execute("INSERT INTO import_runs VALUES (?, '2026-12-22T16:18:00+00:00', 't', 'x', '{}', '{}')", (import_id,))
    con.execute("INSERT INTO dq_runs VALUES (?, '2026-12-22T16:19:00+00:00', 't', 'x', 0, 'PASSED', '{}', '{}')",
                (import_id,))
    rows = tickets if tickets is not None else standard_tickets()
    rows = [dict(t, run_id=import_id) for t in rows]
    cols = list(rows[0])
    con.executemany(f"INSERT INTO c_raw_tickets ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                    [tuple(t[c] for c in cols) for t in rows])
    notnull = {r[1]: r[2] for r in con.execute("PRAGMA table_info(export_runs)") if r[3]}
    for i, (lo, hi) in enumerate(spans or [(cover_from, cutoff)]):
        vals = {c: (0 if "INT" in notnull[c].upper() else "x") for c in notnull}
        vals.update(stem=f"e{i}", import_id=import_id)
        if "status" in vals:
            vals["status"] = "COMPLETE"
        con.execute(f"INSERT INTO export_runs ({','.join(vals)}) VALUES ({','.join('?' * len(vals))})",
                    tuple(vals.values()))
        con.execute("INSERT INTO coverage_windows VALUES (?, ?, ?, 1, 'COMPLETE')", (f"e{i}", lo, hi))
    if link_for is not None:
        con.execute("INSERT INTO link_runs VALUES (1, ?, '2026-12-22T16:20:00+00:00', ?, 'x', 'NBA,NHL', '{}')",
                    (link_for, LINKER))
    con.commit()
    con.close()
    return rows


def write_export(root: Path, folder: str, tickets, *, cutoff=CUTOFF, run_id=1, corrupt=None, drop=None):
    d = root / folder
    d.mkdir(parents=True)
    with open(d / "tickets.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["bovada_reference", "sport", "market", "placed_utc", "settled_utc",
                                           "ticket_status", "result", "stake_usd", "pnl_usd"], lineterminator="\n")
        w.writeheader()
        for t in tickets:
            w.writerow(dict(bovada_reference=t["bovada_reference"], sport=t["sport"], market=t["market"],
                            placed_utc=t["placed_utc"], settled_utc=t["settled_utc"] or "",
                            ticket_status=t["ticket_status"], result=t["result"],
                            stake_usd=f"{t['risk_cents'] / 100:.2f}",
                            pnl_usd="" if t["net_pnl_cents"] is None else f"{t['net_pnl_cents'] / 100:.2f}"))
    for name in ("ticket_sheet_links.csv", "segment_pnl.csv", "unattributed.csv", "lookback_pnl.csv"):
        (d / name).write_text("h\n", encoding="utf-8")
    files = {p.name: {"sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(d.glob("*.csv"))}
    man = {"created_utc": cutoff, "accounts_run_id": run_id, "link_run_id": 1,
           "export": {"from_utc": "2026-09-20T05:00:00+00:00", "cutoff_utc": cutoff},
           "reconciliation": {"balanced": True}, "files": files}
    (d / "MANIFEST.json").write_text(json.dumps(man), encoding="utf-8")
    if corrupt:
        (d / corrupt).write_text("tampered\n", encoding="utf-8")
    if drop:
        (d / drop).unlink()
    return d


def write_backup(root: Path, stamp: str, db: Path, *, bad_xz=False, no_manifest=False):
    d = root / f"db_backup_{stamp}"
    d.mkdir(parents=True)
    xz = d / "accounts.sqlite.xz"
    with open(db, "rb") as fi, lzma.open(xz, "wb") as fo:
        shutil.copyfileobj(fi, fo)
    entry = {"status": "OK", "file": xz.name, "snapshot_bytes": db.stat().st_size,
             "snapshot_sha256": hashlib.sha256(db.read_bytes()).hexdigest(),
             "xz_sha256": "0" * 64 if bad_xz else hashlib.sha256(xz.read_bytes()).hexdigest()}
    if not no_manifest:
        (d / "BACKUP_MANIFEST.json").write_text(json.dumps({"created_utc": stamp, "files": {"accounts": entry}}),
                                                encoding="utf-8")
    return d


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.db = self.d / "accounts" / "accounts.sqlite"
        self.db.parent.mkdir()
        self.tickets = build_db(self.db)
        self.exports, self.backups = self.d / "pnl_weekly", self.d / "db_backups"
        self.exports.mkdir()
        self.backups.mkdir()
        f._MEMO.clear()
        # P1-3: never read operational Drive backups/exports or publish to operational Drive folders from a test
        self.isolate = mock.patch.dict(os.environ, {
            "GAMBLING_DB_BACKUPS": str(self.d / "no-backups"), "GAMBLING_PNL_WEEKLY": str(self.d / "no-exports"),
            "GAMBLING_DRIVE_DAILY": str(self.d / "no-drive"), "GAMBLING_OPERATIONAL_STATUS": str(self.d / "no-status")})
        self.isolate.start()

    def tearDown(self):
        self.isolate.stop()
        f._MEMO.clear()
        self.tmp.cleanup()

    def assess(self, **kw):
        return f.assess(self.db, backups=kw.pop("backups", self.backups), exports=kw.pop("exports", self.exports),
                        cache=kw.pop("cache", None), now=kw.pop("now", datetime(2026, 12, 23, tzinfo=timezone.utc)))

    def same_copy(self, name="copy.sqlite"):
        p = self.d / name
        shutil.copy(self.db, p)
        return p


class Statuses(Base):
    def test_01_current_when_database_backup_and_export_agree(self):
        write_export(self.exports, "2026-12-22", self.tickets)
        write_backup(self.backups, "20261222T130406Z", self.same_copy())
        v = self.assess()
        self.assertEqual((v["freshness_status"], v["reconciliation_status"]), ("CURRENT", "MATCHED"))
        self.assertEqual(v["backup"]["latest_passed_import_id"], 1)
        self.assertEqual(v["weekly_export"]["folder"], "2026-12-22")

    def test_02_database_newer_than_export_is_current_with_lag(self):
        old = [t for t in self.tickets if t["bovada_reference"] not in ("T1", "P1", "W4b")]
        write_export(self.exports, "2026-12-15", old, cutoff="2026-12-15T15:00:00+00:00")
        v = self.assess()
        self.assertEqual(v["freshness_status"], "CURRENT_DATABASE_EXPORT_LAG")
        self.assertEqual(v["reconciliation"]["status"], "MATCHED")      # compared over the export's own coverage

    def test_03_newer_backup_import_marks_the_database_stale(self):
        newer = self.d / "newer.sqlite"
        build_db(newer, import_id=2, link_for=2)
        write_backup(self.backups, "20261228T130000Z", newer)
        v = self.assess()
        self.assertEqual(v["freshness_status"], "STALE_DATABASE")
        self.assertTrue(any("backup" in w for w in v["warnings"]))

    def test_04_newer_export_coverage_marks_the_database_stale(self):
        write_export(self.exports, "2026-12-29", self.tickets, cutoff="2026-12-29T16:00:00+00:00", run_id=2)
        self.assertEqual(self.assess()["freshness_status"], "STALE_DATABASE")

    def test_05_link_run_for_an_older_import_is_stale_attribution(self):
        p = self.d / "a2.sqlite"
        build_db(p, import_id=2, link_for=1)
        v = f.assess(p, backups=None, exports=None)
        self.assertEqual(v["freshness_status"], "STALE_ATTRIBUTION")

    def test_06_pnl_cent_difference_is_a_mismatch(self):
        bad = [dict(t, net_pnl_cents=t["net_pnl_cents"] + 1) if t["bovada_reference"] == "W3a" else t
               for t in self.tickets]
        write_export(self.exports, "2026-12-22", bad)
        v = self.assess()
        self.assertEqual(v["freshness_status"], "RECONCILIATION_MISMATCH")
        self.assertEqual(v["reconciliation"]["settled_pnl_difference_cents"], -1)
        self.assertEqual(v["reconciliation"]["field_differences"], {"net_pnl_cents": 1})

    def test_07_ticket_missing_from_the_export(self):
        write_export(self.exports, "2026-12-22", [t for t in self.tickets if t["bovada_reference"] != "W2b"])
        r = self.assess()["reconciliation"]
        self.assertEqual((r["status"], r["missing_in_export"], r["missing_in_database"]), ("MISMATCH", 1, 0))

    def test_08_duplicate_ticket_in_the_export(self):
        write_export(self.exports, "2026-12-22", self.tickets + [self.tickets[0]])
        r = self.assess()["reconciliation"]
        self.assertEqual((r["status"], r["duplicate_in_export"]), ("MISMATCH", 1))

    def test_09_settlement_time_difference(self):
        moved = [dict(t, settled_utc=_ct(2026, 12, 15, 0, 1)) if t["bovada_reference"] == "W3b" else t
                 for t in self.tickets]
        write_export(self.exports, "2026-12-22", moved)
        r = self.assess()["reconciliation"]
        self.assertEqual(r["field_differences"], {"settled_utc": 1})

    def test_10_sport_difference(self):
        moved = [dict(t, sport="NBA") if t["bovada_reference"] == "W1a" else t for t in self.tickets]
        write_export(self.exports, "2026-12-22", moved)
        self.assertEqual(self.assess()["reconciliation"]["field_differences"], {"sport": 1})


class Sources(Base):
    def test_11_incomplete_newest_export_falls_back_to_the_latest_valid_one(self):
        write_export(self.exports, "2026-12-22", self.tickets)
        write_export(self.exports, "2026-12-29", self.tickets, cutoff="2026-12-29T16:00:00+00:00", drop="lookback_pnl.csv")
        v = self.assess()
        self.assertEqual(v["weekly_export"]["folder"], "2026-12-22")
        self.assertIn("missing lookback_pnl.csv", v["weekly_export"]["checked"][0]["problem"])
        self.assertEqual(v["freshness_status"], "CURRENT")

    def test_12_export_checksum_mismatch_is_skipped(self):
        write_export(self.exports, "2026-12-22", self.tickets, corrupt="segment_pnl.csv")
        v = self.assess()
        self.assertFalse(v["weekly_export"]["available"])
        self.assertEqual(v["reconciliation_status"], "EXPORT_UNAVAILABLE")
        self.assertEqual(v["freshness_status"], "CURRENT")              # the database stays authoritative

    def test_13_backup_with_a_bad_hash_or_no_manifest_is_skipped(self):
        write_backup(self.backups, "20261221T130000Z", self.same_copy("a.sqlite"))
        write_backup(self.backups, "20261222T130000Z", self.same_copy("b.sqlite"), bad_xz=True)
        write_backup(self.backups, "20261223T130000Z", self.same_copy("c.sqlite"), no_manifest=True)
        v = self.assess()
        self.assertEqual(v["backup"]["folder"], "db_backup_20261221T130000Z")
        self.assertEqual([c.get("problem", "")[:12] for c in v["backup"]["checked"]],
                         ["no BACKUP_MA", "accounts.sql", ""])

    def test_14_backup_facts_are_cached_by_hash_and_not_decompressed_again(self):
        write_backup(self.backups, "20261222T130000Z", self.same_copy())
        cache = self.d / "cache.json"
        self.assess(cache=cache)
        with mock.patch.object(f.lzma, "open", side_effect=AssertionError("decompressed again")):
            v = self.assess(cache=cache)
        self.assertEqual(v["backup"]["latest_passed_import_id"], 1)

    def test_15_backup_is_judged_by_its_contents_not_its_folder_date(self):
        older = self.d / "older.sqlite"
        build_db(older, import_id=1)
        write_backup(self.backups, "20991231T000000Z", older)          # a far-future name, same import
        self.assertEqual(self.assess()["freshness_status"], "CURRENT")

    def test_16_missing_database_is_source_unavailable(self):
        v = f.assess(self.d / "none.sqlite", backups=None, exports=None)
        self.assertEqual(v["freshness_status"], "SOURCE_UNAVAILABLE")

    def test_17_unreachable_backup_and_export_only_warn(self):
        v = f.assess(self.db, backups=self.d / "nope", exports=self.d / "nope2")
        self.assertEqual(v["freshness_status"], "CURRENT")
        self.assertEqual(len([w for w in v["warnings"] if "not inspected" in w]), 2)

    def test_18_no_ticket_reference_leaves_the_private_verdict(self):
        write_export(self.exports, "2026-12-22", [t for t in self.tickets if t["bovada_reference"] != "W2b"])
        rec = f.record_run("NHL", slate_date="2026-12-23", run_id="R1", accounts_db=self.db, data_dir=self.d)
        body = Path(rec["receipt_path"]).read_text(encoding="utf-8")
        for t in self.tickets:
            self.assertNotIn(f'"{t["bovada_reference"]}"', body)
        self.assertNotIn(str(self.d), body)


class AccountCash(Base):
    def setUp(self):
        super().setUp()
        self.v = f.assess(self.db, backups=None, exports=None)

    def expected(self, lo: date, hi: date):
        a = datetime.combine(lo, datetime.min.time(), CT)
        b = datetime.combine(hi + timedelta(days=1), datetime.min.time(), CT)
        pick = [t for t in self.tickets if t["sport"] == "NHL" and t["ticket_status"] in ("SETTLED", "VOID")
                and a <= datetime.fromisoformat(t["settled_utc"]) < b]
        return len(pick), round(sum(t["net_pnl_cents"] for t in pick) / 100, 2)

    def test_19_comparison_basis_ends_on_the_last_complete_day_and_each_week_reconciles(self):
        c = f.sport_cash(self.v, "NHL", basis="LAST_COMPLETE_DAY")
        self.assertEqual((c["four_week_start"], c["four_week_end"]), ("2026-11-24", "2026-12-21"))
        self.assertEqual([(w["start_ct"], w["end_ct"]) for w in c["weeks"]],
                         [("2026-11-24", "2026-11-30"), ("2026-12-01", "2026-12-07"), ("2026-12-08", "2026-12-14"),
                          ("2026-12-15", "2026-12-21")])
        for w in c["weeks"]:
            self.assertEqual((w["bets"], w["pnl"]), self.expected(date.fromisoformat(w["start_ct"]),
                                                                  date.fromisoformat(w["end_ct"])))
        self.assertEqual((c["four_week_bets"], c["four_week_cash_pnl"]),
                         self.expected(date(2026, 11, 24), date(2026, 12, 21)))
        self.assertTrue(c["weeks_reconcile_to_four_week"])

    def test_20_canonical_basis_is_the_four_complete_monday_sunday_weeks(self):
        self.assertEqual(f.CANONICAL_BASIS, "MONDAY_SUNDAY")
        c = f.sport_cash(self.v, "NHL")
        self.assertEqual([(w["start_ct"], w["end_ct"]) for w in c["weeks"]],
                         [("2026-11-23", "2026-11-29"), ("2026-11-30", "2026-12-06"), ("2026-12-07", "2026-12-13"),
                          ("2026-12-14", "2026-12-20")])
        self.assertTrue(c["weeks_reconcile_to_four_week"])
        self.assertEqual((c["four_week_start"], c["four_week_end"]), ("2026-11-23", "2026-12-20"))
        self.assertEqual((c["four_week_bets"], c["four_week_cash_pnl"]),
                         self.expected(date(2026, 11, 23), date(2026, 12, 20)))

    def test_21_tracked_ytd_from_the_first_verified_export_day_through_the_cutoff(self):
        c = f.sport_cash(self.v, "NHL")
        self.assertEqual((c["ytd_start"], c["ytd_label"]), ("2026-09-20", "Tracked YTD"))
        self.assertIn("2026-09-19 unverified", c["ytd_opening_note"])
        pick = [t for t in self.tickets if t["sport"] == "NHL" and t["ticket_status"] in ("SETTLED", "VOID")]
        self.assertEqual((c["ytd_bets"], c["ytd_cash_pnl"]), (len(pick), sum(t["net_pnl_cents"] for t in pick) / 100))

    def test_22_voids_count_once_at_zero_open_and_multi_leg_never_count(self):
        c = f.sport_cash(self.v, "NHL")
        self.assertEqual(c["weeks"][1]["voids_or_pushes"], 1)
        self.assertEqual(c["open_tickets"], 1)
        self.assertEqual(c["multi_leg_tickets_excluded_all_sports"], 1)
        self.assertEqual(f.sport_cash(self.v, "NBA")["ytd_bets"], 1)           # its own sport only

    def test_23_a_coverage_gap_blocks_the_affected_window(self):
        p = self.d / "gap.sqlite"
        build_db(p, spans=[("2026-09-20T05:00:00+00:00", "2026-12-01T06:00:00+00:00"),
                           ("2026-12-03T06:00:00+00:00", CUTOFF)])
        v = f.assess(p, backups=None, exports=None)
        c = f.sport_cash(v, "NHL")
        self.assertEqual(c["status"], "INCOMPLETE_COVERAGE")
        self.assertEqual([w["status"] for w in c["weeks"]], ["VERIFIED", "INCOMPLETE_COVERAGE", "VERIFIED", "VERIFIED"])
        self.assertIsNone(c["four_week_bets"])
        self.assertEqual(len(v["database"]["missing_coverage"]), 1)

    def test_24_dst_end_day_belongs_to_its_central_week(self):
        tickets = standard_tickets() + [_ticket("D1", 777, _ct(2026, 11, 1, 23, 30))]   # Sun 11/1: 25-hour day
        p = self.d / "dst.sqlite"
        build_db(p, tickets, cutoff="2026-11-03T16:00:00+00:00")
        c = f.sport_cash(f.assess(p, backups=None, exports=None), "NHL", basis="LAST_COMPLETE_DAY")
        self.assertEqual(c["four_week_end"], "2026-11-02")
        last = c["weeks"][-1]
        self.assertEqual((last["start_ct"], last["bets"], last["pnl"]), ("2026-10-27", 2, -3.23))   # D1 + Y2 (Fri 10/30)

    def test_25b_a_week_without_a_settled_ticket_is_blank_not_zero(self):
        p = self.d / "quiet.sqlite"
        build_db(p, [t for t in standard_tickets() if not t["bovada_reference"].startswith("W2")])
        c = f.sport_cash(f.assess(p, backups=None, exports=None), "NHL", basis="LAST_COMPLETE_DAY")
        self.assertEqual((c["weeks"][1]["status"], c["weeks"][1]["bets"], c["weeks"][1]["pnl"]),
                         ("NO_SETTLED_TICKETS", 0, None))
        self.assertTrue(c["weeks_reconcile_to_four_week"])

    def test_25_unsupported_sports_say_so(self):
        self.assertEqual(f.sport_cash(self.v, "MLB")["status"], "UNSUPPORTED")
        self.assertEqual(f.sport_cash(self.v, "NHL Grand Salami")["status"], "UNSUPPORTED")

    def test_26_calendar_year_after_2026_starts_january_first(self):
        tickets = [_ticket("J1", 400, _ct(2027, 1, 5)), _ticket("D9", 900, _ct(2026, 12, 30))]
        p = self.d / "y27.sqlite"
        build_db(p, tickets, cutoff="2027-01-26T16:00:00+00:00")
        c = f.sport_cash(f.assess(p, backups=None, exports=None), "NHL")
        self.assertEqual((c["ytd_start"], c["ytd_label"], c["ytd_bets"], c["ytd_cash_pnl"]), ("2027-01-01", "YTD", 1, 4.0))


class SheetIntegration(Base):
    def test_27_signal_links_carry_the_freshness_block_into_every_cash_window(self):
        from gambling.accounts import cash_windows
        from gambling.accounts.sheet_links import signal_links
        write_export(self.exports, "2026-12-29", self.tickets, cutoff="2026-12-29T16:00:00+00:00", run_id=2)
        with mock.patch.dict(os.environ, {"GAMBLING_PNL_WEEKLY": str(self.exports),
                                          "GAMBLING_DB_BACKUPS": str(self.backups)}):
            links = signal_links(self.db)
        self.assertEqual(links["blocked"], "STALE_DATABASE")
        w = cash_windows.windows({"run_id": 1, "sheet_links": links}, ("R", "Total", "S"), CUTOFF)
        self.assertEqual((w["4w_status"], w["ytd_status"], w["4w_pnl"]), ("STALE_DATABASE", "STALE_DATABASE", None))

    def test_28_current_history_leaves_signal_links_unchanged(self):
        from gambling.accounts.sheet_links import signal_links
        write_export(self.exports, "2026-12-22", self.tickets)
        with mock.patch.dict(os.environ, {"GAMBLING_PNL_WEEKLY": str(self.exports),
                                          "GAMBLING_DB_BACKUPS": str(self.backups)}):
            links = signal_links(self.db)
        self.assertNotIn("blocked", links)

    def test_29_a_failed_assessment_withholds_cash_and_the_receipt_agrees(self):
        # P0-4 (Codex, 12/29): this returned None (fail open) before the correction
        with mock.patch.object(f, "assess", side_effect=RuntimeError("boom")):
            self.assertEqual(f.blocking_reason(self.db), "SOURCE_UNAVAILABLE")
            rec = f.record_run("NBA", slate_date="2026-12-23", run_id="R2", accounts_db=self.db, data_dir=self.d)
        self.assertEqual(rec["freshness_status"], "SOURCE_UNAVAILABLE")
        self.assertTrue(Path(rec["receipt_path"]).is_file())

    def test_29b_unreadable_database_withholds_cash(self):
        bad = self.d / "garbage.sqlite"
        bad.write_bytes(b"not a database" * 100)
        self.assertEqual(f.blocking_reason(bad), "SOURCE_UNAVAILABLE")

    def test_29c_failed_integrity_check_withholds_cash(self):
        real = f.inspect_db
        with mock.patch.object(f, "inspect_db", side_effect=lambda p: dict(real(p), integrity="*** page 3 corrupt")):
            self.assertEqual(f.blocking_reason(self.db), "SOURCE_UNAVAILABLE")

    def test_29d_unreachable_optional_sources_do_not_withhold_cash(self):
        self.assertIsNone(f.blocking_reason(self.db))           # backup/export paths do not exist here

    def test_29e_withheld_cash_shows_the_same_status_on_the_sheet(self):
        from gambling.accounts import cash_windows
        from gambling.accounts.sheet_links import signal_links
        with mock.patch.object(f, "assess", side_effect=RuntimeError("boom")):
            links = signal_links(self.db)
        self.assertEqual(links["blocked"], "SOURCE_UNAVAILABLE")
        w = cash_windows.windows({"run_id": 1, "sheet_links": links}, ("R", "Total", "S"), CUTOFF)
        self.assertEqual((w["4w_status"], w["ytd_status"]), ("SOURCE_UNAVAILABLE", "SOURCE_UNAVAILABLE"))

    def test_29f_operational_defaults_never_apply_to_a_temporary_folder(self):
        from gambling import ops
        from gambling.config import default_paths
        with mock.patch.object(ops, "_windows", return_value=True):
            self.assertFalse(ops.operational(self.db))
            self.assertTrue(ops.operational(default_paths().data_dir / "accounts" / "accounts.sqlite"))
        with mock.patch.dict(os.environ, {}, clear=False):
            for k in ("GAMBLING_DB_BACKUPS", "GAMBLING_PNL_WEEKLY"):
                os.environ.pop(k, None)
            with mock.patch.object(ops, "_windows", return_value=True):
                self.assertIsNone(f.default_backups(self.db))
                self.assertIsNone(f.default_exports(self.db))

    def test_30_receipt_is_written_outside_the_run_folder_with_the_required_fields(self):
        run = self.d / "runs" / "NHL" / "R3"
        run.mkdir(parents=True)
        write_export(self.exports, "2026-12-22", self.tickets)
        with mock.patch.dict(os.environ, {"GAMBLING_PNL_WEEKLY": str(self.exports),
                                          "GAMBLING_DB_BACKUPS": str(self.backups)}):
            rec = f.record_run("NHL", slate_date="2026-12-23", run_id="R3", accounts_db=self.db, data_dir=self.d,
                               run_dir=run, published=[run / "betsheet.csv"])
        self.assertEqual(list(run.iterdir()), [])
        body = json.loads((self.d / "reports" / "cash_receipts" / "NHL" / "latest.json").read_text(encoding="utf-8"))
        for k in ("sport", "slate_date", "run_id", "generated_at_utc", "application_commit", "accounts_import_id",
                  "accounts_link_run_id", "accounts_coverage_end", "latest_complete_settlement_date_ct",
                  "latest_backup", "latest_weekly_export_date", "weekly_export_coverage_end", "reconciliation_status",
                  "freshness_status", "four_week_start", "four_week_end", "four_week_bets", "four_week_cash_pnl",
                  "ytd_start", "ytd_bets", "ytd_cash_pnl", "attributed_ticket_count", "unattributed_ticket_count",
                  "missing_ticket_count", "duplicate_ticket_count", "reconciliation_difference_cents", "warnings",
                  "published_output_files", "cash_check_executed"):
            self.assertIn(k, body)
        self.assertEqual((body["freshness_status"], body["published_output_files"]), ("CURRENT", ["betsheet.csv"]))


if __name__ == "__main__":
    unittest.main()


class HealthSummary(Base):
    def test_31_summary_reports_receipts_and_pointers_without_paths_or_references(self):
        from gambling.ops import health
        data = self.d / "data"
        (data / "daily" / "NHL" / "R9").mkdir(parents=True)
        (data / "daily" / "NHL" / "NHL_current.json").write_text(json.dumps({
            "run_dir": str(data / "daily" / "NHL" / "R9"), "published_utc": "2026-12-23T13:05:00+00:00",
            "files": {"NHL_betsheet_current.csv": {"status": "REPLACED"}}}), encoding="utf-8")
        f.record_run("NHL", slate_date="2026-12-23", run_id="R9", accounts_db=self.db, data_dir=data,
                     run_dir=data / "daily" / "NHL" / "R9")
        drive = self.d / "drive"
        r = health.write(data, drive=drive, now=datetime(2026, 12, 23, 14, tzinfo=timezone.utc))
        self.assertEqual(r["local"], "WRITTEN")
        h = json.loads((drive / "health.json").read_text(encoding="utf-8"))
        nhl = next(s for s in h["sports"] if s["sport"] == "NHL")
        self.assertEqual((nhl["published_run"], nhl["run_id"], nhl["freshness_status"]), ("R9", "R9", "CURRENT"))
        mlb = next(s for s in h["sports"] if s["sport"] == "MLB")
        self.assertEqual(mlb["status"], "UNSUPPORTED")
        nba = next(s for s in h["sports"] if s["sport"] == "NBA")
        self.assertIn("no cash reconciliation receipt yet", nba["exceptions"])
        text = (drive / "health.json").read_text(encoding="utf-8") + (drive / "cash_receipts" / "NHL_latest.json").read_text(encoding="utf-8")
        self.assertNotIn(str(self.d), text)
        for t in self.tickets:
            self.assertNotIn(f'"{t["bovada_reference"]}"', text)
        # P1-1: a pointer and receipt without a passed publication check of this run are not "OK"
        self.assertIn("| NHL | ATTENTION | R9 |", (drive / "health.md").read_text(encoding="utf-8"))
        self.assertIn("publication not verified yet", nhl["exceptions"])

    def test_32_pointer_to_a_different_run_than_the_receipt_is_flagged(self):
        from gambling.ops import health
        data = self.d / "data"
        (data / "daily" / "NBA").mkdir(parents=True)
        (data / "daily" / "NBA" / "NBA_current.json").write_text(json.dumps({
            "run_dir": "OLD1", "published_utc": "2026-12-20T13:05:00+00:00", "files": {}}), encoding="utf-8")
        f.record_run("NBA", slate_date="2026-12-23", run_id="NEW2", accounts_db=self.db, data_dir=data,
                     run_dir=data / "runs" / "NEW2")
        s = health.sport_health(data, "NBA", datetime(2026, 12, 23, 14, tzinfo=timezone.utc))
        self.assertEqual(s["status"], "ATTENTION")
        self.assertTrue(any("different runs" in e for e in s["exceptions"]))
        self.assertTrue(any("h old" in e for e in s["exceptions"]))
