"""Independent checks for matched ML controls and archived URL coverage."""
from collections import Counter,defaultdict
from datetime import date,timedelta
import unittest

import numpy as np
from scipy.stats import t

import archived_event_scope as archive
import day0_market_control as m
from day0_forward import records

PINS = {
    "history":"15e24de472534b70d71c1dc31d4983d9ce6d39bd25703b2bbcb0d65f58b86efd",
    "checks":"d62ae8343818b8c46ef12dbc3c3c726eb0432cf739d701fa3c808dc04fc9dc96",
    "games":"e6da3a686a469b6dc5090ee75d7e66ac0a1ce3ea87c3e597ce2d84f3fc6bcd56",
    "metrics":"ce2e6a3c68a110fff7e0641b303ca23cb886469640ae9c19cfbd38075076178b",
    "contrasts":"9edfabd37d59c076f7ddbe8c8eab9b27010f4d5475c52d04cfb2943d5ef54d92",
    "decomposition":"9586a901b76c37405e9d70269af2665489e06a3f0c06b7737de7d55db2a557e8",
    "weeks":"384c96e1a9ae973bab5a9af2799496c5831fa8687311c752aad2b58bf0e34ffe",
}


def read(name):
    return records(m.local(m.HERE/("day0_market_control_"+name+".csv"),PINS[name]))


class MarketControls(unittest.TestCase):
    def test_projected_inputs(self):
        sample = dict(game_id="one",day="2024-01-01",week="2024-01-01",season=2024,
                      role="development",market=.44,y=1,normalized=.87,original=.65)
        r, = m.market_only([sample])
        self.assertEqual(r["normalized"],.44)
        self.assertNotIn("original",r)
        self.assertEqual([r],m.market_only([sample|{"normalized":.2,"original":0}]))
        self.assertNotEqual([r],m.market_only([sample|{"market":.5}]))

    def test_leakage(self):
        checks = read("checks")
        self.assertEqual(len(checks),2)
        self.assertEqual(sum(int(c["unchanged_after_model_change"]) for c in checks),2622)
        for c in checks:
            day = date.fromisoformat(c["game_day"])
            self.assertGreater(date.fromisoformat(c["first_affected"])-day,timedelta(days=7))
            self.assertLessEqual(date.fromisoformat(c["last_unchanged"])-day,timedelta(days=7))

    def test_id_sets(self):
        original = records(m.local(m.HERE/"day0_pair_games.csv",m.season.PINS["games"]))
        for r in read("history"):
            prior = [x["game_id"] for x in original if x["season"]==r["prior_season"]]
            cutoff = date.fromisoformat(r["week"])-timedelta(days=7)
            extra = [x["game_id"] for x in original if x["season"]==r["season"] and x["day"]<cutoff.isoformat()]
            self.assertEqual(m.fingerprint(prior),r["ids_A"])
            self.assertEqual(m.fingerprint(prior+extra),r["ids_B"])
            self.assertEqual(len(extra),int(r["current_games"]))
            self.assertLess(max(float(r[k]) for k in ("residual_MA","residual_MB")),1e-8)

    def test_decomposition(self):
        scores = read("metrics")
        for part in read("decomposition"):
            losses = {r["method"]:float(r["log_loss"]) for r in scores if r["period"]==part["period"]}
            name = part["method"]
            self.assertAlmostEqual(float(part["total"]),losses[name]-losses["market"],places=8)
            self.assertAlmostEqual(float(part["day0_vs_matched"]),losses[name]-losses["M-"+name],places=8)
            self.assertAlmostEqual(float(part["total"]),float(part["day0_vs_matched"])+
                                   float(part["control_vs_market"]),places=10)

    def test_paired(self):
        games,omitted = read("games"),read("weeks")
        self.assertEqual(len({r["game_id"] for r in games}),len(games))
        self.assertEqual(len(games),2622)
        estimates = []
        for c in read("contrasts"):
            a,b = c["first"],c["second"]
            group = defaultdict(list)
            for g in games:
                group[g["week"]].append(float(g[a+"_loss"])-float(g[b+"_loss"]))
            self.assertEqual(len(group),56)
            totals = np.array([sum(x) for x in group.values()])
            counts = np.array([len(x) for x in group.values()])
            mean = totals.sum()/counts.sum()
            self.assertAlmostEqual(mean,float(c["difference"]),places=9)
            se = (totals-mean*counts).std(ddof=1)*np.sqrt(56)/counts.sum()
            lo,hi = t.interval(.95,55,loc=mean,scale=se)
            self.assertAlmostEqual(lo,float(c["low"]),places=9)
            self.assertAlmostEqual(hi,float(c["high"]),places=9)
            estimates.append((2*t.cdf(-abs(mean/se),55),float(c["p_holm"])))
            subset = [r for r in omitted if (r["first"],r["second"])==(a,b)]
            self.assertEqual(len(subset),56)
            for r in subset:
                w = group[r["week"]]
                self.assertAlmostEqual((totals.sum()-sum(w))/(2622-len(w)),float(r["omit"]),places=9)
        self.assertEqual(len(estimates),4)
        floor = 0
        for i,(raw,adj) in enumerate(sorted(estimates)):
            floor = max(floor,min(1,raw*(4-i)))
            self.assertAlmostEqual(floor,adj)

    def test_archive_counts(self):
        rows = records(m.local(m.HERE/"archived_event_scope.csv",
            "de2eac1ffcb9098a67ac6ea91089d720d9afdf200991f1e4757bfe93cc93a401"))
        totals = Counter()
        for r in rows:
            totals[r["reason"]]+=int(r["count"])
        self.assertEqual(totals,dict(verified_response=64,other_category=500,live_only=529,
                                     player_props_schedule=180,navigation_or_stream=5,other_hockey=7))
        dates = sorted(set((r["start"],r["end"]) for r in rows))
        self.assertEqual((dates[0][0],dates[-1][1]),("20200701","20250630"))
        for (_,last),(first,_) in zip(dates,dates[1:]):
            self.assertEqual(date.fromisoformat(last)+timedelta(days=1),date.fromisoformat(first))

    def test_unexpected_archive_routes(self):
        prefix = "https://www.bovada.lv/services/sports/event/coupon/events/A/description/"
        for path in ("hockey/nhl","hockey/foo","football?selectedPaths=23142","%68ockey/%6ehl"):
            with self.assertRaises(AssertionError):
                archive.classify(prefix+path)
        self.assertEqual(archive.classify(prefix+"hockey/nhl?liveOnly=true")[0],"live_only")
