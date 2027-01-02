"""Independent checks of chronology, displayed precision and nontransferable quote identity."""
from collections import Counter,defaultdict
from datetime import date,timedelta
import unittest

from scipy.stats import poisson

import nov22_parity as audit


def rows(key):
    return audit.records((audit.HERE/("nov22_"+key+".csv")).read_bytes())


class LateNovember(unittest.TestCase):
    def test_one_game_six_sides_two_clocks(self):
        sides = rows("clocks")
        self.assertEqual(len(sides),120)
        self.assertEqual(Counter(r["date"] for r in sides),{"2026-11-21":84,"2026-11-22":30,"2026-11-24":6})
        self.assertEqual(len({r["capture_sha256"] for r in sides}),3)
        self.assertEqual(len({r["price_id"] for r in sides}),120)
        self.assertEqual(len({r["outcome_id"] for r in sides}),120)
        self.assertEqual(len({r["event_id"] for r in sides}),20)
        groups = defaultdict(list)
        for r in sides:
            clock = audit.dt.fromisoformat
            self.assertLess(clock(r["observed"]),clock(r["saved"]))
            self.assertLess(clock(r["saved"]),min(clock(r["book_start"]),clock(r["official_start"])))
            self.assertEqual((r["stored_scores"],r["enrollment"]),("UNSCORED","BLOCKED"))
            groups[r["nhl_id"]].append(r)
        self.assertEqual(len(groups),20)
        for g in groups.values():
            self.assertEqual(Counter(r["market"] for r in g),{"PL":2,"ML":2,"OU":2})
        self.assertEqual(Counter(float(r["line"]) for r in sides if r["side"]=="Over"),{5.5:2,6.:9,6.5:9})

    def test_two_sources_and_three_ids(self):
        by_id = {r["outcome_id"]:r for r in rows("clocks")}
        pairs = rows("comparison")
        matches = Counter()
        for r in pairs:
            q = by_id[r["outcome_id"]]
            self.assertEqual((q["nhl_id"],q["market"],q["side"]),(r["nhl_id"],r["market"],r["side"]))
            self.assertEqual(r["receipt_link"],"UNVERIFIED")
            self.assertEqual("NHLSHARPS" in r["source"],r["market"]=="PL")
            same = float(q["american"])==float(r["package_price"]) and audit.num(q["line"])==audit.num(r["package_line"])
            self.assertEqual(int(r["terms_equal"]),int(same))
            if same:
                matches[r["market"]]+=1
        self.assertEqual(len(pairs),30)
        self.assertEqual(matches,{"ML":2,"OU":8})

    def test_only_price_changes(self):
        groups = defaultdict(dict)
        for r in rows("morning"):
            groups[r["game"]][r["clock"]] = r
        expected = {"CBJ-BUF":"58.20","ANA-CGY":"55.45","SJS-MIN":"59.34"}
        self.assertEqual(groups.keys(),expected.keys())
        for game,group in groups.items():
            a,b = group["MORNING_DISPLAY"],group["AFTERNOON_CONTROL"]
            self.assertEqual([k for k in audit.FEATURES if a[k]!=b[k]],["market_no_vig_over_p"])
            self.assertEqual(f"{100*float(a['p_under']):.2f}",expected[game])
            self.assertEqual(f"{float(a['projected']):.2f}",a["displayed_goals"])
            self.assertNotEqual(f"{100*float(b['p_under']):.2f}",expected[game])
            for r in (a,b):
                def implied(x):
                    x = float(x)
                    return 1/(1+(x/100 if x>0 else -100/x))
                over,under = implied(r["over"]),implied(r["under"])
                self.assertAlmostEqual(over/(over+under),float(r["market_no_vig_over_p"]))
                self.assertAlmostEqual(poisson.cdf(6,float(r["projected"])),float(r["p_under"]),13)
                self.assertEqual(r["issuance"],"UNVERIFIED")

    def test_rolling_input_excludes_target(self):
        day = date.fromisoformat(audit.DATE)
        history = {((day-timedelta(days=i)).isoformat(),"A","B"):(i,1,"REG") for i in range(1,12)}
        before = audit.state(history,audit.DATE,"A")
        self.assertEqual((before["gf_last5"],before["gf_last10"],before["back_to_back"]),(3,5.5,1))
        history[audit.DATE,"A","B"] = (100,99,"OT")
        self.assertEqual(before,audit.state(history,audit.DATE,"A"))
        history[(day-timedelta(days=2)).isoformat(),"B","A"] = (1,0,"REG")
        with self.assertRaises(AssertionError):
            audit.state(history,audit.DATE,"A")

    def test_replay_checks(self):
        checks = rows("features")
        self.assertEqual(len({r["nhl_id"] for r in checks}),5)
        self.assertEqual(sum(int(r["day0_rows"]) for r in checks),60)
        self.assertEqual(sum(int(r["v15_sides"]) for r in checks),10)
        self.assertTrue(all(float(r["feature_error"])<1e-12 and float(r["replay_error"])<1e-12
                            and r["issuance"]=="UNVERIFIED" and r["week1_7"]=="0" for r in checks))


if __name__=="__main__":
    unittest.main()
