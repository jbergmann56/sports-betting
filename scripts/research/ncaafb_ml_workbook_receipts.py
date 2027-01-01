"""Inspect a pinned model-summary workbook; no fit, rescore or execution inference."""
import json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile
import openpyxl
PIN='e523c7f461eca598a67066bf15606bdf0ea14d51117e83ef69193fb59bbf0223'
PATH='workbook4_originals/Gambling/NCAAFB_ML_MODEL_FINAL_2023_INCLUDED.xlsx'
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
MARKERS={'sourcegameid','gameid','eventid','quoteid','trainindex','trainingindex','calibrationindex','holdoutindex','featurecutoffutc','executedatutc'}
def norm(v):return ''.join(c.lower() for c in str(v) if c.isalnum())
def archive_info(path):
    with ZipFile(path) as z:
        names=z.namelist();core='docProps/core.xml' in names
        return {'members':names,'core_properties_present':core,'stored_core_created':None if not core else ET.fromstring(z.read('docProps/core.xml')).findtext('{http://purl.org/dc/terms/}created'),
                'formula_elements':sum(len(ET.fromstring(z.read(n)).findall('.//s:f',NS)) for n in names if n.startswith('xl/worksheets/') and n.endswith('.xml')),
                'vba_members':sum('vbaproject' in n.lower() for n in names),'embedded_members':sum('embeddings/' in n for n in names)}
def inspect(w):
    sheets=[];markers=[]
    for s in w:
        nonblank=0;formulas=0
        for row in s:
            for c in row:
                if c.value is not None:
                    nonblank+=1;formulas+=c.data_type=='f'
                    if norm(c.value) in MARKERS:markers.append({'sheet':s.title,'coordinate':c.coordinate,'marker':norm(c.value)})
        sheets.append({'name':s.title,'max_row':s.max_row,'max_column':s.max_column,'state':s.sheet_state,'nonblank_cells':nonblank,'formulas':formulas})
    spec=w['Model Spec'];cal=w['Calibration'];tier=w['Tier Validation'];pool=w['Pooled Summary']
    claims=[{'season':tier.cell(r,1).value,'tier_b_n':tier.cell(r,2).value,'tier_b_wins':tier.cell(r,3).value,'tier_a_n':tier.cell(r,5).value,'tier_a_wins':tier.cell(r,6).value,'tier_a_plus_n':tier.cell(r,8).value,'tier_a_plus_wins':tier.cell(r,9).value,'provenance_label':tier.cell(r,11).value} for r in range(2,8)]
    calibration=[{'season':cal.cell(r,1).value,'tier_a_n':cal.cell(r,2).value,'average_market_probability_claim':cal.cell(r,3).value,'win_fraction_claim':cal.cell(r,4).value,'mle_uplift_claim':cal.cell(r,5).value} for r in range(2,8)]
    pooled=[{'label':pool.cell(r,1).value,'n':pool.cell(r,2).value,'wins':pool.cell(r,3).value} for r in [2,3]]
    selected=[r for r in claims if r['season'] in [2022,2023,2024,2025]]
    observed=[r for r in selected if r['season']!=2023]
    checks={'pooled_n_matches':sum(r['tier_a_n'] for r in selected)==pooled[0]['n'],'pooled_wins_matches':sum(r['tier_a_wins'] for r in selected)==pooled[0]['wins'],
            'observed_n_matches':sum(r['tier_a_n'] for r in observed)==pooled[1]['n'],'observed_wins_matches':sum(r['tier_a_wins'] for r in observed)==pooled[1]['wins'],
            'calibration_counts_match':all(c['season']==t['season'] and c['tier_a_n']==t['tier_a_n'] for c,t in zip(calibration,claims))}
    return {'sheets':sheets,'defined_names':list(w.defined_names),'external_links':len(w._external_links),'membership_header_markers':markers,
            'source_master_claim':spec['B2'].value,'reconstruction_claim':spec['B3'].value,'probability_anchor_claim':spec['B4'].value,'uplift_equation_claim':spec['B8'].value,
            'tier_counts_claims':claims,'calibration_claims':calibration,'calibration_decision_claims':{'uplift':cal['B10'].value,'reason':cal['B11'].value,'old_uplift_status':cal['B12'].value},
            'pooled_counts_claims':pooled,'summary_arithmetic_checks':checks}
def run(path=PATH):
    b=Path(path).read_bytes();h=hashlib.sha256(b).hexdigest()
    if h!=PIN:raise ValueError('workbook hash mismatch')
    w=openpyxl.load_workbook(path,data_only=False)
    try:result=inspect(w)
    finally:w.close()
    from scripts.research.ncaafb_master_2023_crosswalk import load_pinned,SOURCES
    rows,master=load_pinned(*SOURCES['authoritative'])
    master_gap={'master':master,'rows':len(rows),'nonblank':{f:sum(bool(r[f]) for r in rows) for f in ['Away Odds','Home Odds','Away Est %','Away % Diff']},'interpretation':'referenced master contains no row-level 2023 ML prices/probabilities; summary reconstruction inputs/producer remain missing'}
    return {'reference_master_gap':master_gap,'source':{'filename':Path(path).name,'bytes':len(b),'sha256':h,'library_saved_at':'2026-09-11T19:13:20.705563Z'},'night':'2026-12-31','slot':'04:00 January1',
            'archive':archive_info(path),**result,'classification':'recovered original saved model-summary export,not execution or game-level membership evidence','execution_verified':False,'independent_pregame_timing_verified':False,'authority_changed':False}
if __name__=='__main__':
    r=run();Path('docs/research/ncaafb/evidence/ml_workbook_receipts_20270101_0400.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['sheets','archive','membership_header_markers','summary_arithmetic_checks']},indent=2))
