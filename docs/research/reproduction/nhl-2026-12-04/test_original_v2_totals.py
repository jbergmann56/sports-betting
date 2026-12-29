from collections import Counter
from datetime import datetime, timezone
import unittest

import original_v2_totals as v


class V2History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for name,sha in {
            "distribution":"00a187fc022e9a4868b9014bf70e49e2ada9cf505021383864e1aea1c6b9499a",
            "fields":"a77f50ed5ccb710c1082766a22720639c0a6d3305aa7a340a03e9b11016c0fef",
            "contracts":"130d8a24a00a57d92a4bdb920868dfad1edba457ab93f0e0943120bbb38616ab",
            "audit":"e352a04f0f54b1aba13d387eb3c453ef8ef36b8b46a4aa3dd9c3613a59334259"
        }.items():
            setattr(cls,name,v.saved("original_v2_"+name+".csv",sha))

    def test_prior_season(self):
        hist = [{k:int(val) for k,val in r.items()} for r in self.distribution]
        self.assertEqual(v.counts(hist,6.5),(633,0,767))
        self.assertEqual(v.counts(hist,6.),(633,163,604))
        self.assertEqual(v.counts(hist,5.5),(796,0,604))
        self.assertEqual(sum(r["regular"] for r in hist if r["goals"]>=7),599)
        self.assertEqual(sum(r["playoffs"] for r in hist if r["goals"]>=7),34)
        self.assertNotAlmostEqual(599/1312,633/1400)
        rows = [dict(game_id=str(i),season_end="2024",game_type="R" if i<1312 else "P",total_goals=7)
                for i in range(1400)]
        self.assertEqual(v.counts(v.distribution(rows),6.5),(1400,0,0))
        rows[-1]["season_end"] = "2025"
        with self.assertRaises(AssertionError):
            v.distribution(rows)

    def test_fields(self):
        self.assertEqual(len({r["game_id"] for r in self.fields}),1398)
        self.assertEqual(Counter(x["gradient_track"] for x in self.fields),dict(OU_price=59,OU_outcome=1339))
        self.assertTrue(all(x["champion_reference"]=="633/1400" and x["fit_through"]=="2024" and
                            x["issuance"]=="UNVERIFIED" and x["replay"]=="BLOCKED" for x in self.fields))
        six = [r for r in self.fields if r["quoted_line"]=="6.0"]
        self.assertEqual(len(six),28)
        self.assertTrue(all(x["prior_count_at_line"]=="163" and .168<float(x["saved_push"])<.172 for x in six))
        self.assertTrue(all(float(x["saved_push"])==0 for x in self.fields if x["quoted_line"]!="6.0"))

    def test_available_history_does_not_imply_delivery(self):
        self.assertEqual(len({x["game_id"] for x in self.contracts}),104)
        for r in self.contracts:
            capture = datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertLess(datetime.fromisoformat(r["prior_end_upper_utc"]),capture)
            self.assertLess(capture,datetime.fromisoformat(r["cutoff_utc"]))
            self.assertEqual((r["forecast_receipt"],r["replay"]),("UNVERIFIED","BLOCKED"))
        refs = [r for r in self.contracts if r["fixed_target_match"]=="1"]
        self.assertEqual(len(refs),31)
        self.assertEqual(sum(r["earlier_team_clock_pass"]=="0" for r in refs),4)
        matched = [r for r in refs if r["agreement"]=="same_values_only"]
        self.assertEqual({r["game_id"] for r in matched},{"2024020014","2024020015","2024020020"})
        self.assertEqual(len({r["response"] for r in matched}),1)

    def test_monitor_endpoints(self):
        phase = "Weeks 1-7"
        self.assertTrue(v.monitored(phase,-.5,6))
        self.assertTrue(v.monitored(phase,.49999,6.5))
        self.assertFalse(v.monitored(phase,.5,6))
        self.assertFalse(v.monitored(phase,-.50001,6))
        self.assertFalse(v.monitored("Week 8+ regular",0,6))
        self.assertFalse(v.monitored(phase,0,5.5))
        self.assertFalse(v.monitored(phase,0,7))

    def test_fixed_scopes_and_week_sensitivity(self):
        by = {(r["season_end"],r["scope"],r["method"]):r for r in self.audit}
        self.assertEqual(len(by),8)
        for key,r in by.items():
            self.assertEqual(int(r["decisions"])+int(r["pushes"]),int(r["games"]))
            self.assertAlmostEqual(float(r["delta"]),float(r["log_loss"])-float(r["market_loss"]))
            self.assertEqual(r["weeks"],"7" if key[0]=="2023" else "3")
            self.assertEqual(r["replay"],"BLOCKED")
        early = by["2023","monitored","GradientResidual"]
        late = by["2025","monitored","GradientResidual"]
        self.assertEqual((early["decisions"],late["decisions"]),("270","48"))
        self.assertGreater(float(early["omit_week_low"]),0)
        self.assertLess(float(late["omit_week_high"]),0)
        all_late = by["2025","all","GradientResidual"]
        self.assertLess(float(all_late["omit_week_low"]),0)
        self.assertGreater(float(all_late["omit_week_high"]),0)
