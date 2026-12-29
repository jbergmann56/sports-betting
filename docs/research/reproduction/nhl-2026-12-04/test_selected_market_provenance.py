"""Historical evidence gates must fail closed for missing or changed quote identity."""
from collections import Counter
import unittest

from selected_market_provenance import HERE, assemble, read, receipt_index, records


class SelectedProvenance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sides = read("selected_game_boards")
        cls.ledger = assemble(cls.sides)

    def test_reproduction(self):
        rows = records((HERE/"selected_market_provenance.csv").read_bytes())
        self.assertEqual([{k:str(v) for k,v in r.items()} for r in self.ledger],rows)
        self.assertEqual(len(rows),654)
        self.assertEqual(len({r["response_sha256"] for r in rows}),35)
        self.assertEqual(Counter(r["market"] for r in rows),dict(ML=218,PL=218,OU=218))
        sides = {(r["game_id"],r["market_id"],r["side"]):r for r in self.sides}
        for row in rows:
            for side,pre in (("side",""),("other","other_")):
                quote = sides.pop((row["game_id"],row["market_id"],row[side]))
                for field in ("price_id","outcome_id","american","handicap"):
                    self.assertEqual(row[pre+field],quote[field])
                self.assertEqual(row["event_id"],quote["book_event_id"])
                self.assertEqual(row["response_sha256"],quote["response_sha256"])
                self.assertEqual(row["capture_utc"],quote["capture_utc"])
                self.assertLess(row["request_utc"],row["retrieved_utc"])
            self.assertEqual((row["forecast_issuance"],row["registry_v01"],row["replay"]),
                             ("UNVERIFIED","MISSING","BLOCKED"))
        self.assertFalse(sides)

    def test_nonadditivity(self):
        for name,n in (("contract_match",436),("common_candidate",343),
                       ("structural_candidate",357),("price_candidate",4)):
            self.assertEqual(sum(r[name] for r in self.ledger),n)
        self.assertEqual({r["game_id"] for r in self.ledger if r["price_candidate"] and r["structural_candidate"]},
                         {"2024020020"})
        self.assertEqual(len({r["game_id"] for r in self.ledger if r["structural_candidate"]}),189)
        self.assertEqual({r["market"] for r in self.ledger if r["structural_candidate"]!=r["common_candidate"]},{"OU"})

    def test_mismatched_evidence(self):
        good = next(a for a in read("historical_complete_slate_archive_receipts") if a["status"]=="VERIFIED")
        self.assertFalse(receipt_index([dict(good,status="FAILED")]))
        for field in ("received_sha256","replay_url","http_status","curl_exit"):
            with self.assertRaises(AssertionError):
                receipt_index([dict(good,**{field:"wrong"})])
        with self.assertRaises(AssertionError):
            assemble(self.sides[:-1])
        with self.assertRaises(AssertionError):
            assemble([dict(self.sides[0],book_event_id="wrong"),*self.sides[1:]])
