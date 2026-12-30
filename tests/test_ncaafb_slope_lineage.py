import unittest,tempfile
from pathlib import Path
from scripts.research.ncaafb_slope_lineage import match_cell,read_rows

def row(**kw):
    return dict(dict(year='2024',week='13',Away='A',Home='H',**{'Away Line':'3','Away SRS':'1','Home SRS':'2','Spread Diff':'-2','Away Slope':'1','Home Slope':'0'}),**kw)
def cell():return dict(identity=['2024','2024|13|A|H','Away',3,-1,-2],archived_p_min=.5,archived_p_max=.6,distinct_probabilities=2)
class LineageTests(unittest.TestCase):
    def test_original_utf8_bom_preserves_year_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.csv';p.write_text('year,week\n2024,13\n',encoding='utf-8-sig')
            self.assertEqual(read_rows(p)[0]['year'],'2024')
    def test_two_source_rows_do_not_create_probability_binding(self):
        r=match_cell(cell(),[row(),row(**{'Away Slope':'2'})]);self.assertEqual(r['distinct_stored_slope_pairs'],2)
        self.assertEqual(r['pairwise_candidate_edges'],4);self.assertTrue(r['p_to_slope_binding'].startswith('UNRESOLVED'))
    def test_duplicate_source_rows_keep_one_slope_pair(self):
        r=match_cell(cell(),[row(),row()]);self.assertEqual(r['matching_source_rows'],2);self.assertEqual(r['distinct_stored_slope_pairs'],1)
    def test_wrong_quote_or_team_does_not_match(self):
        r=match_cell(cell(),[row(**{'Away Line':'4'}),row(Away='Other')]);self.assertEqual(r['matching_source_rows'],0)
    def test_missing_nonfinite_slopes_are_excluded(self):
        r=match_cell(cell(),[row(**{'Away Slope':''}),row(**{'Home Slope':'nan'}),row()]);self.assertEqual(r['matching_source_rows'],1)
if __name__=='__main__':unittest.main()
