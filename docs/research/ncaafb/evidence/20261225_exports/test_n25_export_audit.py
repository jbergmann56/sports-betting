import copy
import unittest
import n25_export_audit as a

class Exports(unittest.TestCase):
    def test_original_projection_preserved(self):
        r=a.audit();self.assertEqual([(x['original_rows'],x['presentation_rows'],x['original_rows_preserved'],x['additional_presentation_rows']) for x in r['exports']],[(330,792,330,462),(300,720,300,420)])
        self.assertTrue(all(not x['presentation_is_pinned_original'] for x in r['exports']))
        self.assertEqual([x['target_rows'] for x in r['exports']],[10,0])
    def test_missing_is_not_half(self):
        self.assertEqual(a.signature({'p_win':''}),a.signature({'p_win':None}))
        self.assertNotEqual(a.signature({'p_win':''}),a.signature({'p_win':.5}))
    def test_numeric_representation_only(self):
        self.assertEqual(a.signature({'p_win':'0.25'}),a.signature({'p_win':.25}))
        with self.assertRaises(ValueError):a.signature({'p_win':'NaN'})
    def test_altered_or_deleted_probability_rejected(self):
        original=[{'event_id':'one','p_win':'.25'}]
        for changed in [[{'event_id':'one','p_win':.26}],[]]:
            with self.assertRaisesRegex(ValueError,'altered'):a.compare(original,changed)
    def test_duplicate_multiplicity_preserved(self):
        with self.assertRaises(ValueError):a.compare([{'p_win':'.25'}]*2,[{'p_win':.25}])

if __name__=='__main__':unittest.main()
