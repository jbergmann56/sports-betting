from collections import Counter
from unittest import TestCase
import xml.etree.ElementTree as ET

import week_source as w


class WeekTrace(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = w.saved("week_source_cells.csv",
            "ff39400f761a2e444c2a3c7e4a682bba53381cf69007a05374d21a452fc9532f")
        cls.phase = w.saved("week_source_phase.csv",
            "3f257b542fb2d45da3b3e0a237f79f38c7f7c992f8394c449f3aa64900cf78e8")

    def test_source_identity(self):
        rows = Counter(x["game_id"] for x in self.cells)
        self.assertEqual(len(rows),149)
        self.assertEqual({i:n for i,n in rows.items() if n>1},{"2021020535":2,"2021020518":2})
        self.assertEqual(sum(x["identity"]=="exact" for x in self.cells),148)
        self.assertEqual(sum(int(x["day0_controls_per_game"]) for x in
                             {x["game_id"]:x for x in self.cells}.values()),832)

    def test_chronology(self):
        self.assertTrue(all(x["league_date"]>=x["block_start"] and
                            int(x["week"])+1==int(x["alternative"]) for x in self.cells))
        self.assertEqual(Counter(x["week"] for x in self.cells if x["formula_origin"]=="literal"),
                         {"92":5,"93":5})
        self.assertEqual([x["source_row"] for x in self.cells if x["game_type"]=="R"
                          and x["date_cell"]!="C"+x["source_row"]],["1460"])

    def test_shared_references(self):
        f = ET.fromstring('<f si="752">TRUNC(1+(C1458-$C$496)/7,0)-1</f>')
        cells = ({"B1460":"21","C1459":"44632"},
                 {"B1459":f,"B1460":ET.fromstring('<f si="752"/>')},{"752":"B1459"})
        self.assertEqual(w.trace(1460,"21",cells),("B1459","C1459",f.text))
        cells[0]["C1459"] = "44639"
        with self.assertRaises(AssertionError):
            w.trace(1460,"21",cells)
        f.text = "TRUNC(1+(C1458-$C$496)/7,0)"
        with self.assertRaises(AssertionError):
            w.trace(1460,"21",cells)

    def test_phase_sensitivity(self):
        ids = {x["game_id"] for x in self.phase}
        self.assertEqual(len(ids),370)
        self.assertTrue(ids.isdisjoint(x["game_id"] for x in self.cells))
        self.assertTrue(all((int(x["original"])<=7)!=(int(x["elapsed"])<=7)
                            and x["rates_changed"]=="1" for x in self.phase))
        self.assertEqual(Counter(x["season_end"] for x in self.phase),{"2021":339,"2022":10,"2023":21})

    def test_remote_receipt_content(self):
        pairs = w.saved("dec29_native_pairs.csv",
            "83fcce803d16f8cdc3a53ed6b6bb30335bad11493a1dbfb9be60b662b7397eb8")
        self.assertEqual(len(pairs),11)
        ledger = w.records((w.day0.HERE/"dec29_slate_enrollment_20261229T132004Z.csv").read_bytes())
        self.assertEqual(len({x["id"] for x in ledger}),11)
        self.assertTrue(all(x["last_check"]<"2026-12-29T13:27:28Z"<x["start_utc"] for x in ledger))
