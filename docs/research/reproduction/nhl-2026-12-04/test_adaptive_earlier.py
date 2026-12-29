from collections import Counter
from math import log
from statistics import mean
import unittest

import adaptive_earlier as a


class EarlierReplication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for name,sha in {
            "blocks":"d30343b5b6280861eeca7d9be87738a59285577d00d1bf3ea6b11d0fb4d47c89",
            "conflicts":"bb9e0e9f1d746d9e70414cdb24a27bdb909c61be3f29ca41e77913b2f3c2b64f",
            "metrics":"30c443a5c41c075281a27f48d852caf06a0bf701cda253cc3cdf3c03bef562b1",
            "balanced":"1dce4a50bcd4b8022ba62fedd7edf0d8e9637534ba70a23fd356311ad17967f5",
            "boards":"0f9bb77b2d7795fc16c6d300acdd8275bfafa51b31cb39aa352abe1f06d0f01d",
            "reports":"b5d806567bc3baae206a5b94061aca91bd7d029913bb5fa32b243e307d85aa4c",
            "relative":"0cee4c36159d38be04355ac96902f44eb916dc30e0044ca1e292bc6cd335df7c"
        }.items():
            setattr(cls,name,a.shadow.saved("adaptive_earlier_"+name+".csv",sha))

    def test_cutoffs(self):
        lower = [dict(date="2022-02-02",total_goals="7"),dict(date="2022-02-03",total_goals="6")]
        self.assertEqual(a.forecast(7,"2022-02-01",.4,lower),(.4,[]))
        self.assertEqual(a.forecast(8,"2022-02-02",.4,lower),(None,lower))
        self.assertEqual(a.forecast(8,"2022-02-03",.4,lower),(None,lower[1:]))
        self.assertEqual(a.forecast(9,"2022-02-04",.4,lower),(41/102,[]))
        with self.assertRaises(AssertionError):
            a.initialize(lower,lower)

    def test_aligned_prior(self):
        for y,n,h in [(2022,952,373),(2023,1401,662),(2024,1400,676),(2025,1400,633)]:
            group = [x for x in self.blocks if int(x["season"])==y]
            used = 0
            for x in group:
                self.assertEqual((int(x["prior_games"]),int(x["prior_overs"])),(n,h))
                self.assertEqual(x["role"],a.ROLES[y])
                self.assertLess(x["prior_end"],x["first"])
                self.assertEqual(x["evidence"]=="V2_ARCHIVE",y==2025)
                if int(x["block"])>=8:
                    self.assertEqual(int(x["earlier_inputs"]),used)
                    self.assertEqual(x["last_input"]>=x["first"],x["status"]=="BLOCKED_DATE_OVERLAP")
                else:
                    self.assertEqual(float(x["adaptive_p"]),h/n)
                    self.assertEqual(x["earlier_inputs"],"0")
                used += int(x["games"])

    def test_conflict_ledger(self):
        bad = [b for b in self.blocks if b["status"]=="BLOCKED_DATE_OVERLAP"]
        self.assertEqual((len(self.blocks),len(bad),len(self.conflicts)),(129,10,150))
        self.assertEqual(sum(int(r["games"]) for r in bad),344)
        self.assertEqual(sum(x["same_date"]=="1" for x in self.conflicts),34)
        for r in bad:
            issues = [i for i in self.conflicts if (i["season"],i["affected_block"])==(r["season"],r["block"])]
            self.assertEqual(int(r["conflict_count"]),len(issues))
            self.assertFalse(r["adaptive_p"] or r["overs"])
            self.assertTrue(all(i["league_date"]>=r["first"] and int(i["input_block"])<int(r["block"]) for i in issues))

    def test_block_losses(self):
        self.assertEqual(len(self.metrics),32)
        for x in self.metrics:
            group = [b for b in self.blocks if b["season"]==x["season"] and b["status"]=="DATE_SCREENED"
                     and x["sample"] in ("whole",b["phase"])]
            self.assertEqual(len(group),int(x["blocks"]))
            self.assertEqual(int(x["games"]),sum(int(b["games"]) for b in group))
            def delta(b):
                n,h = int(b["games"]),int(b["overs"])
                p,q = float(b["adaptive_p"]),float(b["prior_p"])
                return (h*log(q/p)+(n-h)*log((1-q)/(1-p)))/n
            def avg(rows):
                return mean(delta(b) for b in rows for i in range(1 if x["weighting"]=="blocks" else int(b["games"])))
            self.assertAlmostEqual(float(x["delta"]),avg(group))
            omit = [avg([b for b in group if b!=row]) for row in group]
            self.assertAlmostEqual(float(x["omit_min"]),min(omit))
            self.assertAlmostEqual(float(x["omit_max"]),max(omit))

    def test_balance(self):
        for x in self.balanced:
            years = {"earlier":{2022,2023,2024},"validation_and_test":{2024,2025},"all":set(a.ROLES)}[x["scope"]]
            group = [m for m in self.metrics if int(m["season"]) in years and x["sample"]==m["sample"]
                     and x["within_season"]==m["weighting"]]
            self.assertEqual(len(group),int(x["seasons"]))
            self.assertAlmostEqual(mean(float(m["delta"]) for m in group),float(x["delta"]))

    def test_board_identity(self):
        selected = a.shadow.saved("selected_game_boards.csv",a.shadow.original.BOARDS)
        pairs = {(r["game_id"],r["side"]):r for r in selected if r["market"]=="Total"}
        self.assertEqual(len({x["game_id"] for x in self.boards}),218)
        self.assertEqual(Counter(x["status"] for x in self.boards),
                         dict(REFERENCE_ONLY=82,DIFFERENT_LINE=131,BLOCKED_DATE_OVERLAP=3,BLOCKED_HISTORY=2))
        for r in self.boards:
            self.assertEqual((r["issuance"],r["replay"]),("UNVERIFIED","BLOCKED"))
            if r["status"]!="REFERENCE_ONLY":
                self.assertFalse(r["market"] or r["adaptive"] or r["fixed"] or r["y"])
                continue
            self.assertEqual(float(r["line"]),6.5)
            odds = []
            for side in ("O","U"):
                q = pairs[r["game_id"],side]
                self.assertEqual((r["capture"],r["response"]),(q["capture_utc"],q["response_sha256"]))
                n = float(a.shadow.num(q["american"]))
                odds.append((100 if n>0 else -n)/(100+abs(n)))
            self.assertAlmostEqual(float(r["market"]),odds[0]/sum(odds))

    def test_response_weighting(self):
        self.assertEqual(len(self.relative),18)
        for r in self.relative:
            data = [x for x in self.boards if x["market"] and x["season"]==r["season"]
                    and (r["scope"]=="all" or int(x["block"])>=8)]
            def delta(x):
                p,m = float(x[r["method"]]),float(x["market"])
                return log(m/p if int(x["y"]) else (1-m)/(1-p))
            ids = {x["response"] for x in data}
            equal = mean(mean(delta(x) for x in data if x["response"]==i) for i in ids)
            self.assertAlmostEqual(equal,float(r["equal_response_delta"]))
            self.assertAlmostEqual(mean(map(delta,data)),float(r["delta"]))
            self.assertEqual(len(data),int(r["games"]))
            if r["method"]=="adaptive":
                self.assertGreater(equal,0)
