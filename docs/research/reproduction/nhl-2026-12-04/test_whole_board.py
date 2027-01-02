import unittest
from fractions import Fraction

import capture_range as cr
import whole_board as w
import whole_board_assets as a


def quote(t="01",p="EVEN",opp="-110",line="6",ident=None):
    return dict(game_id="1",date="2024-10-12",season="2024-25",role="holdout_2025",away="A",home="B",
        market="OU",side="O",other="U",event_id="2",market_id="3",outcome_id="4",other_outcome_id="5",
        price_id=ident or t,other_price_id=ident or t,american=p,other_american=opp,handicap=line,
        other_handicap=line,capture_utc="202410"+t+"150000",response_sha256="response"+t)


class BoardTests(unittest.TestCase):
    def test_sides(self):
        self.assertEqual(w.fair(quote(p="-110")),Fraction(1,2))
        self.assertEqual(w.fair(quote()),Fraction(21,43))
        self.assertEqual(w.fair(quote()),w.fair(quote(p="+100")))
        self.assertLess(w.pair(quote(p="-120"),quote("02"))["change_pp"],0)

    def test_different_line(self):
        v = w.pair(quote(),quote("02",line="6.5"))
        self.assertIsNone(v["change_pp"])
        self.assertEqual(v["term_comparison"],"LINE_CHANGED")
        with self.assertRaises(AssertionError):
            w.terms(dict(quote(),other_handicap="6.5"))
        with self.assertRaises(AssertionError):
            w.terms(dict(quote(),market="PL",side="H",other="A"))

    def test_identity_and_time(self):
        with self.assertRaises(AssertionError):
            w.pair(quote("03"),quote("02"))
        with self.assertRaises(AssertionError):
            w.pair(quote(),dict(quote("02"),home="C"))
        with self.assertRaises(AssertionError):
            w.pair(quote(),quote("02",p="-115",ident="01"))
        self.assertEqual(w.pair(quote(),quote("02"))["price_changed"],1)

    def test_reversal(self):
        v = w.trajectory([quote("03"),quote(),quote("02",p="-115")])
        self.assertEqual(v["absolute_pp"],0)
        self.assertGreater(v["range_pp"],0)
        self.assertEqual((v["wider_than_endpoints"],v["terms_reverted"]),(1,1))
        v = w.trajectory([quote("03"),quote(),quote("02",line="6.5")])
        self.assertEqual((v["range_pp"],v["line_reverted"]),(0,1))
        with self.assertRaises(AssertionError):
            w.trajectory([quote(),quote()])

    def test_calendar(self):
        rows = [quote(),dict(quote("02"),game_id="2",date="2024-10-18",response_sha256="response01"),
                dict(quote("02"),game_id="3",date="2024-10-22"),
                dict(quote("03"),game_id="4",date="2024-11-01")]
        labels = w.link(rows[::-1])
        self.assertEqual(len(set(labels.values())),2)
        self.assertEqual(labels["1"],labels["3"])
        self.assertNotEqual(labels["3"],labels["4"])

    def test_degenerate_summary(self):
        v = w.trajectory([quote(),quote("02",line="6.5")])
        agg = w.summary([dict(v,block="a")])
        self.assertEqual(agg["comparable"],0)
        self.assertIsNone(agg["abs_pp"])
        self.assertIsNone(agg["mean_range_pp"])


class SensitivityTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(game_id=i,date=d,response=t,capture=t)
                     for d,ids,stamps in [("a",[1,2],["01","03"]),("b",[3],["02","03"])]
                     for i in ids for t in stamps]

    def test_one_per_date(self):
        scenarios = list(cr.choices(self.rows))
        self.assertEqual(len(scenarios),4)
        self.assertEqual(sum(k["ordered"] for k,_ in scenarios),3)
        self.assertEqual([k["earliest"] for k,_ in scenarios],[1,0,0,0])
        self.assertEqual([k["latest"] for k,_ in scenarios],[0,0,0,1])
        for _,rows in scenarios:
            self.assertEqual(len(rows),3)
            self.assertEqual(rows[0]["response"],rows[1]["response"])

    def test_reject_partial_or_duplicate(self):
        for rows in [self.rows[1:],self.rows+[self.rows[0]],self.rows+[dict(self.rows[0],date="c")],
                     self.rows+[dict(self.rows[0],response="x")]]:
            with self.assertRaises(ValueError):
                list(cr.choices(rows))

    def test_price_only(self):
        orig = {1:dict(game_id=1,line=6,market=.5)}
        moved = dict(game_id=1,line=6.5,market=.55)
        same = dict(game_id=1,line=6,market=.55)
        self.assertEqual(cr.fixed_lines([moved],orig),[orig[1]])
        self.assertEqual(cr.fixed_lines([same],orig),[same])

    def test_push_recomputed(self):
        q = dict(quote(),forecast_issuance="UNVERIFIED",replay="BLOCKED",cutoff_utc="2024-10-12T19:00:00Z")
        when = w.s.utc("20240601000000")
        rec = dict(game_id=1,date=q["date"],role=q["role"],issuance="UNVERIFIED",total=6,
                   line=6.5,cutoff=when.isoformat(),capture="20241010150000",seconds=10)
        dist = [.1]*10
        r = cr.reprice(q,rec,(when,dist,dist,6,None))
        self.assertEqual(r["outcome"],"push")
        self.assertAlmostEqual(r["ratio_push"],.1)
        with self.assertRaises(AssertionError):
            cr.reprice(dict(q,capture_utc="20240510120000"),rec,(when,dist,dist,6,None))


class AssetTests(unittest.TestCase):
    def test_marker_without_data(self):
        row = a.inspect(b'function read(eventId){return eventId.priceId;}')
        self.assertIn("priceid",row["terms"])
        self.assertFalse(row["id_value"])

    def test_payload(self):
        row = a.inspect(b'{"displayGroups":[{"marketId":"1234","american":"-110","capturedAt":"2024-01-01"}]}')
        self.assertEqual(row["kind"],"dict")
        self.assertTrue(all(row[k] for k in ("id_value","group_value","odds_value","time_value")))
        self.assertTrue(a.inspect('{"american":"EVEN"}'.encode("utf16"))["odds_value"])
        self.assertTrue(a.inspect(b'{&quot;priceId&quot;:123456}')["id_value"])

    def test_manifest_order_and_mutation(self):
        rows = [dict(path_hash="xyz",**a.inspect(b"empty")),dict(path_hash="abc",**a.inspect(b'{"priceId":12345}'))]
        self.assertEqual(a.stats(rows),a.stats(rows[::-1]))
        s = a.stats(rows)
        self.assertEqual(s["json_count"],1)
        self.assertEqual(s["id_value"],1)
        rows[1]["folder"] = "other"
        self.assertNotEqual(s["manifest_sha256"],a.stats(rows)["manifest_sha256"])


class Mentions(unittest.TestCase):
    def test_original_message_separation(self):
        rows = w.records(w.local(w.HERE/"october_version_mentions.csv",
            "e81839f2259fbb1104e9bc6725e661459fc41bbc4e723dafe6331b01ee273dc0"))
        self.assertEqual(len(rows),10)
        self.assertEqual(len({r["message_id"] for r in rows}),6)
        self.assertEqual(len({r["literal_identifier"] for r in rows}),9)
        self.assertTrue(all(r["evidence"]=="CHAT_MENTION_ONLY" and r["replay"]=="BLOCKED" for r in rows))
        by_name = {r["literal_identifier"]:r for r in rows}
        early = by_name["NHL_OU_OVER_W8PLUS_v0.1"]
        later = by_name["OU_LATE_OVER_CONSENSUS_v0.1"]
        self.assertLess(early["completed_utc"],later["completed_utc"])
        self.assertNotEqual(early["utf8_text_sha256"],later["utf8_text_sha256"])
        self.assertEqual(later["utf8_text_sha256"],"a5b93bb7b8675f945d2a25a3853bf6bbb5e1d418081bf29b83366bb147b7edfb")
