"""Exercise mixed-date Excel delivery without requiring artifact_tool in CI."""
import json
import subprocess
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from gambling.betsheets.nhl import delivery as d, inline_export as ie, mixed_delivery as md, mixed_excel as me
from test_nhl_mixed_delivery import MixedDeliveryTests


class MixedExcelTests(MixedDeliveryTests):
    def render_fixture(self,args,**kwargs):
        """OOXML fixture; actual artifact_tool rendering is accepted separately."""
        result,_=me.verified(self.root)
        ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
        views=me.views(result)
        with zipfile.ZipFile(args[-1],'w') as z:
            z.writestr('xl/workbook.xml',f'<workbook xmlns="{ns}"><sheets>'+
                       ''.join(f'<sheet name="{name}"/>' for name,_,_ in views)+
                       '</sheets></workbook>')
            for i,(name,fields,data) in enumerate(views,1):
                if name=='Grand Salami' and not data:
                    fields=[('Status','Status')];data=[{'Status':'NOT SUPPLIED'}]
                matrix=[[h for h,k in fields]]+[[ie.value(k,r.get(k)) for h,k in fields] for r in data]
                root=ET.Element('worksheet',xmlns=ns)
                sd=ET.SubElement(root,'sheetData')
                for n,record in enumerate(matrix,1):
                    row=ET.SubElement(sd,'row',r=str(n))
                    for j,v in enumerate(record,1):
                        if v is None:continue
                        col='';k=j
                        while k:
                            k,digit=divmod(k-1,26);col=chr(65+digit)+col
                        cell=ET.SubElement(row,'c',r=f'{col}{n}',t='n' if isinstance(v,(int,float)) else 'str')
                        ET.SubElement(cell,'v').text=str(v)
                z.writestr(f'xl/worksheets/sheet{i}.xml',ET.tostring(root))

    def test_timeout_retry_and_no_overwrite(self):
        md.publish(self.root)
        combined=self.root/'combined'
        original=(combined/'receipt.json').read_bytes()
        def timeout(args,**kwargs):
            raise subprocess.TimeoutExpired(args,kwargs['timeout'])
        self.assertEqual(me.deliver(self.root,1,runner=timeout),2)
        self.assertFalse((combined/me.FILENAME).exists())
        self.assertEqual(me.deliver(self.root,1,runner=self.render_fixture),0)
        self.assertTrue((combined/me.FILENAME).is_file())
        before=(combined/me.FILENAME).read_bytes()
        self.assertEqual(me.deliver(self.root,1,runner=self.render_fixture),2)
        self.assertEqual((combined/me.FILENAME).read_bytes(),before)
        self.assertEqual((combined/'receipt.json').read_bytes(),original)
        reports=[json.loads(p.read_text()) for p in combined.glob('excel_attempts/*/receipt.json')]
        self.assertEqual(sum(r['status']=='COMPLETE' for r in reports),1)
        self.assertGreater(next(r['cells_verified'] for r in reports if r['status']=='COMPLETE'),0)

    def test_rehashed_combined_tampering_fails_before_renderer(self):
        md.publish(self.root)
        out=self.root/'combined'
        path=out/'positive_ev.csv'
        path.write_text(path.read_text().replace('0.02','0.03'))
        receipt=json.loads((out/'receipt.json').read_text())
        receipt['files'][path.name]=d.digest(path)
        (out/'receipt.json').write_text(json.dumps(receipt))
        self.assertEqual(me.deliver(self.root,1,runner=lambda *a,**kw:self.fail('renderer invoked')),2)
        self.assertFalse((out/me.FILENAME).exists())

    def test_wrong_excel_cell_refused(self):
        md.publish(self.root)
        def corrupt(args,**kwargs):
            self.render_fixture(args,**kwargs)
            path=Path(args[-1])
            with zipfile.ZipFile(path) as z:
                files={name:z.read(name) for name in z.namelist()}
            key='xl/worksheets/sheet1.xml'
            files[key]=files[key].replace(b'>0.02<',b'>0.03<')
            with zipfile.ZipFile(path,'w') as z:
                for name,data in files.items():z.writestr(name,data)
        self.assertEqual(me.deliver(self.root,1,runner=corrupt),2)
        self.assertFalse((self.root/'combined'/me.FILENAME).exists())
