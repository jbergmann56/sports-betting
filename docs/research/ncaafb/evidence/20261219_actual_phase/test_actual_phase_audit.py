import copy,shutil,tempfile,unittest
from pathlib import Path
from actual_phase_audit import compare,index,audit
def pair():
    a={"g":dict(game_id="g",season_type="postseason",week="16",away_points="")}
    c={"g":dict(game_id="g",season_type="regular",week="16",away_points="",actual_season_phase="postseason")}
    return a,c
class PhaseTests(unittest.TestCase):
    def test_explicit_phase_transform(self):
        self.assertEqual(compare(*pair()),{"season_type":1})
    def test_nonphase_change_rejected(self):
        a,c=pair();c["g"]["away_points"]="7"
        with self.assertRaises(ValueError):compare(a,c)
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):index([{"game_id":"g"},{"game_id":"g"}])
    def test_original_chain(self):
        r=audit(Path("inputs"),Path("origin"))
        self.assertEqual((r["rows"],r["targets"],r["source_responses"],r["source_events"]),(819,48,35,76))
        self.assertEqual(r["matched_score_fields"],152)
        self.assertEqual(sum(r["clock_counts"].values()),76)
        self.assertTrue(all(c["source_before_cutoff"] for c in r["clocks"]))
    def test_corrupted_source_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"inputs";shutil.copytree("inputs",p)
            (p/"espn_20261124.json").write_text("changed")
            with self.assertRaises(ValueError):audit(p,Path("origin"))
if __name__=="__main__":unittest.main()
