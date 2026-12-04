"""NBA R3 challenger + V3 full-market layer: recovered-artifact integrity and the Nov 28 handoff regression.

The Nov 28 user-supplied snapshot (ChatGPT handoff section 11) is a REGRESSION fixture, not a target the
models are forced to hit. Expected values are what the frozen files produce; the ChatGPT-reported figures
are checked as rounded published values (EV/Full Kelly to 0.01 percentage point).
"""
import csv
import hashlib
import json
import unittest
from pathlib import Path

from gambling.models.nba import fullmarket as fm
from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures" / "nba_20261128_handoff"
# ChatGPT handoff 2026-11-28, provisional original-tier results (EV, Full Kelly), rounded to 0.01 pp.
CHATGPT_REPORTED = {("R4", "Brooklyn Nets +7"): (0.0194, 0.0237), ("R4", "Milwaukee Bucks +12"): (0.0406, 0.0464),
                    ("R4", "Philadelphia 76ers +13"): (0.0202, 0.0237), ("R3", "Philadelphia 76ers +13"): (0.0202, 0.0237)}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tier_rows(forecasts):
    return {r["Selection"]: r for r in forecasts if r["Tier"] in ("B", "B+")}


class RecoveredArtifacts(unittest.TestCase):
    def test_r3_release_hashes(self):
        pins = json.loads((fm.R3_DIR / "RELEASE_HASHES.json").read_text())
        for rel, h in pins.items():
            self.assertEqual(sha(fm.R3_DIR / rel), h, rel)
        self.assertEqual(sha(fm.R3_DIR / "nba.py")[:16], "d11df93868d1cc66")  # = v0.8.10 asset map

    def test_r3_shares_v27_coefficients_with_r4(self):
        self.assertEqual(sha(fm.R3_DIR / "data" / "v27_coefficients.json"), fm.V27_COEFFICIENTS_SHA)
        self.assertEqual(sha(fm.R4_DIR / "data" / "v27_coefficients.json"), fm.V27_COEFFICIENTS_SHA)

    def test_v3_loads_hash_checked(self):
        v3, cfg = fm.load_v3()
        self.assertEqual(cfg["model_version"], fm.V3_LABEL)
        # V3 data authority = R4's previous historical master (the "V27 authoritative master")
        self.assertEqual(cfg["data_sha256"], sha(fm.R4_DIR / "data" / "previous_historical_master.csv"))

    def test_v27_segment_statistics(self):
        s = fm.v27_segments()
        self.assertEqual((s["Spread B"]["n"], round(s["Spread B"]["units"], 3)), (315, 13.364))
        self.assertEqual((s["Moneyline B+"]["n"], round(s["Moneyline B+"]["units"], 3)), (173, 49.175))
        self.assertEqual((s["Total Under B"]["n"], round(s["Total Under B"]["units"], 3)), (87, 10.364))


