"""Independent capture, price ID and training-window checks."""
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta,timezone
import json
import unittest

from count_forward import HERE,local,records
import edition_blocks as graph
import anchor_quote_clock


def read(k):
    return records((HERE/f"edition_blocks_{k}.csv").read_bytes())


class CaptureBlocks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = records(local(HERE/"edition_market_pairs.csv",
            "c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb"))

    def test_components_from_pairwise_connections(self):
        # Independent flood-fill on the set of ISO weeks.
        keys = defaultdict(set)
        for r in self.rows:
            iso = date.fromisoformat(r["date"]).isocalendar()[:2]
            keys[iso].update({r["game_id"],r["response_sha256"],r["capture_utc"][:8]})
        remaining = set(keys)
        components = []
        while remaining:
            group = {remaining.pop()}
            while True:
                joined = set.union(*(keys[a] for a in group))
                extra = {w for w in remaining if keys[w]&joined}
                if not extra:
                    break
                group |= extra
                remaining -= extra
            components.append(sorted(date.fromisocalendar(*w,1).isoformat() for w in group))
        self.assertEqual((len(keys),len(components)),(27,24))
        saved = read("blocks")
        self.assertCountEqual(["|".join(c) for c in components],[r["weeks"] for r in saved])
        receipts = read("receipts")
        self.assertEqual(len(receipts),39)
        self.assertEqual(sum("|" in r["weeks"] for r in receipts),5)
        for c in components:
            a, = [r for r in saved if r["block"]==c[0]]
            part = [r for r in self.rows if r["date"] in a["days"].split("|")]
            self.assertEqual({r["season"] for r in part},{a["season"]})
            self.assertEqual({r["capture_utc"][:8] for r in part},set(a["capture_days"].split("|")))
            self.assertEqual(len(part),int(a["pairs"]))
            self.assertEqual({r["response_sha256"] for r in part},
                             {r["response_sha256"] for r in receipts if r["block"]==c[0]})
        self.assertEqual(graph.audit(self.rows),{k:(HERE/f"edition_blocks_{k}.csv").read_text(encoding="utf8")
                                                 for k in ("receipts","blocks","summary","reuse")})

    def test_seasonal_manifest(self):
        manifest = json.loads((HERE/"../../results/2026-12-29-nhl-package-v3-seasonal-pins.json").read_text())
        self.assertEqual(len(manifest["files"]),14)
        self.assertEqual(manifest["normalization"],"LF")
        for filename,pin in manifest["files"].items():
            self.assertEqual(len(records(local(HERE/filename,pin["sha256"]))),pin["rows"])

    def test_link_chains_and_calendar_boundary(self):
        def fake(d,stamp,body):
            return dict(date=d,capture_utc=stamp,response_sha256=body,game_id=d)
        rows = [fake("2024-12-29","20241229","a"),fake("2024-12-30","20241229","b"),
                fake("2025-01-03","20250101","c"),fake("2025-01-06","20250101","c"),
                fake("2025-01-13","20250113","d")]
        expected = {"2024-12-23":"2024-12-23","2024-12-30":"2024-12-23",
                    "2025-01-06":"2024-12-23","2025-01-13":"2025-01-13"}
        self.assertEqual(graph.blocks(rows)[0],expected)
        self.assertEqual(graph.blocks(rows[::-1])[0],expected)

    def test_price_identity_and_rejection(self):
        by_id = defaultdict(list)
        for r in self.rows:
            by_id[r["price_id"]].append(r)
            by_id[r["other_price_id"]].append(r)
        self.assertEqual(len(by_id),1468)
        self.assertEqual(Counter(len(g) for g in by_id.values()),{1:1362,2:98,3:6,4:2})
        first,second = next(g for g in by_id.values() if len(g)==2)
        other = next(r for r in self.rows if r["season"]==first["season"] and r["game_id"]!=first["game_id"])
        for changes in (dict(american="9999",other_american="9999"),dict(game_id=other["game_id"]),
                        dict(market_id="changed"),dict(event_id="changed"),dict(forecast_issuance="ISSUED")):
            with self.assertRaises(AssertionError):
                graph.identities([first,dict(second,**changes)])
        with self.assertRaises(AssertionError):
            graph.identities([first,first])

    def test_clocks_by_game_and_market(self):
        ledger = local(HERE/"anchor_quote_clock.csv",
            "1bf487a5f28667941b57c42d213ccc1642e2ae3c983f1fb219c4a60d7646eedf")
        self.assertEqual(graph.table(anchor_quote_clock.audit()).encode(),ledger)
        clocks = records(ledger)
        expected = records(local(HERE/"structural_calibration_pairs.csv",
            "561e1b89347d14159738bab08c795a66486f8a13d29f769b939c6d00470cb2f8"))
        def keys(rows):
            return [(r["game_id"],r["market"],r["capture_utc"],r["response_sha256"]) for r in rows]
        self.assertCountEqual(keys(expected),keys(clocks))
        calendar = defaultdict(list)
        for r in records(local(HERE/"historical_market_recovery_index.csv",
                "604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861")):
            calendar[int(r["game_id"][:4])+1].append((r["date"],datetime.fromisoformat(r["start_time_utc"])))
        for r in clocks:
            year = int(r["year"])
            target = date.fromisoformat(r["date"])
            current = [(d,t) for d,t in calendar[year] if (target-date.fromisoformat(d)).days>=7]
            self.assertEqual(len(current),int(r["current_games"]))
            last = max(t for d,t in current+calendar[year-1])
            receipt = datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertEqual((receipt-last).total_seconds(),int(r["gap_seconds"]))
            self.assertGreater(receipt-last,timedelta(hours=24))
            self.assertEqual((r["issuance"],r["replay"]),("UNVERIFIED","BLOCKED"))
