from collections import Counter
from datetime import datetime,timezone
import unittest

import complete_lines as c
import earlier_drive_fields as drive
import slate_starts as s
from count_forward import HERE, local, records


class SlateTest(unittest.TestCase):
    def test_deadlines_strict(self):
        stamp = "20231201230000"
        now = s.utc(stamp)
        later = datetime(2023,12,2,tzinfo=timezone.utc)
        slots = {(stamp,"a"):{"x":{"individual":1}}}
        self.assertEqual(s.eligible(slots,{"x"},now,later),[])
        self.assertEqual(s.eligible(slots,{"x"},later,now),[])
        self.assertEqual(s.eligible(slots,{"x"},later,later),[(stamp,"a")])
        slots[stamp,"a"]["x"]["individual"] = 0
        self.assertEqual(s.eligible(slots,{"x"},later,later),[])

    def test_do_not_merge(self):
        end = s.utc("20231201230000")
        a,b = ("20231201190000","a"),("20231201193000","b")
        batches = {a:{"x":{"individual":1}},b:{"y":{"individual":1}}}
        self.assertFalse(s.eligible(batches,{"x","y"},end,end))
        batches[a]["y"] = batches[b]["y"]
        self.assertEqual(s.eligible(batches,{"x","y"},end,end),[a])
        batches[(a[0],"duplicate")] = batches[a]
        with self.assertRaises(ValueError):
            s.eligible(batches,{"x","y"},end,end)

    def test_actual_starts(self):
        rows = records(local(HERE/"slate_starts_reports.csv",c.PINS["reports"]))
        self.assertEqual(len({r["game_id"] for r in rows}),305)
        game, = [r for r in rows if r["game_id"]=="2024020001"]
        self.assertEqual(game["reported"],"2024-10-04T17:14:00+00:00")
        self.assertEqual(min(int(r["delta_seconds"]) for r in rows),240)

    def test_whole_dates(self):
        boards = records(local(HERE/"slate_starts_games.csv",c.PINS["games"]))
        dates = records(local(HERE/"slate_starts_dates.csv",c.PINS["dates"]))
        self.assertEqual(len(boards),264)
        self.assertEqual(len(dates),47)
        for day in dates:
            members = [g for g in boards if g["date"]==day["date"] and g["primary"]=="1"]
            self.assertIn(len(members),[0,int(day["scheduled"])])
            if members:
                self.assertEqual({g["response"] for g in members},{day["response"]})
                self.assertTrue(all(g["feature_ready"]==g["before_both"]=="1" for g in members))
        self.assertEqual(sum(r["all_ready"]=="1" for r in dates),23)

    def test_primary_pairs(self):
        pairs = records(local(HERE/"complete_lines_pairs.csv",
            "f1311d2bee79bd347adbb10b89ed54f4723b8795e8994f88734f7973d6ef4bd0"))
        self.assertEqual(Counter(p["market"] for p in pairs),{"ML":130,"PL":130,"OU":130})
        self.assertEqual(len({(p["game_id"],p["market"]) for p in pairs}),390)
        self.assertTrue(all(p["forecast_issuance"]=="UNVERIFIED" and p["replay"]=="BLOCKED" for p in pairs))
        self.assertEqual({p["price_source_row"] for p in pairs if p["price_candidate"]=="1"},{"2599","2601"})

    def test_posted_losses(self):
        rows = records(local(HERE/"complete_lines_forecasts.csv",
            "5fc9f6423d79683fe1200e9e7f0aa90bb6019af8ccdeed6a977ade8ec1acc2dd"))
        self.assertEqual(len({r["game_id"] for r in rows}),126)
        self.assertEqual(sum(r["outcome"]=="push" for r in rows),5)
        self.assertEqual([r["game_id"] for r in rows if r["capture"]!=r["original_capture"]],["2024020564"])
        for r in rows:
            self.assertLess(datetime.fromisoformat(r["cutoff"]),s.utc(r["capture"]))
            for k in ("offset","ratio"):
                self.assertAlmostEqual(sum(float(r[k+"_"+sfx]) for sfx in ("over","under","push")),1.)
        with self.assertRaises(ValueError):
            c.loss(dict(outcome="push"),"market")

    def test_tests(self):
        tests = records(local(HERE/"complete_lines_tests.csv",
            "55c9a27b8bcbe5ab312dfa538d4d9436bb212414f4103021fb452102c010976c"))
        self.assertEqual(len(tests),4)
        self.assertEqual([int(r["n"]) for r in tests],[126,121,121,121])
        self.assertTrue(all(int(r["blocks"])==17 and float(r["holm"])>=float(r["p_raw"]) for r in tests))


class EarlierRevisions(unittest.TestCase):
    def test_formatting(self):
        self.assertTrue(drive.date_matches("5/16","2021-05-16T00:00:00"))
        self.assertFalse(drive.date_matches("5/16/2022","2021-05-16T00:00:00"))
        self.assertEqual(drive.normalized("EVEN"),drive.normalized(100))
        self.assertNotEqual(drive.normalized("EVEN/-1"),drive.normalized("EVEN/-120"))
        self.assertNotEqual(drive.normalized(None),drive.normalized("0"))

    def test_no_imputation(self):
        rows = records(local(HERE/"earlier_drive_fields.csv",
            "e6f8671c280ae0616cd79cbd06f1209a75cb9956046ba02f1b9dac44e6e20ec0"))
        for rev in drive.REVISIONS:
            gap = [r for r in rows if r["revision"]==rev and r["original_gaps"]]
            self.assertEqual(len(gap),1009)
            self.assertEqual(sum(bool(r["source_rows"]) for r in gap),424)
            self.assertEqual(sum(len(r["original_gaps"].split()) for r in gap),1086)
            self.assertTrue(all(r["original_fills"]=="0" for r in gap))
