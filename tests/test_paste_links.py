"""user_paste_prebet links (linker /8): pinned NHL runs, NCAAFB pasted boards, and the cash boundary (synthetic only)."""
import csv
import hashlib
import io
import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.accounts import paste_links
from gambling.accounts.sheet_links import REASON_CODES, classify, link_tickets, signal_links

from tests.test_nhl_links import FIELDS, ticket, v11, write_run
from tests import test_weekly_report as weekly

FIRST = {"NHL": datetime(2026, 12, 1, tzinfo=timezone.utc)}
LEDGER = "run/scoring/native/run/scored/all_scored.csv"


def _csv(rows, fields=FIELDS) -> bytes:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def add_modeldata(db: Path, runs):
    """``runs``: (run_id, cutoff, {stage_path: bytes}); a value of (bytes, recorded_sha) fakes a bad ledger."""
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE IF NOT EXISTS md_model_runs (run_id TEXT, run_kind TEXT, sport TEXT, input_cutoff_utc TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS md_run_inputs (run_id TEXT, stage_path TEXT, source_sha256 TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS md_source_file_chunks (sha256 TEXT, chunk_no INTEGER, data BLOB)")
    for run_id, cutoff, files in runs:
        con.execute("INSERT INTO md_model_runs VALUES (?, 'RESEARCH', 'NHL', ?)", (run_id, cutoff))
        for path, data in files.items():
            data, sha = data if isinstance(data, tuple) else (data, hashlib.sha256(data).hexdigest())
            con.execute("INSERT INTO md_run_inputs VALUES (?, ?, ?)", (run_id, path, sha))
            con.execute("INSERT INTO md_source_file_chunks VALUES (?, 0, ?)", (sha, data))
    con.commit()
    con.close()


def pinned(run_id="NHL_V11_RESEARCH_2026-12-17_x", started="2026-12-17T16:44:34+00:00",
           ingested="2026-12-17T16:44:35Z", rows=None):
    files = {LEDGER: _csv(rows or [v11(), v11(model="Day-0 Champion", role="CHAMPION", tier="Pass / Not scored",
                                               ev="-0.016")]),
             "run/scoring/native/daily_receipt.json": json.dumps({"started_utc": started}).encode(),
             "run/scoring/native/intake/receipt.json": json.dumps({"ingested_utc": ingested}).encode()}
    return run_id, None, files


class Loading(unittest.TestCase):
    def test_run_time_hash_and_missing_time(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "g.sqlite"
            bad = _csv([v11()])
            add_modeldata(db, [pinned(),
                               ("NHL_V11_RECOVERED_2026-12-10_original", None, {"run/scored/all_scored.model_only.csv":
                                                                               _csv([v11()])}),
                               ("NHL_V11_RECOVERED_2026-12-06_original", "2026-12-06T15:41:10+00:00",
                                {"run/scored/all_scored.model_only.csv": (bad, "0" * 64)})])
            rows, runs = paste_links.load_rows(db, Path(d))
            self.assertEqual(sorted(runs.values()), ["LEDGER_HASH_MISMATCH", "NO_RUN_TIME", "TIMED"])
            self.assertEqual(len(rows), 2)
            r = rows[0]
            # the later of scoring start and paste ingest bounds the quote; the quote time itself stays unknown
            self.assertEqual(r["score_as_of_utc"], "2026-12-17T16:44:35+00:00")
            self.assertIsNone(r["quote_as_of_utc"])
            self.assertEqual((r["_seal"], r["_source"]), ("USER_PASTE_UNAUTHENTICATED", "MODELDATA_PIN"))


class Classify(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.db = d / "g.sqlite"
        add_modeldata(self.db, [pinned()])
        self.rows, _ = paste_links.load_rows(self.db, d)

    def tearDown(self):
        self.tmp.cleanup()

    def links(self, t, strict_rows=()):
        strict = classify(t, list(strict_rows), FIRST)
        return strict, paste_links.classify(t, strict, self.rows, list(strict_rows))

    def test_paste_link_is_labeled_and_never_strict(self):
        strict, pasted = self.links(ticket())
        self.assertEqual(strict[0]["reason_code"], "MISSING_EVENT")          # the strict result is kept
        first = pasted[0]
        self.assertEqual((first["attribution_class"], first["reason_code"]), ("PASTE_SIGNAL_EXACT", "PASTE_SIGNAL_EXACT"))
        self.assertEqual((first["attribution_basis"], first["archive_status"], first["chronology"], first["row_source"]),
                         ("user_paste_prebet", "USER_PASTE_UNAUTHENTICATED", "INGEST_BOUNDED", "MODELDATA_PIN"))
        self.assertIsNone(first["quote_as_of_utc"])
        self.assertIn("quote time unknown", first["reason"])
        self.assertIn("PASTE_AGAINST_MODEL_EV", {lk["reason_code"] for lk in pasted})   # D4 and D3 views kept
        self.assertTrue({lk["reason_code"] for lk in pasted} <= set(paste_links.REASON_CODES))
        self.assertFalse(set(paste_links.REASON_CODES) & set(REASON_CODES))
        self.assertFalse({lk["attribution_class"] for lk in pasted} & {"SHEET_SIGNAL_EXACT", "SHEET_SIGNAL_PRICE_DIFF"})

    def test_price_difference(self):
        _, pasted = self.links(ticket(price_american=-140.0))
        self.assertEqual(pasted[0]["attribution_class"], "PASTE_SIGNAL_PRICE_DIFF")

    def test_chronology(self):
        self.assertEqual(self.links(ticket(placed_utc="2026-12-17T16:00:00+00:00"))[1], [])   # placed before the run
        late = json.dumps([{"event_id": 555, "event_date": "2026-12-17T16:00:00Z", "period": "Game"}])
        self.assertEqual(self.links(ticket(legs_json=late))[1], [])          # kickoff before the run
        self.assertEqual(self.links(ticket(is_live=1))[1], [])
        self.assertEqual(self.links(ticket(direction="Home", selection="Tampa Bay Lightning -1.5"))[1], [])

    def test_strict_evidence_supersedes_paste(self):
        with tempfile.TemporaryDirectory() as d:
            write_run(Path(d), [v11()])                                    # sealed run 2026-12-17 15:00 credits
            from gambling.accounts import nhl_rows
            sealed = nhl_rows.load_rows(Path(d))[0]
        strict, pasted = self.links(ticket(), sealed)
        self.assertEqual(strict[0]["attribution_class"], "SHEET_SIGNAL_EXACT")
        self.assertEqual(pasted, [])
        later = [{**r, "_seal": "UNSEALED", "score_as_of_utc": "2026-12-17T19:00:00Z"} for r in sealed]
        self.assertEqual(self.links(ticket(), later)[1], [])                 # a later run of any status wins (D1)
        untimed = [{**r, "_seal": "UNSEALED", "quote_as_of_utc": None, "score_as_of_utc": None} for r in sealed]
        strict, pasted = self.links(ticket(), untimed)
        self.assertEqual((strict[0]["reason_code"], pasted), ("CHRONOLOGY_UNVERIFIED", []))   # order unknown
        earlier = [{**r, "_seal": "UNSEALED", "score_as_of_utc": "2026-12-17T10:00:00Z",
                    "quote_as_of_utc": "2026-12-17T09:59:00Z"} for r in sealed]
        strict, pasted = self.links(ticket(), earlier)
        self.assertEqual((strict[0]["reason_code"], pasted[0]["attribution_class"]),
                         ("SEAL_BROKEN", "PASTE_SIGNAL_EXACT"))              # an older unsealed run does not


class NcaafbBoard(unittest.TestCase):
    COLS = ["source_order", "date_as_pasted", "time_as_pasted", "away", "home", "market", "side", "line",
            "american_odds", "model_release_id", "model_status", "tier", "p_win", "ev", "source"]

    def board(self, root, rows):
        folder = Path(root) / "daily" / "NCAAFB" / "2026-12-15" / "20261215T212928Z_user_paste_blocked"
        folder.mkdir(parents=True)
        (folder / "manifest.json").write_text(json.dumps({"kind": "NCAAFB_PASTED_BOARD_BLOCKED_V1",
                                                          "generated_at_utc": "2026-12-15T21:29:29+00:00"}))
        (folder / "all_records.csv").write_bytes(_csv(rows, self.COLS))

    def rec(self, **kw):
        r = dict(source_order="1", date_as_pasted="2026-12-20", time_as_pasted="1:00 PM", away="Toledo",
                 home="Georgia Southern", market="Moneyline", side="Away", line="", american_odds="EVEN",
                 model_release_id="", model_status="BLOCKED", tier="", p_win="", ev="", source="USER_PASTED_BOVADA_TEXT")
        r.update(kw)
        return r

    def ticket(self, **kw):
        leg = {"event_id": 9, "event_date": "2026-12-20T19:00:00Z", "period": "Game"}
        t = ticket(sport="NCAAFB", market="Moneyline", away="Toledo", home="Georgia Southern", selection="Toledo",
                   direction="Away", price_american=100.0, placed_utc="2026-12-16T15:00:00+00:00",
                   legs_json=json.dumps([leg]))
        t.update(kw)
        return t

    def test_blocked_board_and_duplicate_pairs(self):
        with tempfile.TemporaryDirectory() as d:
            self.board(d, [self.rec(), self.rec(source_order="2", side="Home", home="Georgia Southern")])
            rows, runs = paste_links.load_rows(Path(d) / "none.sqlite", Path(d), ("NCAAFB",))
            self.assertEqual(list(runs.values()), ["TIMED"])
            first = {"NCAAFB": datetime(2026, 12, 18, tzinfo=timezone.utc)}
            t = self.ticket()
            strict = classify(t, [], first)
            self.assertEqual(strict[0]["reason_code"], "PRE_ARCHIVE")
            (lk,) = paste_links.classify(t, strict, rows, [])
            self.assertEqual((lk["attribution_class"], lk["reason_code"], lk["price_scored"]),
                             ("PASTE_SCORED_NOT_SIGNAL", "PASTE_MISSING_PROBABILITY", 100.0))
        with tempfile.TemporaryDirectory() as d:                         # the same pair twice: no time zone to split
            self.board(d, [self.rec(), self.rec(source_order="9", date_as_pasted="2026-12-27")])
            rows, _ = paste_links.load_rows(Path(d) / "none.sqlite", Path(d), ("NCAAFB",))
            t = self.ticket()
            self.assertEqual(paste_links.classify(t, classify(t, [], first), rows, []), [])


class CashBoundary(unittest.TestCase):
    """End to end: the paste link is stored and reported, but never primary, never signal cash."""
    _coverage = weekly.WeeklyPackage._coverage
    tearDown = weekly.WeeklyPackage.tearDown

    def setUp(self):
        weekly.WeeklyPackage.setUp(self)
        leg = {"event_id": 555, "event_date": "2026-12-11T00:00:00Z", "period": "Game"}
        h1 = weekly._ticket("H1", 1000, sport="NHL", market="Spread", away="Calgary Flames", home="Tampa Bay Lightning",
                     selection="Calgary Flames +1.5", direction="Away", price_american=-125.0,
                     placed_utc="2026-12-10T18:00:00+00:00", settled_utc="2026-12-11T03:00:00+00:00",
                     legs_json=json.dumps([leg]))
        con = sqlite3.connect(self.acct)
        con.execute(f"INSERT INTO c_raw_tickets ({','.join(h1)}) VALUES ({','.join('?' * len(h1))})", tuple(h1.values()))
        con.commit()
        con.close()
        add_modeldata(self.scoring, [pinned(started="2026-12-10T16:00:00+00:00", ingested="2026-12-10T16:00:01Z",
                                            rows=[v11(**{"line": "1.5"}) | {"start_utc": "2026-12-11T00:00:00Z"}])])

    def test_paste_link_stays_out_of_cash(self):
        from gambling.accounts.weekly_report import weekly_report
        now = datetime(2026, 12, 15, 12, tzinfo=timezone.utc)
        res = link_tickets(self.acct, self.scoring, self.data, now=now)
        self.assertEqual(res["counts"]["PRE_ARCHIVE"], 2)                   # N1 and H1: primary counts unchanged
        self.assertEqual(res["user_paste_prebet"]["tickets_by_first_class"], {"NHL:PASTE_SIGNAL_EXACT": 1})
        con = sqlite3.connect(self.acct)
        strict = con.execute("SELECT is_primary, attribution_class FROM ticket_sheet_links "
                             "WHERE bovada_reference='H1' ORDER BY link_no").fetchall()
        pasted = con.execute("SELECT attribution_class, attribution_basis, strict_reason_code, chronology, "
                             "quote_as_of_utc FROM ticket_paste_links WHERE bovada_reference='H1'").fetchall()
        con.close()
        self.assertEqual(strict, [(1, "PRE_ARCHIVE")])                       # the strict table is unchanged
        self.assertEqual(pasted, [("PASTE_SIGNAL_EXACT", "user_paste_prebet", "PRE_ARCHIVE", "INGEST_BOUNDED", None)])
        self.assertNotIn("H1", {lk.get("bovada_reference") for lk in signal_links(self.acct)["links"]})
        self.assertEqual(link_tickets(self.acct, self.scoring, self.data, now=now)["status"], "UNCHANGED")
        w = weekly_report(self.acct, self.data, Path(self.tmp.name) / "out", now=now)
        self.assertTrue(w["reconciliation"]["balanced"], w["reconciliation"]["checks"])
        self.assertEqual(w["reconciliation"]["signal_primary_pnl_usd"], 10.0)  # S1 only, as before
        out = Path(w["dir"])
        with open(out / "segment_pnl.csv", encoding="utf-8") as f:
            self.assertNotIn("NHL", {r["sport"] for r in csv.DictReader(f)})
        with open(out / "user_paste_links.csv", encoding="utf-8") as f:
            self.assertEqual([r["bovada_reference"] for r in csv.DictReader(f)], ["H1"])
        with open(out / "user_paste_segment_pnl.csv", encoding="utf-8") as f:
            paste = list(csv.DictReader(f))
        self.assertEqual({(r["sport"], r["kind"], r["attribution_basis"]) for r in paste},
                         {("NHL", "signal", "user_paste_prebet")})
        manifest = json.loads((out / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["user_paste_prebet"]["tickets"], 1)


if __name__ == "__main__":
    unittest.main()
