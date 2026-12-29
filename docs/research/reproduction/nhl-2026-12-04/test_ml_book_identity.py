"""Source identity checks. A numeric match never supplies a missing receipt."""
from collections import Counter,defaultdict
import unittest

import ml_book_identity as model
import nov12_delivery_identity as nov


def rows(name):
    return model.records((model.HERE/(name+".csv")).read_bytes())


class TestBookIdentity(unittest.TestCase):
    def test_ordered_sides(self):
        q = dict(american="EVEN",other_american="-115")
        e = dict(ml_home_open="100.0",ml_away_open="-115",ml_home_latest="-115",ml_away_latest="100")
        self.assertTrue(model.match(q,e,"open"))
        self.assertFalse(model.match(q,e,"latest"))
        self.assertFalse(model.match(dict(q,other_american="-114"),e,"open"))

    def test_source_observation_keys(self):
        def key(r):
            return r["game_id"],r["capture_utc"],r["response_sha256"]
        caps = rows("ml_book_identity_captures")
        self.assertEqual(len(caps),264)
        q = {key(r):r for r in rows("edition_market_pairs") if r["market"]=="ML"}
        self.assertEqual(set(q),{key(r) for r in caps})
        groups = defaultdict(list)
        for r in rows("ml_book_identity_equal"):
            self.assertIn(key(r),q)
            self.assertIn(r["book"],model.BOOKS)
            groups[key(r)].append(r)
        self.assertEqual(len(groups),70)
        for c in caps:
            k = key(c)
            for f in ("event_id","market_id","price_id","other_price_id","date","role"):
                self.assertEqual(c[f],q[k][f])
            self.assertEqual(len({r["book"] for r in groups[k]}),int(c["distinct_books"]))
            self.assertEqual(c["same_receipt_verified"],"0")
            self.assertEqual((c["issuance"],c["replay"]),("UNVERIFIED","BLOCKED"))
            if c["available_books"]=="0":
                self.assertEqual((c["game_id"],c["chosen_pair"]),("2023020691",""))
            else:
                self.assertEqual(int(c["chosen_pair"]),sum(r["observation"]==c["chosen_id"] and
                                  r["stage"]==c["chosen_stage"] for r in groups[k]))
        self.assertEqual(model.table(model.summarize([{**r,**{k:int(r[k]) if r[k] else None for k in
            ("available_books","distinct_books","chosen_pair","open_pairs","latest_pairs","same_receipt_verified")}}
            for r in caps])),(model.HERE/"ml_book_identity_summary.csv").read_text(encoding="utf8"))

    def test_multiple_sources(self):
        matches = rows("ml_book_identity_equal")
        self.assertEqual(Counter(r["book"] for r in matches if r["chosen"]=="1"),
                         dict(betmgm=7,draftkings=2,bet365=1))
        one = [r for r in matches if r["game_id"]=="2023020597"]
        self.assertEqual(len(one),5)
        self.assertEqual(len({r["book"] for r in one}),4)
        self.assertEqual(sum(int(r["chosen"]) for r in one),1)

    def test_fixture_has_no_v15_pair(self):
        quotes,expected = nov.fixture_rows()
        ledger = rows("nov12_delivery_identity")
        self.assertEqual(len({r["quote_id"] for r in ledger}),66)
        self.assertEqual(len({r["price_id"] for r in ledger}),66)
        self.assertEqual({nov.key(r) for r in ledger},set(quotes))
        self.assertEqual(sum(r["market"]=="Total" for r in ledger),22)
        for r in ledger:
            k = nov.key(r)
            self.assertLess(nov.dt(r["as_of"]),nov.dt(r["received_utc"]))
            self.assertLess(nov.dt(r["received_utc"]),nov.dt(r["start_utc"]))
            self.assertEqual(r["enrollment"],"BLOCKED")
            self.assertEqual(r["response_sha256"],nov.BODY)
            self.assertEqual(r["price_id"],quotes[k]["price_id"])
            self.assertEqual(bool(expected[k+("CHALLENGER",)]["model_p"]),r["market"]=="Moneyline")
            self.assertEqual(r["challenger_populated"],str(int(r["market"]=="Moneyline")))

    def test_receipt_cutoffs_ids_and_even(self):
        q = dict(event_id="1",market="Total",side="Over",description="game",physical_game="1",
                 live="0",selection="Over",start_utc="2026-11-12T17:00:00+00:00",source_attempt_id=nov.ATTEMPT,
                 source_variant="original",snapshot_as_of_utc="2026-11-12T13:41:00+00:00",cdn_age_seconds="7",
                 quote_status="OFFERED_PREGAME",market_id="2",outcome_id="3",price_id="4",odds_american="100",line="6")
        meta = dict(attempt_id=nov.ATTEMPT,variant="original",snapshot_as_of_utc=q["snapshot_as_of_utc"],
                    received_utc="2026-11-12T13:41:09+00:00",cdn_age_seconds=7)
        record = dict(q,batch_id=nov.RUN,period="Game",quote_captured_utc=q["snapshot_as_of_utc"],attempt_id=nov.ATTEMPT,
                      received_utc=meta["received_utc"],source_sha256=nov.BOARD)
        raw = (dict(id="1",startTime=1794502800000,description="game"),dict(id="2",key="2W-OU"),
               dict(id="3",type="O",description="Over",price=dict(id="4",american="EVEN",handicap="6.0")))
        nov.confirm(q,record,raw,meta)
        for change in (dict(price_id="9"),dict(odds_american="-100"),dict(line="6.5"),dict(period="First")):
            with self.assertRaises(AssertionError):
                nov.confirm(q,dict(record,**change),raw,meta)
        with self.assertRaises(AssertionError):
            nov.confirm(q,dict(record,received_utc=q["start_utc"]),raw,dict(meta,received_utc=q["start_utc"]))
        with self.assertRaises(AssertionError):
            nov.unique([q,q])
