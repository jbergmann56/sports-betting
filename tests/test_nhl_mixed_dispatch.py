import csv
import json
import tempfile
import unittest
from pathlib import Path
from gambling.betsheets.nhl.mixed_date import dispatch
from test_nhl_late_update import PASTE, GS


class MixedDispatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        self.raw = (PASTE.replace('12/07/2026','12/08/2026')+GS+PASTE).encode()
        self.schedules = {}
        for day in ('2026-12-07','2026-12-08'):
            path = root/(day+'.json')
            path.write_text(json.dumps({'date_ct':day}))
            self.schedules[day] = path
        for name in ('archive','state','accounts','baseline','history'):
            (root/name).touch()
        (root/'history').write_text('date,game\n2026-12-06,A\n2026-12-07,B\n2026-12-08,C\n')
        self.kw = dict(schedules=self.schedules,external_specs={'2026-12-08':[root/'baseline']},
                       archive=root/'archive',nhl_db=root/'state',accounts_db=root/'accounts',
                       history_start='2026-10-01',output=root/'out',archived_csv=root/'history',
                       csv_only=True,allow_partial=True)

    def test_independent_date_dispatch_and_provenance(self):
        calls=[]
        def runner(args):
            calls.append(args)
            return 0
        result=dispatch(self.raw,**self.kw,runner=runner)
        self.assertEqual(result['status'],'COMPLETE')
        self.assertFalse(result['combined_delivery'])
        self.assertEqual(len(calls),2)
        for args,day in zip(calls,('2026-12-07','2026-12-08')):
            self.assertEqual(args[args.index('--date')+1],day)
            self.assertEqual(Path(args[args.index('--output')+1]),self.root/'out'/day)
            self.assertEqual(Path(args[args.index('--schedule')+1]),self.schedules[day])
            self.assertIn('--allow-partial',args)
            self.assertIn('--csv-only',args)
            self.assertEqual(result['dates'][day]['history_cutoff_exclusive'],day)
        for args,expected in zip(calls,(['A'],['A','B'])):
            with Path(args[args.index('--archived-csv')+1]).open(newline='') as stream:
                self.assertEqual([r['game'] for r in csv.DictReader(stream)],expected)
        self.assertNotIn('--external-spec',calls[0])
        self.assertIn('--external-spec',calls[1])
        self.assertEqual((self.root/'out/inputs/2026-12-07.txt').read_bytes(),(GS+PASTE).encode())
        self.assertEqual((self.root/'out/raw.txt').read_bytes(),self.raw)

    def test_failed_date_does_not_discard_other_date(self):
        calls=[]
        def runner(args):
            calls.append(args)
            if len(calls)==1: raise ValueError('fixture failure')
            return 0
        result=dispatch(self.raw,**self.kw,runner=runner)
        self.assertEqual(result['status'],'PARTIAL_OR_FAILED')
        self.assertEqual(result['dates']['2026-12-07']['status'],'FAILED')
        self.assertEqual(result['dates']['2026-12-08']['status'],'COMPLETE')
        self.assertEqual(json.loads((self.root/'out/dispatch_receipt.json').read_text()),result)

    def test_no_prior_history_rejected_before_writing(self):
        (self.root/'history').write_text('date,game\n2026-12-07,B\n')
        with self.assertRaisesRegex(ValueError,'no historical CSV rows'):
            dispatch(self.raw,**self.kw,runner=lambda _:self.fail('runner called'))
        self.assertFalse((self.root/'out').exists())

    def test_mismatched_schedule_rejected_before_writing(self):
        self.schedules['2026-12-07']=self.schedules['2026-12-08']
        with self.assertRaisesRegex(ValueError,'schedule date'):
            dispatch(self.raw,**self.kw,runner=lambda _:self.fail('runner called'))
        self.assertFalse((self.root/'out').exists())


if __name__ == '__main__':
    unittest.main()
