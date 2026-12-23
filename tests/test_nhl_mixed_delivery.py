"""Verify combined delivery against real per-date manifests and snapshot receipts."""
import csv
import datetime as dt
import json
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from gambling.betsheets.nhl import delivery as d, inline_export as ie, mixed_date as md, mixed_delivery as m
from test_nhl_late_update import PASTE


class MixedDeliveryTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)
        self.root=root/'batch'
        raw=(PASTE+PASTE.replace('12/07/2026','12/08/2026')).encode()
        schedules={}
        for day in ('2026-12-07','2026-12-08'):
            path=root/(day+'.json')
            path.write_text(json.dumps({'date_ct':day}))
            schedules[day]=path
        for name in ('archive','state','accounts'):
            (root/name).touch()
        history=root/'history.csv'
        history.write_text('date,game\n2026-12-06,A\n2026-12-07,B\n')
        result=md.dispatch(raw,schedules=schedules,external_specs={},archive=root/'archive',
                    nhl_db=root/'state',accounts_db=root/'accounts',history_start='2026-12-01',
                    output=self.root,archived_csv=history,csv_only=True,runner=self.fixture)
        self.assertEqual(result['status'],'COMPLETE')

    def fixture(self,args):
        """Synthetic scores and real manifest machinery; no frozen replay claimed."""
        val=lambda key:args[args.index(key)+1]
        day=val('--date')
        root=Path(val('--output'))
        hist=root/'history'
        hist.mkdir(parents=True)
        staged=hist/'nhl.sqlite'
        csv_source=Path(val('--archived-csv'))
        with csv_source.open(newline='') as stream:
            dates=[(r['date'],) for r in csv.DictReader(stream)]
        with closing(sqlite3.connect(staged)) as db:
            db.execute('CREATE TABLE games(date TEXT)')
            db.executemany('INSERT INTO games VALUES (?)',dates)
            db.commit()
        hist_receipt=dict(status='COMPLETE_STAGED',cutoff_exclusive=day,games_before_cutoff=len(dates),
                          archived_csv_sha256=d.digest(csv_source))
        d.write_new(hist/'update_receipt.json',hist_receipt)
        d.write_new(root/'workflow_inputs.json',dict(history_receipt_sha256=d.digest(hist/'update_receipt.json'),
                                                    staged_db_sha256=d.digest(staged)))
        score=root/'scoring'
        for folder in ('native/run/scored','native/intake','native/state_snapshot','paste_intake'):
            (score/folder).mkdir(parents=True)
        for name in ('native/intake/board.json','paste_intake/board.json'):
            (score/name).write_text('[]')
        shutil.copyfile(val('--paste'),score/'paste_intake/raw.txt')
        shutil.copyfile(val('--schedule'),score/'paste_intake/schedule.json')
        snapshot=score/'native/state_snapshot/nhl.sqlite'
        shutil.copyfile(staged,snapshot)
        ledger=score/'native/run/scored/all_scored_with_pnl.csv'
        fields=[k for _,k in ie.FIELDS]
        row=dict.fromkeys(fields,'')
        start=(dt.date.fromisoformat(day)+dt.timedelta(days=1)).isoformat()+'T00:00:00Z'
        row.update(game='CBJ @ TBL',market='ML',selection='CBJ',american_odds='117',
                   start_utc=start,model='Test',tier='Lean',internal_ev='0.02',
                   authorized_stake_usd='0',scoring_status='RESEARCH',actual_cutoff='2026-11-10')
        with ledger.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=fields)
            writer.writeheader(); writer.writerow(row)
        daily=dict(status='COMPLETE_OFFLINE_RESEARCH',date=day,outputs={ledger.name:d.digest(ledger)},
                   state_snapshot_sha256={'nhl.sqlite':d.digest(snapshot)})
        receipt=dict(status='COMPLETE_OFFLINE_RESEARCH',date=day,all_rows=1,positive_rows=1,gs_rows=0,
                     quote_status='USER_PASTED_UNAUTHENTICATED',schedule_source='synthetic',
                     raw_sha256=d.digest(score/'paste_intake/raw.txt'),
                     schedule_sha256=d.digest(score/'paste_intake/schedule.json'),
                     board_sha256=d.digest(score/'paste_intake/board.json'))
        d.write_new(score/'native/daily_receipt.json',daily)
        d.write_new(score/d.SCORING_RECEIPT,receipt)
        d.create_manifest(score,receipt,daily)
        return 0

    def test_collect_and_publish_conserves_dates_and_contracts(self):
        result=m.publish(self.root)
        self.assertEqual(result['counts'],dict(all_rows=2,positive_rows=2,gs_rows=0))
        self.assertEqual(result['view']['unique_contracts'],2)
        self.assertEqual([r['slate_date'] for r in result['all_rows']],['2026-12-07','2026-12-08'])
        self.assertEqual([r['history']['games_before_cutoff'] for r in result['sources'].values()],[1,2])
        self.assertEqual(json.loads((self.root/'combined/betsheet.json').read_text()),result)
        with (self.root/'combined/all_scored.csv').open(newline='') as stream:
            self.assertEqual(list(csv.DictReader(stream)),result['all_rows'])
        with self.assertRaises(FileExistsError):
            m.publish(self.root)

    def test_tampered_native_score_blocks_combined_publication(self):
        path=self.root/'2026-12-07/scoring/native/run/scored/all_scored_with_pnl.csv'
        path.write_bytes(path.read_bytes()+b'tampered')
        with self.assertRaises(ValueError):
            m.publish(self.root)
        self.assertFalse((self.root/'combined').exists())

    def test_historical_cutoff_tampering_blocks_combination(self):
        path=self.root/'2026-12-07/history/update_receipt.json'
        data=json.loads(path.read_text())
        data['cutoff_exclusive']='2026-12-08'
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,'historical evidence mismatch'):
            m.collect(self.root)

    def test_missing_partition_rejected(self):
        path=self.root/'inputs/2026-12-08.txt'
        path.write_text('changed')
        with self.assertRaisesRegex(ValueError,'partition evidence mismatch'):
            m.collect(self.root)


if __name__ == '__main__':
    unittest.main()
