"""Independent structural checks on the original publisher layout and labeled controls."""
from collections import Counter, defaultdict
from decimal import Decimal
import json
import unittest
from zipfile import ZipFile

from count_forward import HERE,local,records
from publisher_orientation import compare


class PublisherOrientation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = records(local(HERE/"publisher_orientation_games.csv",
            "2103c35e912679b83e99a80df6c4cd691d55a6272f75bcda29b5fd11d8ebab77"))

    def test_all_club_records(self):
        games = defaultdict(list)
        with ZipFile(HERE/"pre2023_official_club_schedules.zip") as z:
            for name in z.namelist():
                for g in json.loads(z.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        a,h=g["awayTeam"],g["homeTeam"]
                        games[str(g["id"])].append((g["gameDate"],a["abbrev"],h["abbrev"],str(a["score"]),str(h["score"])))
        self.assertCountEqual(list(games),[r["game_id"] for r in self.rows])
        issues = []
        for r in self.rows:
            match = r["date"],r["away"],r["home"],r["official_away"],r["official_home"]
            self.assertEqual(games[r["game_id"]],[match,match])
            ok = (r["visitor_final"],r["home_final"])==match[3:]
            self.assertEqual(ok,r["scores_agree"]=="1")
            if not ok:
                issues.append(r["game_id"])
        self.assertCountEqual(issues,["2020020003","2020020371","2021020682"])

    def test_preserve_absences(self):
        dispositions = records(local(HERE/"pre2023_original_field_disposition.csv",
            "dc38e3994705f0bcf0df6fde6531d9c69e8933c720768be9daae9a595c0b6974"))
        index = {r["game_id"]:r for r in self.rows}
        self.assertEqual(len(dispositions),1086)
        missing = [r for r in dispositions if r["original_missing_field"]=="over_price"]
        self.assertEqual(len(missing),1005)
        for gap in missing:
            r = index[gap["game_id"]]
            self.assertEqual(r["over"],"")
            self.assertEqual(r["close_comparison"],"MISSING_ORIGINAL")
            self.assertEqual(r["open_comparison"],"MISSING_ORIGINAL")
            if "flancast90" in gap["original_source"]:
                self.assertEqual(r["cohort"],"ARCHIVE_MISSING_OVER")
                self.assertEqual(r["visitor_row"],gap["visitor_excel_row"])
                self.assertEqual(r["close_v_price"],gap["publisher_raw_value"])
                self.assertEqual(Decimal(r["close_h_price"]),Decimal(r["under"]))
        self.assertEqual(sum(r["cohort"]=="ARCHIVE_MISSING_OVER" for r in self.rows),990)
        self.assertEqual(index["2020020759"]["close_v_price"],"a100")

    def test_rebuild_table(self):
        summary = records((HERE/"publisher_orientation_summary.csv").read_bytes())
        self.assertEqual(len(summary),4)
        for s in summary:
            a = s["snapshot"]+"_"
            counts = Counter()
            for r in self.rows:
                if r["cohort"]!="PAIRED_WORKBOOK" or r["scores_agree"]!=s["scores_agree"]:
                    continue
                if {Decimal(r[a+k+"_line"]) for k in ("v","h")}!={Decimal(r["line"])}:
                    key = "DIFFERENT_LINE"
                else:
                    v,h,o,u = [int(r[k]) for k in (a+"v_price",a+"h_price","over","under")]
                    if min(map(abs,(v,h,o,u)))<100:
                        key = "INVALID_PRICE"
                    elif sorted((v,h))!=sorted((o,u)):
                        key = "NEITHER"
                    elif o==u:
                        key = "BOTH"
                    else:
                        key = "VISITOR_OVER_ONLY" if o==v else "VISITOR_UNDER_ONLY"
                self.assertEqual(r[a+"comparison"],key)
                counts[key]+=1
            self.assertEqual(sum(counts.values()),int(s["games"]))
            self.assertEqual(counts,Counter({k:int(v) for k,v in s.items() if k.isupper()}))

    def test_bad_inputs(self):
        for price in ("NL","-","a100",None,17,0,105.5):
            self.assertEqual(compare("6","105","-125",(6,price),(6,-125)),"INVALID_PRICE")
        self.assertEqual(compare("6","105","-125",(6,105),(6.5,-125)),"DIFFERENT_LINE")
        self.assertEqual(compare("6","","-125",(6,105),(6,-125)),"MISSING_ORIGINAL")