class Nov28Regression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = json.loads((FIX / "inputs" / "2026-11-28_nba_quotes.json").read_text())
        cls.expected = {m: read(FIX / "expected" / f"{m}_forecasts.csv") for m in ("R4", "R3")}

    def test_fixture_hashes(self):
        self.assertEqual(sha(FIX / "inputs" / "nba_history_through_2026-11-27.csv"),
                         "f078a724a407f4bc9af67b77cf9d705dc60233e88918ce3e0af63cf707f3c775")
        self.assertEqual(sha(FIX / "inputs" / "2026-11-28_nba_quotes.json"),
                         "48018a3f8cda32d29414adb87bfe4a6125141d42f9586f0eefa74108151ba9c7")

    def test_original_tier_contracts(self):
        self.assertEqual(sorted(tier_rows(self.expected["R4"])),
                         ["Brooklyn Nets +7", "Milwaukee Bucks +12", "Philadelphia 76ers +13"])
        self.assertEqual(sorted(tier_rows(self.expected["R3"])), ["Philadelphia 76ers +13"])

    def test_v3_push_aware_ev_matches_reported(self):
        v3, cfg = fm.load_v3()
        for model in ("R4", "R3"):
            for g in self.games:
                fc = [r for r in self.expected[model] if r["Game"] == g[1]]
                sc = fm.score_game(v3, cfg, fc[0], g)
                for (market, side), r in sc.items():
                    if not r["tier_score"]:
                        continue
                    team = g[2] if side == "Away" else g[3]
                    line = g[4] if side == "Away" else -g[4]
                    sel = f"{team} {line:+g}"
                    ev, fk = CHATGPT_REPORTED[(model, sel)]
                    self.assertAlmostEqual(r["tier_score"]["ev"], ev, delta=0.00005, msg=(model, sel))
                    self.assertAlmostEqual(r["tier_score"]["full_kelly"], fk, delta=0.00005, msg=(model, sel))
                    native = tier_rows(fc)[sel]
                    # push cancels in Kelly: V3 unconditional Kelly == frozen conditional Kelly
                    self.assertAlmostEqual(r["tier_score"]["full_kelly"], float(native["Full_Kelly"]), places=12)

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_frozen_scorers_reproduce_fixture(self):
        q, h = FIX / "inputs" / "2026-11-28_nba_quotes.json", FIX / "inputs" / "nba_history_through_2026-11-27.csv"
        for model in ("R4", "R3"):
            fresh, exp = fm.run_frozen(model, q, h), self.expected[model]
            self.assertEqual(len(fresh), len(exp))
            for a, b in zip(fresh, exp):
                for k in ("Game", "Market", "Selection", "Odds", "Tier", "Sizing_Status"):
                    self.assertEqual(a[k], b[k], (model, k))
                for k in ("Model_P", "EV", "Full_Kelly", "Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P"):
                    if a[k] or b[k]:
                        self.assertAlmostEqual(float(a[k]), float(b[k]), delta=1e-9, msg=(model, k))



