import copy,tempfile,unittest
from pathlib import Path
from site_composition import classify,audit
def event(neutral=True):
    return dict(competitions=[dict(neutralSite=neutral,venue=dict(id="v3"),notes=[],
        competitors=[dict(homeAway="away",team=dict(id="a",venue=dict(id="v1"))),
                     dict(homeAway="home",team=dict(id="h",venue=dict(id="v2")))])])
class SiteTests(unittest.TestCase):
    def test_unknown_preserved(self):
        self.assertEqual(classify(event("True"))["site"],"UNKNOWN")
        e=event();del e["competitions"][0]["neutralSite"]
        self.assertEqual(classify(e)["site"],"UNKNOWN")
    def test_no_cfp_inference(self):
        e=event();e["competitions"][0]["notes"]=[dict(type="event",headline="Orange Bowl")]
        self.assertEqual(classify(e)["note_class"],"BOWL_LABEL_ONLY")
        e["competitions"][0]["notes"][0]["headline"]="College Football Playoff First Round"
        self.assertEqual(classify(e)["note_class"],"EXPLICIT_CFP")
    def test_venue_does_not_change_site(self):
        e=event();e["competitions"][0]["venue"]["id"]="v2"
        r=classify(e);self.assertEqual((r["site"],r["venue_match"]),("NEUTRAL","HOME_TEAM_VENUE"))
    def test_bad_orientation(self):
        e=event();e["competitions"][0]["competitors"][1]["homeAway"]="away"
        with self.assertRaises(ValueError):classify(e)
    def test_original_population(self):
        r=audit(Path("recovered"))
        self.assertEqual(r["orientation_matches"],119)
        self.assertEqual(r["unknown_site"],0)
        self.assertEqual(r["groups"]["site"]["NEUTRAL"]["n"],108)
        self.assertEqual(r["groups"]["site"]["NON_NEUTRAL"]["n"],11)
    def test_changed_data(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"holdout.csv").write_text("changed")
            with self.assertRaises(ValueError):audit(p)
if __name__=="__main__":unittest.main()
