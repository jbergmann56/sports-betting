"""Inventory fold key types and workbook row1 text; scalar metrics excluded."""
import hashlib
import json
import re
import xml.etree.ElementTree as E
from pathlib import Path
from zipfile import ZipFile
CONFIG='df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771'
WORKBOOK='3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588'
EXPLICIT={'train_start','train_end','test_start','test_end','training_cutoff','fit_started_utc','fit_completed_utc',
 'fit_record','selection_record','split_membership','training_game_ids','holdout_game_ids','execution_id','run_id','code_version'}

def shape(obj,prefix='',depth=0):
    if depth>10:raise ValueError('depth limit')
    out=[]
    if isinstance(obj,dict):
        for k,v in obj.items():
            p=prefix+'.'+k if prefix else k
            out.append(dict(path=p,key=k,type=type(v).__name__))
            if isinstance(v,(list,dict)):out.extend(shape(v,p,depth+1))
    elif isinstance(obj,list):
        for i,v in enumerate(obj):out.extend(shape(v,prefix+f'[{i}]',depth+1))
    if len(out)>1000:raise ValueError('key limit')
    return out

def audit(config,workbook):
    c=Path(config).read_bytes();w=Path(workbook).read_bytes()
    if hashlib.sha256(c).hexdigest()!=CONFIG or hashlib.sha256(w).hexdigest()!=WORKBOOK:raise ValueError('source pin')
    folds=json.loads(c)['fold_metrics'];paths=shape(folds);keys=sorted({p['key'] for p in paths})
    if not isinstance(folds,list):raise ValueError('fold container')
    with ZipFile(workbook) as z:
        book=E.fromstring(z.read('xl/workbook.xml'));rels={r.attrib['Id']:r.attrib['Target'] for r in E.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        matches=[s for s in book.findall('{*}sheets/{*}sheet') if s.attrib['name']=='FOLD_METRICS']
        if len(matches)!=1:raise ValueError('sheet identity')
        rid=matches[0].attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
        if rels[rid].lstrip('/')!='xl/worksheets/sheet9.xml':raise ValueError('sheet member')
        b=z.read('xl/worksheets/sheet9.xml');root=E.fromstring(b);cells=root.findall('{*}sheetData/{*}row/{*}c')
        if len(cells)>20000:raise ValueError('coordinate count')
        headers=[]
        for cell in cells:
            co=cell.attrib['r'];m=re.fullmatch(r'([A-Z]+)([1-9][0-9]*)',co)
            if not m:raise ValueError('coordinate')
            if m[2]!='1':continue
            col=0
            for char in m[1]:col=col*26+ord(char)-64
            if col>52:continue
            if cell.find('{*}f') is not None or cell.attrib.get('t','n') not in ('str','inlineStr','n'):raise ValueError('header type')
            v=cell.find('{*}v');text=(v.text or '') if v is not None else ''.join(t.text or '' for t in cell.findall('.//{*}t'))
            if text:headers.append(dict(cell=co,text=text))
        if sum(len(h['text'].encode()) for h in headers)>65536:raise ValueError('header byte bound')
    return dict(config_sha256=CONFIG,workbook_sha256=WORKBOOK,fold_container='list',fold_records=len(folds),
        config_key_paths=paths,unique_fold_keys=keys,candidate_value_fields=[k for k in keys if k in {'season','n'}],
        explicit_chronology_execution_fields=[k for k in keys if k in EXPLICIT],
        workbook_sheet_xml_sha256=hashlib.sha256(b).hexdigest(),serialized_sheet_cells=len(cells),
        workbook_row1_headers=headers,workbook_layout_status='title_only_requires_new_scope',
        fold_scalar_values_read=0,workbook_later_row_values_read=0,performance_values_read=0,
        new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,
        evidence_class='fold metadata schema only; execution chronology unresolved')

def validate(config,workbook):
    a=audit(config,workbook);assert a==audit(config,workbook)
    s=shape([{'season':'DO_NOT_PUBLISH','n':123,'fit_record':{'run_id':'PRIVATE'}}])
    assert len(s)==4 and {'season','n','fit_record','run_id'}=={x['key'] for x in s}
    assert 'DO_NOT_PUBLISH' not in json.dumps(s) and 'PRIVATE' not in json.dumps(s)
    assert 'fit_record' in EXPLICIT and 'ml_brier' not in EXPLICIT
    try:shape({'a':{}},depth=11)
    except ValueError:pass
    else:raise AssertionError('depth limit')
    assert hashlib.sha256(Path(config).read_bytes()).hexdigest()==CONFIG and hashlib.sha256(Path(workbook).read_bytes()).hexdigest()==WORKBOOK
    a['tests']=dict(deterministic=True,sources_unchanged=True,scalar_exclusion=True,
        nested_schema_recognition=True,performance_not_execution=True,depth_bound=True)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1],sys.argv[2]),sort_keys=True,indent=2))
