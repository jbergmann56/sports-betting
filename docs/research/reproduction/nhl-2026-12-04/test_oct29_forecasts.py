"""No private transcripts or account records needed for the synthetic checks."""
import csv
import unittest
from collections import Counter
from pathlib import Path

import oct29_forecasts as f


def fixture(link=False):
    items = []
    for i in range(0,22,2):
        teams = list(f.TEAM)[i:i+2]
        if link:
            teams = [f"[{t}](https://www.bovada.lv/sports/hockey/nhl/match-{i}-202610291900)" for t in teams]
        items.append("10/29/2026\n6:08 PM\n+1.5\n-110\n-1.5\nEVEN\n+100\n-120\no 6\n-110\nu 6\n-110\n" +
                     "\n".join(teams)+"\n")
    return "".join(items)


class October29(unittest.TestCase):
    def test_sides_and_links(self):
        a, b = f.parse_board(fixture(),False), f.parse_board(fixture(True),True)
        self.assertEqual(a,b)
        self.assertEqual(len(a),11)
        self.assertEqual(a["CBJ","CAR"]["PL"][("CAR",f.D("-1.5"))],100)

    def test_missing_team(self):
        with self.assertRaises((KeyError,ValueError)):
            f.parse_board(fixture().replace("Boston Bruins",""),False)

    def test_mixed_links(self):
        with self.assertRaises(ValueError):
            f.parse_board(fixture(True).replace("match-0","match-3",1),True)

    def test_mixed_lines(self):
        for a,b in (("u 6","u 5.5"),("-1.5","+1.5"),("10/29","10/28")):
            with self.assertRaises(ValueError):
                f.parse_board(fixture().replace(a,b,1),False)

    def test_bad_price(self):
        with self.assertRaises(ValueError):
            f.parse_board(fixture().replace("-120","-40"),False)

    def test_missing_price_does_not_establish_price(self):
        first = "| CBJ @ CAR | CAR -120: +0.01% | CAR -1.5: -1.11% | Over 6: +1.00% |\n"
        supplement = "| CBJ @ CAR Over 6 | -110 | +1.00% | n/a |\n"
        rows = list(f.initial(first+supplement+"### 2\\. Challengers"))
        self.assertEqual([t[5] for t in rows],[-120,None,-110])
        with self.assertRaises(AssertionError):
            list(f.initial(first+supplement.replace("+1.00%","+2.00%")+"### 2\\. Challengers"))

    def test_reversed_pair(self):
        row, = list(f.initial("### 2\\. Challengers\n| CAR -1.5 vs CBJ | +125 | +0.50% | n/a |"))
        self.assertEqual(row[0],("CBJ","CAR"))
        self.assertEqual(row[3],"CAR")

    def test_pickem_needs_both(self):
        a = {("A",None):-110,("B",None):-110}
        self.assertTrue(f.check_terms(a,"Pick'em",None,(-110,-110)))
        self.assertFalse(f.check_terms(a,"Pick'em",None,(-110,)))
        self.assertFalse(f.check_terms(a,"A",None,(-110,)))

    def test_rounded_values(self):
        self.assertTrue(f.compatible(100,"50.00%","+0.01%",False))
        self.assertFalse(f.compatible(100,"50.00%","+0.02%",False))
        self.assertTrue(f.compatible(-200,"60.00% win, 10.00% push","+0.00%",True))

    def test_missing_or_extra_push(self):
        for p,i in (("50.00%",True),("50.00% win, 5.00% push",False)):
            with self.assertRaises(ValueError):
                f.compatible(100,p,"+0.00%",i)

    def test_time_equality_blocks(self):
        slate = {1:dict(scheduled="2026-10-29T22:00Z",reported="2026-10-29T22:07Z")}
        with self.assertRaises(ValueError):
            f.chronology([dict(start="2026-10-29T21:00Z",end="2026-10-29T22:00Z")],slate)

    def test_line_or_price_change(self):
        b = f.parse_board(fixture(),False)["CBJ","CAR"]["OU"]
        self.assertFalse(f.check_terms(b,"Over",f.D("5.5"),-110))
        self.assertFalse(f.check_terms(b,"Over",f.D("6"),-105))


    def test_empty_rounded_intersection(self):
        with self.assertRaises(ValueError):
            f.overlap((1,2),(2,3))
        with self.assertRaises(ValueError):
            f.allowed(f.D("0"),f.D("0.1"),f.D("0.4"))

    def test_rounding_boundary(self):
        left,right = f.allowed(f.D("7"),f.D("0.5"),f.D("0.5000"))
        self.assertTrue(left<f.D("0.5")<right)
        self.assertEqual(right-left,f.D("0.0001"))

    def records(self,name):
        with (Path(__file__).parent/("oct29_"+name+".csv")).open() as stream:
            return list(csv.DictReader(stream))

    def test_coverage(self):
        boards = self.records("boards")
        clocks = self.records("clocks")
        self.assertEqual(len(clocks),11)
        self.assertEqual(len(boards),33)
        self.assertEqual({(r["game_id"],r["market"]) for r in boards},
                         {(r["game_id"],m) for r in clocks for m in ("ML","PL","OU")})
        self.assertTrue(all(r["verified_quote_sides"]=="0" for r in boards))
        self.assertEqual(Counter(r["market"] for r in boards if int(r["pair_changed"])),{"ML":9,"PL":8,"OU":6})
        self.assertEqual(sum(int(r["same_terms_price_changes"]) for r in boards),44)

    def test_displays_and_clocks(self):
        displays = self.records("display")
        self.assertEqual(Counter(r["scope"] for r in displays),{"SIDE_LINE_ONLY":15,"ANCHOR_ONLY":11,"PRICE":57})
        self.assertTrue(all(r["enrollment"].startswith("BLOCKED") and r["own_input_matches"]=="1" for r in displays))
        self.assertEqual(sum(r["rounded_identity"]=="1" for r in displays),24)
        self.assertEqual(sum(r["joint_pl_earlier_identity"]=="1" for r in displays),10)
        self.assertEqual(sum(r["scope"]=="PRICE" and r["other_input_matches"]=="0" for r in displays),37)
        first = min(f.dt(r[x]) for r in self.records("clocks") for x in ("scheduled","reported"))
        messages = self.records("messages")
        self.assertTrue(all(f.dt(r["turn_end"])<first for r in messages))
        ids = {m["message_id"][:8] for m in messages}
        self.assertTrue(all({r["input_id"],r["display_id"]}<=ids for r in displays))

    def test_independent_history(self):
        h = self.records("history")
        self.assertEqual(len({r["team"] for r in h}),22)
        self.assertEqual([r["team"] for r in h if int(r["oct28"])],["WSH"])
        self.assertTrue(all(10<=int(r["earlier_games"])<=14 and r["last_game"]<"2026-10-29" for r in h))


if __name__=="__main__":
    unittest.main()
