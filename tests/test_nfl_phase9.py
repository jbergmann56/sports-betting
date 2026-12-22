"""Original-quote pairing and missing data boundaries, using synthetic forecasts."""
import csv
import json
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
import unittest

try:
    import pandas as pd
except ImportError:
    pd = None


class Audit(unittest.TestCase):
    def test_report(self):
        r = json.loads((Path(__file__).resolve().parents[1]/"docs/research/nfl/2026-12-19-phase9.json").read_text())
        self.assertFalse(r["authority_change"])
        self.assertEqual(r["prospective_admitted"],0)
        self.assertEqual(len(r["sources"]),18)
        self.assertEqual(len(r["registry"]),4)
        self.assertEqual(len(r["pairs"]),6)
        self.assertEqual(sum(x["left"]["n"] for x in r["pairs"].values()),18)
        self.assertEqual(sum(x["overall"]["n"] for x in r["releases"].values()),53)
        self.assertEqual(sum(x["overall"]["pending"] for x in r["releases"].values()),25)
        self.assertEqual(r["counts"]["all_rows"],sum(r["counts"][k] for k in ("manual","numerical","no_original")))
        current = r["pairs"]["NFL_REV2_CAL_SLATE_20261208 vs NFL_W8_FULL_SLOPE_SLATE_20261208"]
        self.assertEqual(current["snapshots"],0)
        self.assertIsNone(current["left"]["p"]["brier"])


@unittest.skipIf(pd is None,"requires pandas")
class Pairing(unittest.TestCase):
    def setUp(self):
        from scripts.research import nfl_phase9 as m
        self.m = m
        self.a = dict(release=list(m.ROLES)[0],time="2026-12-19T10:00:00Z",game="g",event="e",
                      market="Spread",side="Away",line="3",price="-105",quote="q",snapshot="s",
                      run="r",basis="CONDITIONAL_DECISIVE",start="2026-12-19T22:00:00Z",
                      p=.52,market_p=.5,tier="A")
        self.b = dict(self.a,release=list(m.ROLES)[1],p=.51)

    def test_no_cross_contract_or_basis(self):
        for key in ("game","event","market","side","line","quote","price","snapshot","run","basis","start","time"):
            b = dict(self.b)
            b[key] = "2026-12-19T10:00:01Z" if key=="time" else "changed"
            self.assertEqual(self.m.freeze([self.a,b])["pairs"],[],key)

    def test_earliest_common_selection(self):
        early = dict(self.a,time="2026-12-19T09:00:00Z",run="first")
        later = [dict(x,time="2026-12-19T11:00:00Z",run="last",price="-110") for x in (self.a,self.b)]
        x = self.m.freeze(later+[self.b,self.a,early])
        self.assertEqual(x["first"][0],early)
        self.assertEqual(x["pairs"],[[self.a,self.b]])
        self.assertEqual(sum(x["repeated"].values()),2)
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.m.freeze([self.a,self.a])

    def test_refund_and_unresolved(self):
        d = self.m.describe([self.a,dict(self.a,game="pending")], {"g":SimpleNamespace(result=3,total=41)})
        self.assertEqual((d["pending"],d["refunds"],d["decisive"]),(1,1,0))
        self.assertIsNone(d["p"]["log_loss"])

    def test_identity_and_disagreement(self):
        outcome = {"g":SimpleNamespace(result=2,total=40)}
        r = self.m.compare(self.m.freeze([self.a,self.b]),outcome)
        pair = next(iter(r["pairs"].values()))
        self.assertAlmostEqual(pair["left"]["p"]["brier"],.48**2)
        self.assertAlmostEqual(pair["right"]["p"]["brier"],.49**2)
        self.assertEqual(pair["equal"],0)

    def test_no_complement_or_authority_upgrade(self):
        r = dict(model_release_id=self.b["release"],release_role="CHALLENGER",
                 release_scoring_authority="FALSE",release_wager_authorized="FALSE",
                 p_win="",p_win_given_decisive="",derived_p_win=".52")
        self.assertIsNone(self.m.original(r,{},{},""))
        with self.assertRaisesRegex(ValueError,"authority"):
            self.m.original(dict(r,release_wager_authorized="TRUE"),{},{},"")


@unittest.skipIf(pd is None, "requires pandas")
class BookEvidence(unittest.TestCase):
    def setUp(self):
        from scripts.research import nfl_phase9 as m
        self.m = m
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cap = Path(tmp.name)/"quotes.csv"
        self.body = self.cap.with_name("1.body")
        self.meta = self.cap.with_name("1.meta.json")
        self.quote = dict(source_attempt_id="a", event_id="e", market_id="m", outcome_id="o",
                          price_id="p", market="Spread", side="Away", selection="Seattle",
                          line="3.0", odds_american="-105", odds_decimal="1.95",
                          quote_status="OFFERED_PREGAME", start_utc="2027-01-01T00:00:00+00:00")
        with self.cap.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.quote)
            writer.writeheader()
            writer.writerow(self.quote)
        price = dict(id="p", american="-105", handicap="3", decimal="1.95")
        outcome = dict(id="o", type="A", description="Seattle", status="O", price=price)
        market = dict(id="m", key="2W-HCAP", status="O", period=dict(main=True), outcomes=[outcome])
        event = dict(id="e", startTime=1798761600000, displayGroups=[dict(markets=[market])])
        self.body.write_bytes(json.dumps([dict(events=[event])]).encode())
        self.receipt = dict(attempt_id="a", body_file=self.body.name, body_sha256=m.digest(self.body),
                            url="https://example.org/feed", outcome="OK", cdn_age_seconds=30,
                            snapshot_as_of_utc="2026-12-19T13:00:00Z", received_utc="2026-12-19T13:00:30Z")
        self.meta.write_bytes(m.encode(self.receipt))
        pin = m.fingerprint({"run": {"a": [m.digest(self.meta), m.digest(self.body)]}})
        with patch.object(m, "BOOK_EVIDENCE", pin):
            self.check_capture()
        self.pin = pin

    def check_capture(self):
        _, _, evidence = self.m.bookmaker_inputs(self.cap)
        self.m.verify_evidence({"run": evidence})

    def test_repointed_response_with_matching_checksum(self):
        self.meta.write_bytes(self.m.encode(dict(self.receipt, body_file=self.cap.name,
                                                 body_sha256=self.m.digest(self.cap))))
        with self.assertRaisesRegex(ValueError, "raw response path"):
            self.m.bookmaker_inputs(self.cap)

    def test_metadata_and_rehashed_body_drift(self):
        with patch.object(self.m, "BOOK_EVIDENCE", self.pin):
            for key, value in (("url", "https://example.org/other"), ("cdn_age_seconds", 31),
                               ("received_utc", "2026-12-19T13:00:31Z")):
                self.meta.write_bytes(self.m.encode({**self.receipt, key: value}))
                with self.subTest(key=key), self.assertRaisesRegex(ValueError, "evidence changed"):
                    self.check_capture()
            self.body.write_bytes(self.body.read_bytes() + b" ")
            self.meta.write_bytes(self.m.encode(dict(self.receipt, body_sha256=self.m.digest(self.body))))
            with self.assertRaisesRegex(ValueError, "evidence changed"):
                self.check_capture()

    def test_offer_mismatch_independent_of_pin(self):
        for key in self.quote.keys() - {"source_attempt_id"}:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "raw offer mismatch"):
                self.m.verify_offers(self.body.read_bytes(), self.receipt, [{**self.quote, key: "other"}])
