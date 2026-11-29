"""Test retryable delivery without private source files or spreadsheet dependencies."""
import csv
import json
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from gambling.betsheets.nhl import delivery as d, inline_export as ie, output_contract as oc
from xml.etree import ElementTree as ET


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.scored=self.root/'native/run/scored'
        self.scored.mkdir(parents=True)
        (self.root/'native/intake').mkdir()
        (self.root/'paste_intake').mkdir()
        for name,data in [('native/intake/board.json','[]'),('paste_intake/board.json','[]'),
                          ('paste_intake/raw.txt','synthetic'),('paste_intake/schedule.json','{}')]:
            (self.root/name).write_text(data)
        self.csv=self.scored/'all_scored_with_pnl.csv'
        fields=[k for _,k in ie.FIELDS]
        base=dict.fromkeys(fields,'')
        base.update(game='A @ B',market='ML',start_utc='2026-11-28T21:00:00Z',
                    model='Test',tier='Lean',authorized_stake_usd='0',scoring_status='RESEARCH')
        with self.csv.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
            writer.writerows([dict(base,selection='A',internal_ev='0.1'),
                              dict(base,selection='B',internal_ev='-0.1')])
        self.daily={'status':'COMPLETE_OFFLINE_RESEARCH','outputs':{self.csv.name:d.digest(self.csv)},
                    'intake':{'normalized_sha256':d.digest(self.root/'native/intake/board.json')}}
        self.receipt={'status':'COMPLETE_OFFLINE_RESEARCH','all_rows':2,'positive_rows':1,'gs_rows':0,
                      'raw_sha256':d.digest(self.root/'paste_intake/raw.txt'),
                      'schedule_sha256':d.digest(self.root/'paste_intake/schedule.json'),
                      'board_sha256':d.digest(self.root/'paste_intake/board.json')}
        d.write_new(self.root/'native/daily_receipt.json',self.daily)
        d.write_new(self.root/d.SCORING_RECEIPT,self.receipt)
        d.create_manifest(self.root,self.receipt,self.daily)
        self.original=(self.root/d.SCORING_RECEIPT).read_bytes()

    def fake_renderer(self,args,**kwargs):
        """Only an XML fixture; actual artifact_tool export is separately accepted."""
        n='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
        with zipfile.ZipFile(args[-1],'w') as z:
            z.writestr('xl/workbook.xml',f'<workbook xmlns="{n}"><sheets>'+
                       ''.join(f'<sheet name="{name}"/>' for name in ('Inline Betsheet','Inline All Scored','Grand Salami'))+
                       '</sheets></workbook>')
            headers,rows=ie.read(self.csv)
            for i,(name,fields,data) in enumerate(oc.ordered_views(headers,rows),1):
                if name=='Grand Salami' and not data:
                    fields=[('Status','Status')];data=[{'Status':'NOT SUPPLIED'}]
                matrix=[[h for h,k in fields]]+[[ie.value(k,r.get(k)) for h,k in fields] for r in data]
                root=ET.Element('worksheet',xmlns=n)
                sd=ET.SubElement(root,'sheetData')
                for r,record in enumerate(matrix,1):
                    row=ET.SubElement(sd,'row',r=str(r))
                    for j,v in enumerate(record,1):
                        if v is None:continue
                        col='';k=j
                        while k:
                            k,digit=divmod(k-1,26);col=chr(65+digit)+col
                        cell=ET.SubElement(row,'c',r=f'{col}{r}',t='n' if isinstance(v,(int,float)) else 'str')
                        ET.SubElement(cell,'v').text=str(v)
                z.writestr(f'xl/worksheets/sheet{i}.xml',ET.tostring(root))

    def test_timeout_then_success_does_not_rescore(self):
        def timeout(args,**kwargs):
            attempt=Path(args[-1]).parent
            self.assertEqual(json.loads((attempt/'started.json').read_text())['status'],'STARTED')
            self.assertFalse((attempt/'receipt.json').exists())
            raise subprocess.TimeoutExpired(args,kwargs['timeout'])
        self.assertEqual(d.deliver(self.root,1,runner=timeout),2)
        self.assertEqual((self.root/d.SCORING_RECEIPT).read_bytes(),self.original)
        self.assertFalse((self.root/'betsheet.xlsx').exists())
        self.assertEqual(d.deliver(self.root,1,runner=self.fake_renderer),0)
        self.assertTrue((self.root/'betsheet.xlsx').exists())
        self.assertEqual((self.root/d.SCORING_RECEIPT).read_bytes(),self.original)
        reports=[json.loads(p.read_text()) for p in self.root.glob('delivery_attempts/*/receipt.json')]
        self.assertEqual({r['status'] for r in reports},{'DELIVERY_FAILED','COMPLETE'})
        self.assertEqual(len(list(self.root.glob('delivery_attempts/*/started.json'))),2)
        self.assertEqual(d.deliver(self.root,1,runner=self.fake_renderer),2)

    def test_tampered_scores_fail_before_renderer(self):
        self.csv.write_text(self.csv.read_text()+'C @ D,ML,1\n')
        def forbidden(*a,**kw):self.fail('renderer called on tampered data')
        self.assertEqual(d.deliver(self.root,1,runner=forbidden),2)
        self.assertFalse((self.root/'betsheet.xlsx').exists())
        self.assertEqual((self.root/d.SCORING_RECEIPT).read_bytes(),self.original)

    def test_native_board_tamper_refused_even_if_delivery_pin_changed(self):
        board=self.root/'native/intake/board.json'
        board.write_text('[{"synthetic":1}]')
        manifest=self.root/d.PLAN
        plan=json.loads(manifest.read_text())
        plan['inputs']['native/intake/board.json']=d.digest(board)
        manifest.write_text(json.dumps(plan))
        with self.assertRaisesRegex(ValueError,'native normalized board digest'):
            d.load_verified(self.root)

    def test_unpinned_optional_diagnostic_refused(self):
        (self.scored/'comparison.csv').write_text('new,unverified\n')
        with self.assertRaisesRegex(ValueError,'coverage mismatch'):d.load_verified(self.root)

    def test_wrong_cell_with_right_counts_not_published(self):
        def corrupt(args,**kwargs):
            self.fake_renderer(args,**kwargs)
            path=Path(args[-1])
            with zipfile.ZipFile(path) as z:
                files={name:z.read(name) for name in z.namelist()}
            key='xl/worksheets/sheet1.xml'
            files[key]=files[key].replace(b'>0.1<',b'>0.2<')
            with zipfile.ZipFile(path,'w') as z:
                for name,data in files.items():z.writestr(name,data)
        self.assertEqual(d.deliver(self.root,1,runner=corrupt),2)
        self.assertFalse((self.root/'betsheet.xlsx').exists())

    def test_schema_guard(self):
        h,r=ie.read(self.csv)
        with self.assertRaisesRegex(ValueError,'required output fields'):oc.ordered_views(h[1:],r)
        with self.assertRaisesRegex(ValueError,'duplicate output'):oc.ordered_views(h,r+[r[0]])
        with self.assertRaisesRegex(ValueError,'blocked row'):oc.ordered_views(h,[dict(r[0],scoring_status='BLOCKED_TEST')])

    def test_renderer_corruption_not_published(self):
        def bad(args,**kwargs):Path(args[-1]).write_bytes(b'not an Excel file')
        self.assertEqual(d.deliver(self.root,1,runner=bad),2)
        self.assertFalse((self.root/'betsheet.xlsx').exists())


if __name__=='__main__':unittest.main()