class CashAttribution(unittest.TestCase):
    def test_exact_prebet_cash_and_ambiguous_links(self):
        import sqlite3
        import tempfile
        from contextlib import closing
        from gambling.pipeline.nba_fullmarket import actual_attributable, exposure_summary, pnl_rows

        with tempfile.TemporaryDirectory() as tmp:
            accounts, scoring = Path(tmp)/"accounts.sqlite", Path(tmp)/"scoring.sqlite"
            with closing(sqlite3.connect(accounts)) as c, c:
                c.executescript("""
                    CREATE TABLE latest_passed_run(run_id);
                    INSERT INTO latest_passed_run VALUES(1);
                    CREATE TABLE wagers(run_id,wager_key,sport,market,stake_cents,net_pnl_cents,
                        prebet_evidence_category,original_frozen_tier,odds_american,placed_utc,settled_utc);
                    CREATE TABLE wager_links(run_id,wager_key,score_id,match_grade,quote_utc,placed_utc);
                    CREATE TABLE c_raw_tickets(run_id,sport,ticket_status,market,risk_cents,net_pnl_cents,settled_utc);
                """)
                for key, pnl in [('win', 10000), ('loss', -11000), ('push', 0), ('ambiguous', 10000), ('late', 10000),
                                 ('unlinked', -11000), ('missing_tier', -11000), ('price_moved', -11000),
                                 ('wrong_zone', -11000)]:
                    c.execute("INSERT INTO wagers VALUES(1,?,'NBA','Spread',11000,?,'EXACT_PREBET_PRODUCTION_QUALIFIED','B',-110,'2026-11-28T18:00:00Z','2026-11-29T01:00:00Z')", (key,pnl))
                c.execute("UPDATE wagers SET original_frozen_tier=NULL WHERE wager_key='missing_tier'")
                for key, score, grade in [('win','s1','PREBET_EXACT_CONTRACT_AND_PRICE'),('win','s2','EXACT'),
                                          ('loss','s1','PREBET_EXACT_CONTRACT_AND_PRICE'),('push','s1','PREBET_EXACT_CONTRACT_AND_PRICE'),
                                          ('ambiguous','s1','PREBET_EXACT_CONTRACT_AND_PRICE'),('ambiguous','s3','PREBET_EXACT_CONTRACT_AND_PRICE'),
                                          ('late','s4','PREBET_EXACT_CONTRACT_AND_PRICE'),('missing_tier','s1','PREBET_EXACT_CONTRACT_AND_PRICE'),
                                          ('price_moved','s1','PREBET_LINE_ONLY_PRICE_MOVED')]:
                    c.execute("INSERT INTO wager_links VALUES(1,?,?,?,'2026-11-28T17:00:00.000000Z','2026-11-28T18:00:00Z')", (key,score,grade))
                c.execute("INSERT INTO wager_links VALUES(1,'wrong_zone','s1','PREBET_EXACT_CONTRACT_AND_PRICE','2026-11-28T17:00:00.000000+01:00','2026-11-28T18:00:00Z')")
                c.executemany("INSERT INTO c_raw_tickets VALUES(1,'NBA','SETTLED',?,?,?,'2026-11-29T01:00:00Z')",
                              [('Spread',11000,-11000),('Total',5000,4500)])
            with closing(sqlite3.connect(scoring)) as c, c:
                c.executescript("""
                    CREATE TABLE model_score_attribution(score_id,sport,release_id,market,tier,attribution,action_status,
                        production_authorized,quoted_odds,quote_captured_utc);
                    CREATE TABLE model_scores(score_id,scored_at_utc);
                """)
                for score, release, when in [('s1',fm.RELEASE_ID['R4'],'17:01'),('s2',fm.RELEASE_ID['R4'],'17:02'),
                                              ('s3','OTHER_RELEASE','17:01'),('s4',fm.RELEASE_ID['R4'],'18:01')]:
                    c.execute("INSERT INTO model_score_attribution VALUES(?,'NBA',?,'Spread','B','DIRECT','PRODUCTION_QUALIFIED',1,-110,'2026-11-28T17:00:00.000556Z')", (score,release))
                    c.execute("INSERT INTO model_scores VALUES(?,?)", (score,'2026-11-28T'+when+':00Z'))
            a = actual_attributable(accounts, scoring)
            self.assertEqual(a['by_segment'], {(fm.RELEASE_ID['R4'],'Spread','B'): dict(n=3,stake=330.0,pnl=-10.0)})
            self.assertEqual(a['by_market']['Spread']['n'],9)
            self.assertEqual(a['raw_by_market']['Spread']['n'], 1)
            self.assertEqual(a['raw_by_market']['Total']['pnl'], 45.0)
            before = actual_attributable(accounts, scoring, settled_through_utc="2026-11-28T23:59:00Z")
            self.assertEqual((before["by_market"], before["by_segment"]), ({}, {}))
            at_settlement = actual_attributable(accounts, scoring, settled_through_utc="2026-11-29T01:00:00Z")
            self.assertEqual(at_settlement["by_segment"], a["by_segment"])
            self.assertEqual(at_settlement["by_market"], a["by_market"])
            self.assertEqual(a["exposure"]["status"], "EXPOSURE_SCHEMA_UNAVAILABLE")
            self.assertEqual(actual_attributable(accounts)['by_segment'],{})
            summary = pnl_rows({},None,a)
            self.assertTrue(all(r['Unit']=='USD' for r in summary))
            self.assertEqual(summary[-1]['P&L per Bet'],-3.33)
            self.assertAlmostEqual(summary[-1]['ROI'],-10/330)
            self.assertIn('do not sum',summary[-1]['Basis'])

    def test_exposure_requires_current_coverage(self):
        import sqlite3
        import tempfile
        from contextlib import closing
        from gambling.pipeline.nba_fullmarket import exposure_summary
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "accounts.sqlite"
            with closing(sqlite3.connect(db)) as c, c:
                c.executescript("""
                    CREATE TABLE latest_passed_run(run_id);
                    INSERT INTO latest_passed_run VALUES(1);
                    CREATE TABLE coverage_windows(stem,from_utc,to_utc,covers,status);
                    INSERT INTO coverage_windows VALUES('x','2026-11-01T00:00:00Z','2026-11-24T00:00:00Z',1,'COMPLETE');
                    CREATE TABLE c_raw_tickets(run_id,sport,ticket_status,risk_cents,placed_utc,settled_utc);
                    INSERT INTO c_raw_tickets VALUES(1,'NBA','SETTLED',2500,'2026-11-23T10:00:00Z','2026-11-24T01:00:00Z');
                    INSERT INTO c_raw_tickets VALUES(1,'NBA','OPEN',600,'2026-11-23T20:00:00Z',NULL);
                    INSERT INTO c_raw_tickets VALUES(1,'NBA','OPEN',100,'2026-11-24T01:00:00Z',NULL);
                    INSERT INTO c_raw_tickets VALUES(1,'NBA','SETTLED',500,'2026-11-22T10:00:00Z','2026-11-23T10:00:00Z');
                """)
            unknown = exposure_summary(db, as_of_utc="2026-12-01T15:32:00Z")
            self.assertEqual(unknown["status"], "UNKNOWN_COVERAGE")
            covered = exposure_summary(db, as_of_utc="2026-11-23T22:00:00Z")
            self.assertEqual((covered["status"], covered["open_count"], covered["risk"]), ("COVERED", 2, 31.0))
            before_later_ticket = exposure_summary(db, as_of_utc="2026-11-23T15:32:00Z")
            self.assertEqual((before_later_ticket["open_count"], before_later_ticket["risk"]), (1, 25.0))
            self.assertEqual(exposure_summary(db, as_of_utc="2026-11-24T03:00:00Z")["status"],
                             "UNKNOWN_COVERAGE")
            with closing(sqlite3.connect(db)) as c, c:
                c.execute("INSERT INTO c_raw_tickets VALUES(1,'NBA','SETTLED',900,NULL,'2026-11-24T01:00:00Z')")
            self.assertEqual(exposure_summary(db, as_of_utc="2026-11-23T22:00:00Z")["status"],
                             "UNKNOWN_TICKET_TIME")



