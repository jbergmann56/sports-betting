"""Regression checks using only public audit outputs and synthetic inputs."""
from collections import Counter, defaultdict
import unittest

import nov19_recovery as audit


def rows(k):
    return audit.records((audit.src.HERE/("nov19_"+k+".csv")).read_bytes())


class Nov19Evidence(unittest.TestCase):
    def test_clocks_and_identity(self):
        q = rows("changes")
        self.assertEqual(len(q), 72)
        for field, n in (("event_id",12),("market_id",36),("outcome_id",72),("price_id",72)):
            self.assertEqual(len({r[field] for r in q}), n)
        groups = defaultdict(set)
        for r in q:
            self.assertEqual((r["received_at"],r["enrollment"],r["provenance"]), ("","BLOCKED","DERIVED_ONLY"))
            groups[r["event_id"],r["market"],r["market_id"]].add(r["side"])
        self.assertEqual(len(groups),36)
        self.assertTrue(all(v == {"away","home"} for v in groups.values()))

    def test_changed_lines_and_prices(self):
        changed, lines = Counter(), Counter()
        for r in rows("changes"):
            price = r["api_odds"] != r["web_odds"]
            line = audit.num(r["api_line"]) != audit.num(r["web_line"])
            self.assertEqual((int(r["price_changed"]),int(r["line_changed"])), (price,line))
            if price:
                changed[r["market"]] += 1
            if line:
                lines[r["game"],r["market"]] += 1
        self.assertEqual(changed, {"ML":12, "PL":14, "OU":6})
        self.assertEqual(lines, {("PHI-OTT","OU"):2, ("NYI-WPG","PL"):2, ("STL-PIT","PL"):2})

    def test_morning_and_afternoon_are_separate(self):
        earlier = audit.records((audit.src.HERE/"nov22_morning.csv").read_bytes())
        failures = rows("parity")
        self.assertEqual(len(failures),3)
        for r in failures:
            am, pm = [s for s in earlier if s["game"] == r["game"]]
            pair = tuple(float(r["original_"+s]) for s in ("over","under"))
            self.assertEqual(pair,(int(pm["over"]),int(pm["under"])))
            self.assertNotEqual(pair,(int(am["over"]),int(am["under"])))
            self.assertAlmostEqual(float(r["original_replay"]),float(r["reproduced"]),places=12)
            self.assertAlmostEqual(float(r["morning"]),float(r["displayed"]),places=4)
            self.assertGreater(abs(float(r["difference_pp"])),0.19)

    def test_later_replay_cannot_fill_original(self):
        x = rows("features")
        self.assertEqual({r["event_id"] for r in x},{r["event_id"] for r in rows("changes")})
        self.assertEqual(Counter(float(r["line"]) for r in x),{6.5:5,6:6,5.5:1})
        for r in x:
            self.assertLess(max(float(r[k]) for k in ("feature_error","v15_error")),1e-12)
            self.assertEqual((r["original_v15"],r["v15_status"],r["enrollment"]),("UNSCORED","REPLAY_ONLY","BLOCKED"))
        self.assertEqual([sum(int(r[k+"_over_positive"]) for r in x) for k in ("day0","week8","v15")],[6,12,2])

    def test_future_scores_cannot_enter_vector(self):
        past = {("2026-11-%02d"%i,"A","B"):(2,3,"REG") for i in range(1,19)}
        def vector():
            return audit.src.vector(past,audit.DATE,"A","B",{"A":0,"B":0},6.5,(-110,-110))
        expected = vector()
        past[(audit.DATE,"A","B")] = (40,50,"REG")
        past[("2026-11-20","A","B")] = (65,75,"REG")
        self.assertEqual(vector(),expected)
        past[("2026-11-18","A","B")] = (5,0,"REG")
        self.assertNotEqual(vector(),expected)
