"""Guard original provenance, quote identity, time separation and overlap."""
from copy import deepcopy
import unittest

import v11_history as h


class Archive(unittest.TestCase):
    def test_staging_increment(self):
        a = b"date,away,home,outcome\nA,BUF,DAL,OT\n"
        b = a+b"B,DAL,CGY,REG\n"
        prior = h.parse_csv(a,{})
        self.assertEqual(list(h.parse_csv(b,prior)),[("B","DAL","CGY")])
        with self.assertRaises(ValueError):
            h.parse_csv(b.replace(b"OT",b"SO"),prior)
        with self.assertRaises(ValueError):
            h.parse_csv(a+b"A,BUF,DAL,OT\n",{})

    def test_clock(self):
        row = dict(sha256="abc",source=h.URL+"d",request_started_utc="2026-12-05T01:04:30Z",
                   captured_utc="2026-12-05T01:04:31Z")
        self.assertEqual(h.captured(row,"abc","d","2026-12-05T01:05:00Z"),row["captured_utc"])
        with self.assertRaises(ValueError):
            h.captured(row,"abc","d",row["captured_utc"])
        with self.assertRaises(AssertionError):
            h.captured(row,"abc","c","2026-12-05T02:05:00Z")

    def test_feed_versions(self):
        before = dict(games=[dict(id=1,awayTeam={"sog":23,"score":3},homeTeam={"sog":29,"score":1})])
        after = deepcopy(before)
        after["games"][0]["awayTeam"]["sog"]+=1
        self.assertEqual(h.sog_changes(deepcopy(before),deepcopy(after)),1)
        after["games"][0]["awayTeam"]["score"]+=1
        with self.assertRaises(ValueError):
            h.sog_changes(before,after)

    def test_identity_and_period(self):
        g = dict(id=5,gameState="OFF",gameType=2,gameOutcome=dict(lastPeriodType="OT"),
                 awayTeam=dict(abbrev="BUF",score=3),homeTeam=dict(abbrev="DAL",score=2))
        r = dict(date="A",away="BUF",home="DAL",official_id="5",away_goals="3",home_goals="2",outcome="OT")
        feed = dict(currentDate="A",games=[g])
        h.compare_feed(feed,"A",[r])
        for wrong in [dict(outcome="SO"),dict(away="CGY"),dict(home_goals="4")]:
            with self.assertRaises(AssertionError):
                h.compare_feed(feed,"A",[r|wrong])

    def test_windows(self):
        rows = [dict(date=f"2026-12-{i:02d}",away="BUF",home="DAL") for i in range(1,13)]
        self.assertEqual(h.window(rows,"BUF","2026-12-13"),rows[::-1][:10])
        for bad in [rows[:9],rows+[rows[1]],rows+[dict(date="2026-12-13",away="DAL",home="BUF")]]:
            with self.assertRaises(ValueError):
                h.window(bad,"BUF","2026-12-13")

    def test_pairing(self):
        lines = ["D","1:10 PM","+1.5","-175","-1.5","+150","+135","-160","o 6","EVEN",
                 "u 6","-120","Buffalo Sabres","Ottawa Senators"]
        g = dict(away="BUF",home="OTT",book_display_time="1:10 PM",book_display_timezone="America/Chicago",
                 quote_away=dict(ml_price=135,pl_line=1.5,pl_price=-175,total_side="O",total_price=100,total_line=6),
                 quote_home=dict(ml_price=-160,pl_line=-1.5,pl_price=150,total_side="U",total_price=-120,total_line=6))
        h.compare_lines(lines,g,h.NAMES)
        for j,x in [(12,"Calgary Flames"),(6,"+134"),(8,"u 6"),(10,"u 6.5"),(3,"-165")]:
            with self.assertRaises(AssertionError):
                h.compare_lines(lines[:j]+[x]+lines[j+1:],g,h.NAMES)

    def test_frozen_ledgers(self):
        names = {"imports":"dbf94d2aa17330a222925c1000c00c3aaf32b37b32ed01c1ed6e7db9b7dcbc6a",
                 "windows":"36cdbec36f59472a732b442cc253375fffe0b01ce86d59334f1e54a6aa80e32b",
                 "positions":"2688aa91d3c716a5e4b8681e15a89da81e28c038b48035c6cca92d03544f72c7",
                 "quotes":"03567fa87e7fc22bef48b0dadd7a2225a8652acd02f82efe99c7935ae4020d97"}
        data = {k:h.records(h.local(h.HERE/("v11_history_"+k+".csv"),v)) for k,v in names.items()}
        by_sha = {r["raw_sha256"]:r for r in data["imports"]}
        self.assertEqual(sum(x["evidence"]!=h.NATIVE for x in by_sha.values()),12)
        self.assertEqual(sum(bool(x["captured"]) for x in by_sha.values()),2)
        for item in data["windows"]:
            positions = [r for r in data["positions"] if int(r["rank"])<=int(item["last"])
                         and item["clock"] in ("ALL",r["clock"])]
            self.assertEqual(len(positions),int(item["positions"]))
            self.assertEqual(len({r["prior_id"] for r in positions}),int(item["unique_prior"]))
            for r in positions:
                self.assertIn(r["imported"],by_sha[r["source"]]["imported"].split("|"))
        self.assertEqual(sum(int(r["eligible"]) for r in data["quotes"]),0)
        for key in ("ml","pl","ou"):
            self.assertEqual(sum(int(r[key]) for r in data["quotes"]),70)
