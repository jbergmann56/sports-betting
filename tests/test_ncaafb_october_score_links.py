import unittest
from scripts.research.ncaafb_october_score_links import match
class OctoberTests(unittest.TestCase):
    def setUp(self):
        self.r={"test_year":"2024","week":"15","Away":"A","Home":"B","Away Line":"3","game_key":"2024|15|A|B"}
        self.t=[{"Away":"A","Home":"B","AwayScore":"10","HomeScore":"14","SourceURL":"https://example.org/score"}]
        self.a=[{"Year":"2024","Week":"15","Away":"A","Home":"B","Selection":"B","SelectedLine":"-3","AwayScore":"10","HomeScore":"14","ScoreRecovered":"True","Source":"https://example.org/score"}]
        self.f=[{"year":"2024","week":"15","Away":"A","Home":"B","Away Line":"3","Date":"2024-11-30"}]
    def test_home_selection_line_orientation(self):
        self.assertEqual(match(self.r,self.t,self.a,self.f),("reference_linked",(10.,14.)))
    def test_crossweek_rejected(self):
        self.a[0]["Week"]="14"
        self.assertEqual(match(self.r,self.t,self.a,self.f)[0],"no_exact_audit_line_week")
    def test_score_source_conflict_rejected(self):
        self.a[0]["HomeScore"]="13"
        self.assertEqual(match(self.r,self.t,self.a,self.f)[0],"audit_score_source_conflict")
    def test_feature_line_required(self):
        self.f[0]["Away Line"]="4"
        self.assertEqual(match(self.r,self.t,self.a,self.f)[0],"no_feature_identity_line")
    def test_ambiguous_pair_rejected(self):
        self.t.append({**self.t[0],"HomeScore":"13"})
        self.assertEqual(match(self.r,self.t,self.a,self.f)[0],"ambiguous_source_pair")

