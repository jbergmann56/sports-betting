import unittest
from scripts.research.ncaafb_score_provenance import bind_overlay, overlay_score
class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.row={"year":"2024","week":"2","Away":"A","Home":"B","Away Line":"3"}
        self.forecast={"game_key":"2024|2|A|B","Away Line":"3"}
        self.link={"source_row":"2","source_year":"2024","source_week":"2","source_away":"A","source_home":"B","espn_id":"1","verified_away_score":"10","verified_home_score":"14"}
    def test_source_order_must_bind(self):
        with self.assertRaises(ValueError):
            bind_overlay([self.row],[{**self.row,"Home":"C"}],[self.link])
    def test_duplicate_mapping_rejected(self):
        with self.assertRaises(ValueError):
            bind_overlay([self.row],[self.row],[self.link,self.link])
    def test_all_matching_rows_required(self):
        self.assertEqual(overlay_score([self.row,self.row],self.forecast,{0:self.link})[0],"incomplete_mapping")
    def test_event_ambiguity_retained(self):
        links={0:self.link,1:{**self.link,"espn_id":"2"}}
        self.assertEqual(overlay_score([self.row,self.row],self.forecast,links)[0],"ambiguous_fixture_or_score")
    def test_bound_link_supplies_score(self):
        self.assertEqual(overlay_score([self.row],self.forecast,{0:self.link}),("linked",(10.,14.)))

