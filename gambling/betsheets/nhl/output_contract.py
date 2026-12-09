"""Validate the NHL delivery contract and read-only workbook content.

No forecast calculation. The verified CSV is the authority for all views.
"""
import datetime as dt
import math
import re
import zipfile
from xml.etree import ElementTree as ET
from . import inline_export as ie

NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def ordered_views(headers, rows):
    required={k for _,k in ie.FIELDS}
    if not required.issubset(headers) or len(headers)!=len(set(headers)):
        raise ValueError('missing or duplicate required output fields')
    seen=set()
    def order(r):
        t=dt.datetime.fromisoformat(r['start_utc'].replace('Z','+00:00'))
        if t.tzinfo is None:raise ValueError('missing start timezone')
        return t,r['game'],r['market'],r['selection'],r['model']
    for r in rows:
        for k in required:
            if k not in r or r[k] is None:raise ValueError('ragged scoring row')
        key=tuple(r[k] for k in ('game','market','selection','line','american_odds','model'))
        if key in seen:raise ValueError('duplicate output record')
        seen.add(key)
        for k in required & ie.NUMBER:
            if r[k]=='' :continue
            if not math.isfinite(float(r[k])):raise ValueError('nonfinite output: '+k)
        if float(r['authorized_stake_usd'])!=0:raise ValueError('unexpected authorization')
        if r['scoring_status'].startswith('BLOCKED_') and any(r[k]!='' for k in ('internal_ev','p_win','p_push','full_kelly_diagnostic','adjusted_kelly')):
            raise ValueError('blocked row has forecast values')
    rows=sorted(rows,key=order)
    return [('Inline Betsheet',ie.FIELDS,[r for r in rows if r['internal_ev']!='' and float(r['internal_ev'])>0]),
            ('Inline All Scored',ie.FIELDS,rows),
            ('Grand Salami',ie.FIELDS,[r for r in rows if r['market'].startswith('GS ')])]

def colnum(addr):
    letters=re.fullmatch(r'([A-Z]+)[1-9][0-9]*',addr)
    if not letters:raise ValueError('invalid cell address')
    n=0
    for c in letters[1]:n=n*26+ord(c)-64
    return n-1

def cell_value(c,shared):
    if c.find('m:f',NS) is not None:raise ValueError('unexpected formula in exported score')
    typ=c.get('t','n')
    if typ=='e':raise ValueError('spreadsheet error')
    v=c.find('m:v',NS)
    if typ=='inlineStr':
        return ''.join(t.text or '' for t in c.findall('.//m:t',NS))
    if v is None or v.text is None:return None
    if typ=='s':return shared[int(v.text)]
    if typ=='n':return float(v.text)
    if typ=='str':return v.text
    raise ValueError('unsupported score cell type: '+typ)

def verify(path,headers,rows):
    return verify_views(path,ordered_views(headers,rows))


def verify_views(path, views):
    """Verify explicitly ordered workbook views using the native cell contract."""
    checked=0
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:raise ValueError('workbook CRC failure')
        book=ET.fromstring(z.read('xl/workbook.xml'))
        names=[n.get('name') for n in book.findall('m:sheets/m:sheet',NS)]
        if names[:len(views)]!=[name for name,_,_ in views]:raise ValueError('standard views missing')
        shared=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            shared=[''.join(t.text or '' for t in si.findall('.//m:t',NS))
                    for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS)]
        for i,(name,fields,data) in enumerate(views,1):
            if name=='Grand Salami' and not data:fields=[('Status','Status')];data=[{'Status':'NOT SUPPLIED'}]
            expected=[[h for h,k in fields]]+[[ie.value(k,r.get(k)) for h,k in fields] for r in data]
            root=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
            actual={}
            for row in root.findall('m:sheetData/m:row',NS):
                number=int(row.get('r'))
                for cell in row.findall('m:c',NS):
                    v=cell_value(cell,shared)
                    if v is None:continue
                    j=colnum(cell.get('r'))
                    if (number,j) in actual:raise ValueError('duplicate populated cell')
                    actual[number,j]=v
            for n,rr in enumerate(expected,1):
                for j,want in enumerate(rr):
                    got=actual.pop((n,j),None)
                    if isinstance(want,(float,int)):
                        ok=isinstance(got,(float,int)) and math.isclose(want,got,rel_tol=1e-14,abs_tol=1e-15)
                    else:ok=got==want
                    if not ok:raise ValueError(f'workbook value mismatch: {name} row {n} column {j+1}')
                    checked+=1
            if actual:raise ValueError('unexpected populated workbook cells: '+name)
    return checked
