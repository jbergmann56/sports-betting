import unittest
import v13_window as w


def game(i, d):
    return dict(game_id=i, date=d, season_end="2025", game_type="R", v13_selection="", v13_final_tier="Pass",
                away_abbr="A", home_abbr="B", away_goals="4", home_goals="3",
                away_games_before="0", home_games_before="0", away_history_through="", home_history_through="",
                **{s+"_"+a+"_last"+str(n):"" for s in w.SIDES for a in ("gf","ga") for n in (5,10)})


class Windows(unittest.TestCase):
    def test_short_and_carry(self):
        now = [("2024-10-05","R",4,3,"a")]
        prior = [("2024-04-15","R",2,1,str(i)) for i in range(5)]
        g = game("1", "2024-10-10")
        for side in w.SIDES:
            g[side+"_gf_last5"], g[side+"_ga_last5"] = "4", "3"
        r = w.window(g,5,{s:(now,prior) for s in w.SIDES})
        self.assertEqual(r["away_carry"], "1|2|3|4")
        self.assertAlmostEqual(r["ga_change"], -3.2)
        self.assertEqual(r["paired"], 1)
        g["home_ga_last5"] = "4"
        with self.assertRaises(AssertionError):
            w.window(g,5,{s:(now,prior) for s in w.SIDES})

    def test_opener(self):
        g = game("1","2024-10-04")
        a,b = w.history_windows([g])
        self.assertEqual((a["empty"], b["paired"], b["ga_change"]), (1,0,""))
        with self.assertRaises(AssertionError):
            list(w.history_windows([g,dict(g,game_id="2")]))

    def test_regular_only_and_season_boundary(self):
        a = dict(game("1","2024-04-10"),season_end="2024")
        b = dict(game("2","2024-04-21"),season_end="2024",game_type="P",home_abbr="C",
                 away_games_before="1",away_history_through=a["date"],away_gf_last5="4",
                 away_gf_last10="4",away_ga_last5="3",away_ga_last10="3")
        c = game("3","2024-10-01")
        r = list(w.history_windows([c,b,a]))[-1]
        self.assertEqual((r["away_carry"], r["away_history"], r["paired"]), ("1","",0))

    def test_three_selections(self):
        rows = w.v.saved("v13_window_inputs.csv",
            "828bebabb4d2025f3ec6ffc72af795ba5eb4bf2b3b39c0a7ef0edb566d135725")
        a = [r for r in rows if r["season"]=="2025" and r["window"]=="10"]
        self.assertEqual(len(a),58)
        self.assertEqual({r["worksheet_class"] for r in a},{"Control"})
        self.assertEqual(sum(int(r["empty"]) for r in a),18)
        self.assertEqual([r["game_id"] for r in a if r["selection"] and r["paired"]=="1"],
                         ["2024020056","2024020059","2024020095"])

    def test_cross_check(self):
        a = w.v.saved("v13_window_matches.csv","40585ba595a2a89edc702a3c7c0df44253834b4fa3dfe186a1942c4632bf0ea9")
        self.assertEqual(len(a),10)
        self.assertEqual(sum(r["v2_line_match"]=="1" for r in a),3)
        self.assertEqual(sum(bool(r["unfinished_ids"]) for r in a),6)
        self.assertFalse(any(r["both_nonempty"]=="1" and not r["unfinished_ids"] for r in a))
        self.assertEqual({r["forecast_issuance"] for r in a},{"UNVERIFIED"})

    def test_failed_page(self):
        a = w.v.saved("v13_window_receipts.csv","9de41357449faf414ee59dbeebed1354bcc46eea0332cf5a61816ef24cafa85b")
        self.assertEqual(len({r["received"] for r in a}),4)
        self.assertEqual({(r["status"],r["http_status"]) for r in a},{("BLOCKED","403")})
