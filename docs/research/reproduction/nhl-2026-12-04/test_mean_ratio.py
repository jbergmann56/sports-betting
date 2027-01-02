from collections import Counter
from datetime import datetime
import unittest

import numpy as np

import early_boards as e
import mean_ratio as m
from count_forward import HERE, local, records


class HistoricalBoards(unittest.TestCase):
    def test_incomplete_pair(self):
        self.assertEqual(e.number("EVEN"),100)
        r = dict(source_total=5.5,source_over_price=100,source_under_price=None)
        check = e.compare("OU",r,5.5,"EVEN","-120")
        self.assertEqual(check["comparison"],"INCOMPLETE")
        self.assertIsNone(check["original_second"])
        self.assertEqual(e.compare("OU",r,6.5,"EVEN","-120")["comparison"],"DIFFERENT_LINE")

    def test_no_mixed_pairs(self):
        rows = records(local(HERE/"wayback_pre2023_multisport_side_observations.csv",e.SIDES))
        a,b = rows[:2]
        self.assertEqual(e.paired([b,a],"Moneyline")[1],a)
        for changed in ("capture_utc","market_id","book_event_id","game_id","response_sha256","side"):
            with self.assertRaises(ValueError):
                e.paired([a,dict(b,**{changed:"different"})],"Moneyline")

    def test_retrieval(self):
        rows = records(local(HERE/"early_boards_receipts.csv",
            "17fedaa6ca099d5f3318e91f03a1e782c6d595ba82fd111ddb2bd18a5a5494fe"))
        self.assertEqual(len({r["received"] for r in rows}),4)
        self.assertTrue(all(r["archive_sha"] in (r["wire_sha"],r["decoded_sha"]) for r in rows))
        for r in rows:
            self.assertLess(e.stamp(r["capture_utc"]),datetime.fromisoformat(r["requested"]))
            self.assertLess(r["requested"],r["received"])

    def test_preceding_game(self):
        rows = records(local(HERE/"early_boards_timeline.csv",
            "6446e6e1942ce46d154112e002f69f4432c461ce4b35d1c6877947a4ea465212"))
        self.assertEqual(len(rows),20)
        self.assertTrue(all(int(r["lead"])>0 for r in rows))
        self.assertEqual([r["game_id"] for r in rows if r["both_ready"]=="0"],["2021020854"])
        self.assertEqual(sum(r["slate_size"]==r["covered"] and r["before_slate"]=="1" for r in rows),9)

    def test_source_separation(self):
        pairs = records(local(HERE/"early_boards_pairs.csv",
            "3de6861221d75a8a2d5782c7634648ec65b06a1ea52e2a779b9ab9b4d2a7ee8e"))
        self.assertEqual(len({(r["game_id"],r["market"]) for r in pairs}),60)
        self.assertTrue(all(r["replay"]=="BLOCKED" and r["workbook_clock"]=="UNKNOWN" for r in pairs))
        n = Counter(r["game_id"] for r in pairs if r["comparison"]=="EXACT")
        self.assertEqual(n.most_common(1),[("2021030241",3)])
        self.assertEqual(sum(n.values()),15)


class PriorScale(unittest.TestCase):
    def test_prior_season_only(self):
        years = [2021,2022,2022,2023,2024]
        y = [40,4,6,10,20]
        mean = [3,5,7,7,6]
        self.assertAlmostEqual(m.ratio(years,mean,y,2023),10/12)
        self.assertAlmostEqual(m.ratio(years,mean,y,2024),10/7)
        with self.assertRaises(ValueError):
            m.ratio(years,mean,y,2021)
        with self.assertRaises(ValueError):
            m.ratio(years,mean,y[:-1],2024)

    def test_scaled_mean(self):
        fits = records(local(HERE/"mean_ratio_fits.csv",
            "15623bbb2629918b0436e72ca058855f10b81c7a6df3d0ebbc6c67c8de1ce542"))
        rows = records(local(HERE/"mean_ratio_forecasts.csv",
            "89d8a228105e0ff642c24fbd72b81da787551f724094074773366a993e98298d"))
        self.assertEqual(len({r["game_id"] for r in rows}),2798)
        for f in fits:
            self.assertEqual(int(f["training"])+1,int(f["target"]))
            subset = [r for r in rows if r["year"]==f["target"]]
            self.assertLess(f["cutoff"][:10],min(r["date"] for r in subset))
            for r in subset:
                self.assertAlmostEqual(float(r["ratio_mean"]),
                    float(r["offset_mean"])*int(f["actual"])/float(f["prediction"]))

    def test_calculation_and_labels(self):
        rows = records(local(HERE/"mean_ratio_quotes.csv",
            "e0309bd3235b8631bedc0f9dc70a444f9dfd9ac2c388a3228ae5dd253797c757"))
        prior = records(local(HERE/"tie_offset_quotes.csv",m.shape.QUOTE))
        tests = records(local(HERE/"mean_ratio_tests.csv",
            "88762e46d5efae8e5d2106c5c1839da4fb7cb513f3543115c3a3b56cff1c5703"))
        self.assertEqual(len(tests),7)
        self.assertEqual([int(r["blocks"]) for r in tests],[75]*4+[19]*3)
        for a,b in zip(rows,prior,strict=True):
            for k in b:
                if not k.startswith("parent"):
                    self.assertEqual(a[k],b[k])
            self.assertAlmostEqual(float(a["ratio"])*(1-float(a["ratio_push"])),float(a["ratio_over"]))
        self.assertTrue(np.all([float(r["holm"])>=float(r["p_raw"]) for r in tests]))
