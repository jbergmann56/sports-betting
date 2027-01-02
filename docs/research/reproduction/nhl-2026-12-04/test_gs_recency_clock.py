"""Offline checks for original direct quotes, member identity and no late substitutions."""
import unittest
from collections import Counter

import gs_recency_clock as gs


class GrandSalamiClocks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sides = gs.records(gs.local(gs.HERE/"gs_recency_sides.csv",
            "3b92ef908aa847496357aa6891866437e6420611051605ac26570ae2028e5147"))
        cls.members = gs.records(gs.local(gs.HERE/"gs_recency_members.csv",
            "5d142367dfee9d730724835ca627a7b630f3abc7e0f09f2023c4e6a638ba5d12"))

    def test_original_quotes(self):
        old = [r for r in gs.saved("grand_salami_archived_market_sides") if r["capture_utc"][:4]!="2022"]
        self.assertCountEqual([{k:r[k] for k in old[0]} for r in self.sides],old)
        dates = Counter(r["slate_date"] for r in self.sides)
        self.assertEqual((len(dates),set(dates.values())),(9,{6}))
        self.assertEqual(len({r["price_id"] for r in self.sides}),54)

    def test_members_match(self):
        self.assertEqual(gs.table(gs.membership(self.sides)),gs.table(self.members))
        self.assertEqual(len({r["game_id"] for r in self.members}),86)
        self.assertEqual(Counter(r["game_id"][4:6] for r in self.members),{"02":84,"03":2})
        changed = [(r["game_id"],r["capture_utc"],r["selected_utc"]) for r in self.members
                   if r["capture_utc"]!=r["selected_utc"]]
        self.assertEqual(changed,[("2024020564","20241227215946","20241227222026")])
        for r in self.members:
            self.assertEqual((r["history_pass"],r["forecast_issuance"],r["settlement"]),
                             ("1","UNVERIFIED","UNVERIFIED"))

    def test_no_mixed_or_substituted_capture(self):
        mixed = [dict(r) for r in self.sides]
        mixed[0]["response_sha256"]="0"*64
        with self.assertRaises(AssertionError):
            gs.membership(mixed)
        later = [dict(r) for r in self.sides]
        for r in later:
            if r["slate_date"]=="2024-12-27":
                r["capture_utc"]="20241227222026"
        with self.assertRaises(AssertionError):
            gs.membership(later)
