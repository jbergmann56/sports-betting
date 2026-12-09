"""Reconcile the 19 reviewed research tables from the pinned Nov 28 history archive.

Evidence-only staging. Existing history, releases and accounts remain untouched.
"""
import argparse
import hashlib
import json
import sqlite3
from pathlib import Path
from .store import open_store, ModelDataError

SOURCE_SHA = '9a1989e736f310a697c21affd339e5bdd384b0da3d03cf09596a4115144f2e9d'
TABLES = ('external_baseline_comparisons','external_forecast_scope','external_forecasts','external_model_registry','nba_forward_forecast_snapshots','nba_forward_primary_games','ncaabb_external_all_models_primary','ncaabb_external_baseline_contracts','ncaabb_external_baseline_observations','ncaabb_external_baseline_registry','ncaabb_external_forecasts','ncaabb_external_pair_primary','ncaafb_comparison_diagnostics','ncaafb_finalization_audit','nfl_champion_contract_coverage','nfl_external_forecast_snapshots','nfl_external_forecasts','nfl_model_pair_comparisons','nfl_research_model_releases')
LABEL = 'archive-20261128-'+SOURCE_SHA[:12]

def canonical(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)

def stage(store, source):
    source=Path(source).resolve()
    if hashlib.sha256(source.read_bytes()).hexdigest()!=SOURCE_SHA:
        raise ModelDataError('Frozen SQLite SHA-256 mismatch')
    report={'source_sha256':SOURCE_SHA,'status':'STAGED_RESEARCH_ONLY','production_authority':False,'tables':[], 'conflicts':[], 'missing_dependencies':[]}
    with sqlite3.connect(source.as_uri()+'?mode=ro',uri=True) as src, store.tx():
        for table in TABLES:
            cur=src.execute(f'SELECT * FROM "{table}"')
            cols=[d[0] for d in cur.description]
            records=[dict(zip(cols,row)) for row in cur]
            records.sort(key=canonical)
            data=canonical(records).encode('utf-8')
            ds='archive/research/'+table
            sport=next((s for s in ('NBA','NCAABB','NCAAFB','NFL') if table.startswith(s.lower()+'_')),None)
            sha=hashlib.sha256(data).hexdigest()
            existed=store.fetchone('SELECT sha256 FROM md_source_files WHERE sha256=?',(sha,)) is not None
            old=store.fetchone('SELECT version_id FROM md_dataset_versions WHERE dataset_id=? AND version_label=?',(ds,LABEL))
            store.register_source(data,table+'.json','MODEL_INTERNAL',f'Frozen SQLite {SOURCE_SHA}; table {table}; typed JSON rows sorted deterministically; original archive retained','archive-reconcile')
            store.ensure_dataset(ds,'reference',sport,'Archived research evidence only; no new authority')
            vid=store.import_version(ds,LABEL,sha,'json','archive-reconcile',game_key_column='game_key' if 'game_key' in cols else None)
            restored=[{k:None if v is None else json.loads(v) for k,v in r.items()} for r in store.rows(vid)]
            if restored!=records or store.read_source(sha)!=data or not store.verify_version(vid)['lossless'] or store.status(vid)!='STAGED':
                raise ModelDataError(f'Parity or lifecycle failure: {table}')
            report['tables'].append({'table':table,'rows':len(records),'columns':len(cols),'source_sha256':sha,'version_id':vid,'new_source':not existed,'new_version':old is None,'exact_values':True})
    report['rows']=sum(t['rows'] for t in report['tables'])
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args()
    if not a.db.is_file() or a.db.resolve()==a.source.resolve():p.error('Use an existing migrated local database or copy, not the original source')
    s=open_store(a.db,migrate=False)
    try:
        try:r=stage(s,a.source)
        except Exception as e:
            a.report.write_text(json.dumps({'status':'FAILED','conflicts_or_missing_dependencies':[str(e)]},indent=2));raise
        a.report.write_text(json.dumps(r,indent=2));print(json.dumps({'tables':len(r['tables']),'rows':r['rows'],'new_versions':sum(x['new_version'] for x in r['tables'])}))
    finally:s.con.close()
if __name__=='__main__':main()
