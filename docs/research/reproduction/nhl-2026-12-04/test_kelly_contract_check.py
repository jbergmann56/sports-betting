import unittest

from kelly_contract_check import HERE, CONTRACTS, local, records, check_game, outcome, coverage


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.sample = [r for r in records(local(HERE/"anchor_market_pairs.csv", CONTRACTS))
                       if r["game_id"] == "2023020327"]
        # Synthetic score consistent with this contract fixture.
        self.master = dict(game_id="2023020327",date="2023-11-28",start_time_utc="2023-11-29T00:00:00Z",
                           season_label="2023-24",away_abbr="NYI",home_abbr="NJD",
                           validation_role="development",home_goals=4,away_goals=3)

    def test_joint_contract(self):
        entry, scores = check_game(self.sample,self.master)
        self.assertEqual(scores, dict(ML=1,PL=0,OU=1))
        self.assertEqual(entry["market_count"],3)
        self.assertEqual([x["verified"] for x in coverage([(entry,scores)])],[1,1,1,0,0,0])

    def test_boundaries(self):
        self.assertEqual(outcome("PL",3,1),1)
        self.assertEqual(outcome("OU",4,2),0)
        self.assertEqual(outcome("ML",2,3),0)
        for h,a in ((2,2),(-1,3)):
            with self.assertRaises(AssertionError):
                outcome("ML",h,a)

    def test_missing_or_duplicate_market(self):
        entry,_ = check_game(self.sample[:1],self.master)
        self.assertEqual(entry["status"],"SINGLE_MARKET")
        with self.assertRaises(AssertionError):
            check_game(self.sample + self.sample[:1],self.master)

    def test_side_and_clock_controls(self):
        first = self.sample[0]
        for change in (dict(price_id=first["other_price_id"]),dict(outcome_id=""),
                       dict(side="A"),dict(other_handicap="1.5"),dict(market_id=self.sample[1]["market_id"]),
                       dict(cutoff_utc="2023-11-28T23:27:53Z"),dict(book_start_ms="0"),
                       dict(forecast_issuance="VERIFIED"),dict(replay="PASS")):
            with self.subTest(change=change), self.assertRaises(AssertionError):
                check_game([dict(first,**change),*self.sample[1:]],self.master)

    def test_mixed_response(self):
        for key in ("capture_utc","week","event_id","response_sha256","date","home","fit_through"):
            bad = [self.sample[0],dict(self.sample[1],**{key:"other"}),self.sample[2]]
            with self.subTest(key=key), self.assertRaises(AssertionError):
                check_game(bad,self.master)

    def test_wrong_master_or_outcome(self):
        for change in (dict(home_goals=2), dict(away_goals=1), dict(home_abbr="NYI"),
                       dict(season_label="2024-25"), dict(validation_role="holdout_2025")):
            with self.subTest(change=change), self.assertRaises(AssertionError):
                check_game(self.sample,dict(self.master,**change))

    def test_pl_direction(self):
        rows = [dict(r,handicap="1.5",other_handicap="-1.5") if r["market"]=="PL" else r for r in self.sample]
        with self.assertRaises(AssertionError):
            check_game(rows,self.master)
