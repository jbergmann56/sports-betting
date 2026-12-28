"""Read workbook/relationship metadata only; never read worksheet cells."""
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

PIN='3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588'
SIZE=66411
ELIGIBLE={'AUTHORITATIVE_STATUS','VALIDATION'}

def candidate(name):
    return name in ELIGIBLE

def summarize(workbook,rels):
    root=ET.fromstring(workbook)
    rr=ET.fromstring(rels)
    relations={r.attrib['Id']:r.attrib for r in rr}
    sheets=[]
    for s in root.findall('{*}sheets/{*}sheet'):
        name=s.attrib['name']
        rid=s.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
        r=relations[rid]
        if r.get('TargetMode')=='External':
            raise ValueError('external worksheet')
        sheets.append(dict(name=name,state=s.attrib.get('state','visible'),
            candidate_for_later_scoped_inspection=candidate(name)))
    if len({s['name'] for s in sheets})!=len(sheets):
        raise ValueError('duplicate sheet name')
    return dict(sheets=sheets,sheet_count=len(sheets),
        visible_sheets=sum(s['state']=='visible' for s in sheets),
        hidden_sheets=sum(s['state']!='visible' for s in sheets),
        candidate_receipt_sections=sum(candidate(s['name']) for s in sheets),
        explicit_fit_train_selection_named_sheets=sum(bool(re.search(r'fit|train|select',s['name'],re.I)) for s in sheets),
        workbook_child_elements=[x.tag.rsplit('}',1)[-1] for x in root],
        worksheet_cells_read=0,external_worksheet_relationships=0)

def audit(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN or len(raw)!=SIZE:
        raise ValueError('workbook pin')
    names=['xl/workbook.xml','xl/_rels/workbook.xml.rels']
    with ZipFile(io.BytesIO(raw)) as z:
        if any(z.namelist().count(n)!=1 for n in names):
            raise ValueError('metadata member identity')
        parts={n:z.read(n) for n in names}
    r=summarize(*(parts[n] for n in names))
    r.update(workbook_sha256=PIN,workbook_bytes=SIZE,
        metadata_member_sha256={n:hashlib.sha256(b).hexdigest() for n,b in parts.items()},
        original_fit_chronology_established=False,new_evaluation_games=0,new_fits=0,
        evidence_class='original workbook identity and sheet metadata only')
    return r

def validate(path):
    a=audit(path);assert a==audit(path)
    assert candidate('AUTHORITATIVE_STATUS') and candidate('VALIDATION')
    assert not candidate('SCORING_RULES') and not candidate('SEGMENT_EVIDENCE')
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==PIN
    a['tests']=dict(deterministic=True,source_unchanged=True,positive_name_fixtures=2,
        negative_name_fixtures=2,metadata_only=True)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1]),sort_keys=True,indent=2))
