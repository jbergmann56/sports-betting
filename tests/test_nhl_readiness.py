from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gambling.betsheets.nhl import readiness as r


def receipt():
    return dict(date="2026-12-04", status="COMPLETE_OFFLINE_RESEARCH",
                quote_status="USER_PASTED_UNAUTHENTICATED", schedule_source="caller")


def row(**kw):
    data = dict(game="A @ B", market="ML", selection="A", line="",
                american_odds="120", model="Day-0 Champion", puckcast_ev="",
                actual_cutoff="2026-11-10", internal_ev="0.02",
                scoring_status="FROZEN_CHAMPION_PROVISIONAL", adjusted_kelly="")
    data.update(kw)
    return data


class ReadinessTests(unittest.TestCase):
    def test_coverage_counts_unique_contracts_not_models_and_zero_is_present(self):
        rows = [row(puckcast_ev="0"), row(model="Week 8",puckcast_ev="0"),
                row(selection="B",american_odds="-140"),
                row(market="GS Total",selection="Under",line="26.5"),
                row(market="OU",internal_ev="",scoring_status="BLOCKED_MISSING_QUOTE"),
                row(market="PL",internal_ev="",scoring_status="UNSUPPORTED_MARKET")]
        out = r.summarize(rows,receipt())
        self.assertEqual(out["puckcast"]["quoted_ml_contracts"],2)
        self.assertEqual(out["puckcast"]["matched_ml_contracts"],1)
        self.assertEqual(out["puckcast"]["status"],"PARTIAL")
        self.assertEqual(out["coverage"],dict(rows=6,scored=4,positive=4,blocked=1,
                                              unsupported=1,adjusted_kelly_available=0))
        self.assertEqual(out["grand_salami"]["status"],"RESEARCH_ONLY")
        self.assertEqual(out["actual_cash_pnl"]["status"],"LAST_SETTLEMENT_BEFORE_PRIOR_DAY")
        self.assertFalse(out["wager_authorization"])

    def test_missing_optional_data_is_not_failure_or_certification(self):
        out = r.summarize([row(actual_cutoff="No sample")],receipt())
        self.assertEqual(out["history"]["status"],"SNAPSHOT_UNAVAILABLE")
        self.assertEqual(out["puckcast"]["status"],"MISSING")
        self.assertEqual(out["actual_cash_pnl"]["status"],"NO_SAMPLE")
        self.assertEqual(out["grand_salami"]["status"],"NOT_SUPPLIED")
        self.assertFalse(out["schedule"]["raw_verified_in_intake"])
        self.assertFalse(out["actual_cash_pnl"]["ledger_freshness_certified"])

    def test_complete_baseline_coverage_not_freshness_certification(self):
        rec = dict(receipt(), partial_slate=True,official_schedule_raw_sha256="pinned")
        out = r.summarize([row(puckcast_ev="-0.01",actual_cutoff="2026-12-03")],rec)
        self.assertEqual(out["puckcast"]["status"],"COMPLETE_QUOTED_ML")
        self.assertFalse(out["puckcast"]["publication_freshness_certified"])
        self.assertTrue(out["schedule"]["partial_slate"])
        self.assertEqual(out["actual_cash_pnl"]["status"],"LAST_SETTLEMENT_PRIOR_DAY")
        self.assertFalse(out["actual_cash_pnl"]["ledger_freshness_certified"])

    def test_future_actual_cutoff_rejected(self):
        with self.assertRaisesRegex(ValueError,"not pregame"):
            r.summarize([row(actual_cutoff="2026-12-04")],receipt())

    def test_history_snapshot_exclusive_cutoff_and_tamper_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            path=root/"native/state_snapshot/nhl.sqlite"
            path.parent.mkdir(parents=True)
            with closing(sqlite3.connect(path)) as db:
                db.execute("CREATE TABLE games(date TEXT)")
                db.executemany("INSERT INTO games VALUES (?)",[(d,) for d in
                               ("2026-12-02","2026-12-03","2026-12-04")])
                db.commit()
            before=path.read_bytes()
            daily=dict(date="2026-12-04",state_snapshot_sha256={"nhl.sqlite":r.delivery.digest(path)})
            out=r.history_snapshot(root,daily)
            self.assertEqual(out["games_before_cutoff"],2)
            self.assertEqual(out["latest_result_date"],"2026-12-03")
            self.assertEqual(out["status"],"PRIOR_DAY_PRESENT")
            self.assertFalse(out["coverage_certified"])
            self.assertEqual(path.read_bytes(),before)
            path.write_bytes(before+b"tampered")
            with self.assertRaisesRegex(ValueError,"checksum mismatch"):
                r.history_snapshot(root,daily)

    def test_inspect_refuses_unverified_manifest(self):
        with patch.object(r.delivery,"load_verified",side_effect=ValueError("bad manifest")):
            with self.assertRaisesRegex(ValueError,"bad manifest"):
                r.inspect(Path("."))

    def test_inspect_refuses_date_mismatch(self):
        with patch.object(r.delivery,"load_verified",return_value=({},receipt(),{"date":"2026-12-03"})):
            with self.assertRaisesRegex(ValueError,"date mismatch"):
                r.inspect(Path("."))


if __name__ == "__main__":
    unittest.main()
