"""Independent time-window joins for every historical edition and negative cases."""
from collections import Counter
from datetime import datetime,timedelta,timezone
import unittest

import edition_24h as audit


class UniformClocks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = audit.records(audit.local(audit.HERE/"edition_24h_reports.csv",
            "0d8ba62f905819f8004812e0103165b9b63f570c003a89eabf16a973c6b6cbd8"))
        cls.boards = audit.records(audit.local(audit.HERE/"edition_24h_boards.csv",
            "ebc490c9f1ace248e5dedb006e215edcba49a9b60f42f3ac75e02cce79e77ad6"))
        cls.schedule = {gid:r for day in audit.index().values() for gid,r in day.items()}
        cls.quotes = audit.read("edition_market_pairs")
        cls.ends = {}
        for r in audit.read("alternate_bovada_end_reports")+audit.read("league_srs_end_reports")+cls.reports:
            gid = r["game_id"]
            if gid in cls.ends:
                assert cls.ends[gid]["sha256"]==r["sha256"]
            cls.ends[gid]=r

    def test_manual_join(self):
        self.assertEqual((len(self.reports),len(self.ends),len(self.boards)),(44,161,264))
        regimes = {r["game_id"]:r["regime"] for r in audit.read("league_srs_clock")}
        def key(r):
            return tuple(r[k] for k in ("game_id","capture_utc","response_sha256","event_id"))
        by_id = {key(b):b for b in self.boards}
        self.assertEqual(Counter(key(q) for q in self.quotes),Counter({k:3 for k in by_id}))
        starts = {gid:datetime.fromisoformat(g["start_time_utc"]) for gid,g in self.schedule.items()}
        for b in self.boards:
            t = datetime.strptime(b["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            ids = {i for i,s in starts.items() if i[:6]==b["game_id"][:4]+"02" and
                   self.schedule[i]["date"]<b["date"] and (t-s).total_seconds()<=86400
                   and regimes[b["game_id"]]=="current_season_pregame"}
            self.assertEqual(sorted(ids),b["checked"].split())
            extra = {i for i in ids if b["edition"]=="selected" and t-starts[i]>timedelta(hours=12)}
            self.assertEqual(sorted(extra),b["extra"].split())
            gap = {i:int((t-datetime.fromisoformat(self.ends[i]["end_minute_utc"])).total_seconds())-60
                   for i in ids}
            self.assertEqual(sorted(i for i in gap if gap[i]<0),b["pending"].split())
            self.assertEqual(str(min((gap[i] for i in extra),default="")),b["min_extra_clear_seconds"])
            self.assertEqual((b["changed"],b["forecast_issuance"],b["replay"]),("0","UNVERIFIED","BLOCKED"))
        for q in self.quotes:
            b = by_id[key(q)]
            for k in ("common_candidate","price_candidate","structural_candidate"):
                self.assertEqual(q[k]=="1",q["market"] in b[k].split())
        self.assertEqual(sum(len(b["extra"].split()) for b in self.boards),495)
        self.assertEqual(sum(b["common_clock"]=="1" for b in self.boards),211)

    def test_source_and_cutoff_failures(self):
        groups = list(audit.needs(self.quotes,self.schedule))
        actual = audit.reconcile(groups,self.ends)
        self.assertEqual(audit.table(actual),audit.table(self.boards))
        g = next(g for g in groups if g[0][0]["game_id"]=="2022021226" and g[0][0]["edition"]=="selected")
        e = self.ends.copy()
        gid = "2022021217"
        e[gid] = dict(e[gid],end_minute_utc=g[1].replace(second=0).isoformat())
        late, = audit.reconcile([g],e)
        self.assertEqual((late["changed"],late["common_clock"],late["structural_candidate"]),(1,0,""))
        e[gid] = dict(e[gid],game_id="wrong")
        with self.assertRaises(AssertionError):
            audit.reconcile([g],e)
        with self.assertRaises(AssertionError):
            list(audit.needs(self.quotes[:-1],self.schedule))
