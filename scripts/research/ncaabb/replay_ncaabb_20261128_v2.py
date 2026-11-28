"""Replay trusted November 28 research archive. Never use untrusted joblib files."""
import argparse,csv,hashlib,io,json,shutil,subprocess,sys
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
SHA='2759964410cbc9ae10556b03e949bd3890a52a22dbd9369dd1fba1fc472a6931'
FINAL='NCAABB_BETSHEET_20261128_FINAL_RESEARCH.xlsx'
def digest(b): return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def extract(z,root,manifest):
    require(z.testzip() is None,'Corrupt archive')
    names=z.namelist(); require(len(names)==len(set(names)),'Duplicate archive member')
    for n in names:
        p=PurePosixPath(n); require(not p.is_absolute() and '..' not in p.parts and '\\' not in n and ':' not in n,'Unsafe archive path')
    for n,m in manifest.items():
        b=z.read(n); require(len(b)==m['bytes'] and digest(b)==m['sha256'],'Checksum mismatch: '+n)
    z.extractall(root)
def compare(a,b,exclude=()):
    def load(p):
        with p.open(newline='',encoding='utf-8-sig') as f:
            r=csv.DictReader(f); return r.fieldnames,list(r)
    ah,ar=load(a); bh,br=load(b)
    require(ah==bh and len(ar)==len(br),'Schema/rows mismatch: '+a.name)
    for i,(x,y) in enumerate(zip(ar,br),2):
        for k in ah:
            if k not in exclude: require(x[k]==y[k],f'{a.name}:{i}:{k} differs')
    return {'rows':len(ar),'compared_fields':len(ah)-len(exclude),'excluded':list(exclude)}
def replay(archive,dest):
    from enrich_historical_tiers import enrich
    from validate_research_betsheet_xml import validate, read_sheets
    from artifact_tool import Blob,SpreadsheetFile
    require(digest(archive.read_bytes())==SHA,'Unexpected handoff SHA256')
    dest.mkdir(parents=True,exist_ok=False)
    h=dest/'handoff'; root=dest/'replay'
    with ZipFile(archive) as z:
        outer=json.loads(z.read('FINAL_MANIFEST.json')); extract(z,h,outer)
    with ZipFile(h/'original/NCAABB_20261128_MODELDATA_TRANSFER.zip') as z:
        inner={v['path']:v for v in json.loads(z.read('TRANSFER_MANIFEST.json'))['files']}; extract(z,root,inner)
    shutil.copytree(h/'overlay',root,dirs_exist_ok=True)
    r=root/'run28'; exp=h/'outputs'; stage=root/'stage'
    shutil.copytree(r/'research_adapter',stage/'code')
    model=r/'legacy_models/ncaabb_v4/NCAABB_V4_PRODUCTION_CANDIDATE.joblib'
    (stage/'models').mkdir(); shutil.copy2(model,stage/'models'/model.name)
    feature_hash=digest((r/'inputs.csv').read_bytes())
    files=['research_v4.csv','trank_baseline.csv','all_contracts.csv','positive_snapshot.csv']
    for n in ['inputs.csv',*files,'research_v5_predictions.csv','research_v5_opportunities.csv']: (r/n).unlink()
    def run(*args): subprocess.run([sys.executable,*map(str,args)],cwd=root,check=True)
    run(r/'prepare_portable.py'); require(digest((r/'inputs.csv').read_bytes())==feature_hash,'Feature parity failed')
    run(r/'research_adapter/score_ncaabb_v4.py',r/'inputs.csv','--model',model,'--output',r/'research_v4.csv')
    run(r/'v5/score_ncaabb_v5_research_portable.py',r/'inputs.csv','--v4-root',stage,'--prediction-output',r/'research_v5_predictions.csv','--opportunity-output',r/'research_v5_opportunities.csv','--snapshot-id','NOV28_RECONSTRUCTED_RESEARCH')
    run(r/'trank_join_portable.py'); run(r/'build_trank_portable.py')
    for n in files: require((r/n).read_bytes()==(exp/n).read_bytes(),'Byte parity failed: '+n)
    v5p=compare(r/'research_v5_predictions.csv',exp/'research_v5_predictions.csv',('scored_timestamp_utc',)); v5o=compare(r/'research_v5_opportunities.csv',exp/'research_v5_opportunities.csv')
    tier=root/'tier_enriched.xlsx'; coverage=enrich(root/'NCAABB_BETSHEET_20261128_CERTIFIED_REPLAY.xlsx',root/'dependencies/historical_tier_audit.csv',tier)
    require(coverage=={'All contracts':514,'Positive snapshot':44},'Historical coverage changed')
    audit=json.loads((h/'evidence/NCAABB_20261128_ATTRIBUTION_AUDIT.json').read_text())
    w=SpreadsheetFile.import_xlsx(Blob.load(str(tier))); s=w.worksheets.add('Attribution limitations')
    s.get_range('A1:C9').values=[['Evidence','Value','Interpretation'],['V4 Frozen',audit['model_versions']['NCAABB_V4_FROZEN'],'Historical exact production recommendation matches'],['V4 Through2025',audit['model_versions']['NCAABB_V4_THROUGH2025'],'Historical exact production recommendation matches'],['Total matches',audit['exact_production_matches'],'Not a count of settled wagers or a P&L estimate'],['Exact segment attribution','Unavailable','No actual P&L assigned to current contracts'],['V5 Adjusted Kelly','Unavailable','V5.1 research reconstruction not substituted'],['Timing','Unverified','All current rows are research only; no staking authorization'],['Database integration','Out of scope','Separate plan'],['Evidence source','NCAABB_20261128_ATTRIBUTION_AUDIT.json','Private aggregate attribution audit; no wager-level exports']]
    s.get_range('A1:C1').format={'fill':'#16324F','font':{'bold':True,'color':'#FFFFFF'}}
    for c,width in [('A',30),('B',27),('C',62)]: s.get_range(f'{c}:{c}').format.column_width=width
    s.get_range('A2:C9').format.wrap_text=True; s.get_range('A2:C9').format.row_height=30; s.freeze_panes.freeze_rows(1)
    final=root/FINAL; SpreadsheetFile.export_xlsx(w).save(str(final)); report=validate(final)
    widths={'All contracts':32,'Positive snapshot':32,'Attribution limitations':3}
    orig=read_sheets(exp/FINAL,widths); regen=read_sheets(final,widths); counts={}
    for name in widths:
        a,b=orig[name],regen[name]
        require(len(a)==len(b),'Row count mismatch: '+name)
        for x,y in zip(a,b):
            require(len(x)==len(y),'Width mismatch: '+name)
            for i,j in zip(x,y): require(i==j or (isinstance(i,(int,float)) and isinstance(j,(int,float)) and abs(i-j)<1e-10),f'{name}: {i!r} != {j!r}')
        counts[name]=sum(map(len,a))
    report.update(outer_checksums=len(outer),inner_checksums=len(inner),byte_parity=['inputs.csv',*files],v5_predictions=v5p,v5_opportunities=v5o,coverage=coverage,workbook_cells_matched=counts,database='OUT_OF_SCOPE')
    (dest/'replay_report.json').write_text(json.dumps(report,indent=2)+'\n'); return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('archive',type=Path); p.add_argument('new_directory',type=Path); a=p.parse_args(); print(json.dumps(replay(a.archive.resolve(),a.new_directory.resolve()),indent=2))
