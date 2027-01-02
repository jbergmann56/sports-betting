"""Bounded authority fields only; validation performance values excluded."""
import hashlib
import json
import re
import xml.etree.ElementTree as E
from pathlib import Path
from zipfile import ZipFile
from nba_frozen_fit_provenance import FIELDS
PIN='3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588'
ALLOW={5:('Model version','model_version'),6:('Effective date','effective_date'),
7:('Data authority','data_authority'),8:('Data SHA256','data_sha256'),
9:('Development physical games','development_games'),10:('Chronological OOS development games','chronological_oos_games'),
11:('2024/25 validation games','holdout_games')}

def text(c):
    if c is None:return ''
    if c.find('{*}f') is not None or c.attrib.get('t','n') not in ('n','str','inlineStr'):
        raise ValueError('formula or unsupported cell type')
    v=c.find('{*}v')
    return (v.text or '') if v is not None else ''.join(t.text or '' for t in c.findall('.//{*}t'))

def norm(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')

def cells(raw):
    root=E.fromstring(raw);cc=root.findall('{*}sheetData/{*}row/{*}c')
    if len(cc)>2200:raise ValueError('cell count')
    result={}
    for c in cc:
        co=c.attrib['r'];m=re.fullmatch(r'([A-K])([1-9][0-9]*)',co)
        if not m or int(m[2])>200 or co in result:raise ValueError('coordinate bound/duplicate')
        result[co]=c
    return root,result

def audit(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError('source pin')
    out={};authority={}
    with ZipFile(path) as z:
        for name,n in [('AUTHORITATIVE_STATUS','xl/worksheets/sheet1.xml'),('VALIDATION','xl/worksheets/sheet3.xml')]:
            part=z.read(n);root,cc=cells(part)
            labels={i:text(cc.get('A'+str(i))) for i in range(1,41)}
            hits={f:[i for i,v in labels.items() if norm(v)==f] for f in FIELDS}
            out[name]=dict(xml_sha256=hashlib.sha256(part).hexdigest(),dimension_present=root.find('{*}dimension') is not None,
                serialized_cell_elements=len(cc),max_row=max(int(re.search(r'\d+',co).group()) for co in cc),
                nonempty_a1_a40_labels=sum(bool(v) for v in labels.values()),provenance_label_rows=hits,
                formula_elements=len(root.findall('.//{*}f')),performance_value_cells_read=0)
            if name=='AUTHORITATIVE_STATUS':
                for row,(label,key) in ALLOW.items():
                    if labels[row]!=label:raise ValueError('allowed label changed')
                    value=text(cc.get('B'+str(row)))
                    authority[key]=int(value) if key.endswith('_games') else value
    return dict(workbook_sha256=PIN,sheet_scans=out,selected_authority=authority,
        authority_value_cells_read=7,validation_value_cells_read=0,
        explicit_execution_receipt_recovered=False,split_membership_verified=False,
        new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,
        evidence_class='bounded workbook authority declarations; chronology unresolved')

def validate(path):
    a=audit(path);assert a==audit(path)
    assert norm('Fit completed UTC')=='fit_completed_utc'
    assert norm('Split membership')=='split_membership'
    for xml in ['<c t="s"><v>0</v></c>','<c><f>1+1</f><v>2</v></c>']:
        try:text(E.fromstring(xml))
        except ValueError:pass
        else:raise AssertionError('unsafe type')
    assert norm('Effective date') not in FIELDS
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==PIN
    a['tests']=dict(deterministic=True,source_unchanged=True,positive_field_fixtures=2,
        rejected_cell_type_fixtures=2,effective_date_not_fit=True)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1]),sort_keys=True,indent=2))