class DunksComparison(unittest.TestCase):
    def setUp(self):
        from gambling.pipeline.nba_fullmarket import apply_dunks_probabilities
        self.apply = apply_dunks_probabilities
        self.rec = dict(event_id="event1", market="Spread", side="Away", line=4,
                        captured_utc="2026-11-29T17:00:00Z", tip_utc="2026-11-29T21:00:00Z",
                        p_win=.55, p_push=.05, p_loss=.40, source_ref="synthetic-test",
                        probability_method="synthetic-test")
        self.row = {"Event ID":"event1", "Market":"Spread", "Side":"Away", "Line":4,
                    "Quote As-Of UTC":"2026-11-29T18:00:00Z", "American Odds":-110,
                    "Dunks & Threes EV":None, "Dunks & Threes Status":"UNAVAILABLE"}

    def test_integer_push_and_duplicate_model_rows(self):
        rows = [dict(self.row), dict(self.row)]
        self.assertEqual(self.apply(rows,[self.rec]),2)
        for row in rows:
            self.assertAlmostEqual(row["Dunks & Threes EV"],.10)
            self.assertIn("SUPPLIED_UNCERTIFIED",row["Dunks & Threes Status"])

    def test_half_point_negative_ev(self):
        row = dict(self.row, Line=4.5)
        rec = dict(self.rec,line=4.5,p_win=.48,p_push=0,p_loss=.52)
        self.assertEqual(self.apply([row],[rec]),1)
        self.assertAlmostEqual(row["Dunks & Threes EV"],.48*100/110-.52)

    def test_missing_wrong_contract_and_future_capture(self):
        for rec in (dict(self.rec,event_id="other"),dict(self.rec,line=5),
                    dict(self.rec,side="Home"),dict(self.rec,market="Total"),
                    dict(self.rec,captured_utc="2026-11-29T18:01:00Z")):
            row = dict(self.row)
            self.assertEqual(self.apply([row],[rec]),0)
            self.assertIsNone(row["Dunks & Threes EV"])
        row = dict(self.row, **{"Quote As-Of UTC":"2026-11-29T21:00:00Z"})
        self.assertEqual(self.apply([row],[self.rec]),0)

    def test_latest_eligible_capture(self):
        row = dict(self.row)
        later = dict(self.rec,captured_utc="2026-11-29T17:59:00Z",p_win=.50,p_loss=.45)
        self.assertEqual(self.apply([row],[later,self.rec]),1)
        self.assertAlmostEqual(row["Dunks & Threes EV"],.50*100/110-.45)

    def test_reject_invalid_evidence(self):
        for rec in (dict(self.rec,p_win=.7),dict(self.rec,p_win=float("nan")),
                    dict(self.rec,line=4.5),dict(self.rec,market="Moneyline",line=None),
                    dict(self.rec,captured_utc="2026-11-29T21:00:00Z"),
                    dict(self.rec,captured_utc="2026-11-29T17:00:00"),
                    dict(self.rec,source_ref=""),dict(self.rec,probability_method="")):
            with self.subTest(rec=rec), self.assertRaises(ValueError):
                self.apply([dict(self.row)],[rec])
        with self.assertRaises(ValueError):
            self.apply([dict(self.row)],[self.rec,dict(self.rec,p_win=.50,p_loss=.45)])



