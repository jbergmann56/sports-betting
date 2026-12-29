"""Offline crosswalks plus deliberately invalid metadata."""
from collections import Counter
import unittest

from track_chronology import HERE, ROLES, conditions, expected, local, read, records


class TrackChronology(unittest.TestCase):
    def test_complete_archive_keys(self):
        archive = records(local(HERE/"track_chronology_archive.csv",
            "803f892688d0cdd565b801a2142e46ef62d2e8ffd8ab7cc1f53190efa8d4c439"))
        summary = records(local(HERE/"track_chronology_summary.csv",
            "e0c235b32e63973a9a1c7701b43a270a9e14c46c851b9784ae788aea5cafd591"))
        quotes = read("edition_market_pairs")
        keys = {(r["game_id"],r["market"]+"_outcome") for r in quotes}
        keys.update((r["game_id"],r["market"]+"_price") for r in quotes if r["price_source_row"])
        self.assertCountEqual([(r["game_id"],r["track"]) for r in archive],list(keys))
        self.assertEqual(len(archive),682)
        self.assertEqual(len(summary),18)
        totals = Counter()
        for r in summary:
            y = int(r["year"])
            totals[y]+=int(r["all_rows"])
            self.assertEqual(r["stage"],ROLES[y])
            self.assertEqual(int(r["archived_rows"]),sum(d["season_end"]==r["year"] and
                             d["track"]==r["track"] for d in archive))
        self.assertEqual(totals,{2023:5102,2024:4200,2025:4302})
        for r in archive:
            y = int(r["game_id"][:4])+1
            self.assertEqual(int(r["selection_season"]),int(y==2023))
            self.assertEqual(r["evaluation_status"],ROLES[y])
            self.assertEqual(r["feature_cutoff_exclusive"],r["date"])
            self.assertLess(max(r["away_history_through"],r["home_history_through"]),r["date"])
            self.assertEqual((r["issuance"],r["replay"]),("UNVERIFIED","BLOCKED"))
            for k in ("prediction_fit_through_season","base_fit_through_season","base_calibration_through_season"):
                self.assertEqual(int(r[k]),y-1)
        for gate,counts in (("structural_candidate",{2023:31,2024:155,2025:174}),
                            ("common_candidate",{2023:28,2024:145,2025:173}),
                            ("price_candidate",{2025:12})):
            matched = {(r["game_id"],r["market"]) for r in quotes if r[gate]=="1"}
            self.assertEqual(Counter(int(gid[:4])+1 for gid,_ in matched),counts)

    def test_reject_future_metadata_and_wrong_sides(self):
        r = dict(track="OU_price",validation_role="holdout_2025",evaluation_status="2025 final test",
            champion_schema_selected_in="2023",base_fit_through_season="2024",
            base_calibration_through_season="2024",prediction_fit_through_season="2024",
            date="2024-10-08",feature_cutoff_exclusive="2024-10-08",srs_input_regime="previous_season",
            analysis_week="1",home_srs_source_season="2024",away_srs_source_season="2024",
            home_history_through="",away_history_through="",champion_schema="0",total_source="Workbook",
            total_snapshot="capture_time_unknown",home_price="-110",away_price="+100",over_price="-110",
            under_price="+100",line="6",total_line="6")
        conditions(r,2025)
        for k,v in (("away_history_through",r["date"]),("base_fit_through_season","2025"),
                    ("prediction_fit_through_season","2025"),("base_calibration_through_season","2025"),
                    ("champion_schema_selected_in","2024"),("line","6.5"),("home_price","+100")):
            with self.assertRaises(AssertionError):
                conditions(dict(r,**{k:v}),2025)
        self.assertEqual(expected(dict(ml_eligible="0",pl_eligible="0",over_roi_eligible="1",under_roi_eligible="1")),
                         {"ML_outcome","PL_outcome","OU_outcome","OU_price"})