class HoopsComparison(unittest.TestCase):
    def test_shared_probability_contract_and_ev(self):
        from gambling.pipeline.nba_fullmarket import apply_hoops_probabilities
        row = {"Event ID":"event1", "Market":"Spread", "Side":"Away", "Line":4,
               "Quote As-Of UTC":"2026-11-29T18:00:00Z", "American Odds":-110,
               "Hoops EV":None, "Hoops Status":"UNAVAILABLE"}
        rec = dict(event_id="event1", market="Spread", side="Away", line=4,
                   captured_utc="2026-11-29T17:00:00Z", tip_utc="2026-11-29T21:00:00Z",
                   p_win=.55, p_push=.05, p_loss=.40, source_ref="synthetic-hoops-test",
                   probability_method="synthetic-hoops-test")
        self.assertEqual(apply_hoops_probabilities([row],[rec]),1)
        self.assertAlmostEqual(row["Hoops EV"],.10)
        self.assertIn("SUPPLIED_UNCERTIFIED",row["Hoops Status"])

    def test_reject_invalid_or_future_hoops_evidence(self):
        from gambling.pipeline.nba_fullmarket import apply_hoops_probabilities
        row = {"Event ID":"event1", "Market":"Spread", "Side":"Away", "Line":4,
               "Quote As-Of UTC":"2026-11-29T18:00:00Z", "American Odds":-110,
               "Hoops EV":None, "Hoops Status":"UNAVAILABLE"}
        rec = dict(event_id="event1", market="Spread", side="Away", line=4,
                   captured_utc="2026-11-29T18:01:00Z", tip_utc="2026-11-29T21:00:00Z",
                   p_win=.55, p_push=.05, p_loss=.40, source_ref="synthetic",
                   probability_method="synthetic")
        self.assertEqual(apply_hoops_probabilities([row],[rec]),0)
        with self.assertRaises(ValueError):
            apply_hoops_probabilities([row],[dict(rec,p_win=.8)])


if __name__ == "__main__":
    unittest.main()
