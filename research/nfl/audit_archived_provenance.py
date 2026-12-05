"""Read-only inventory of archived NFL SQLite evidence, not cohort admission.

Never opens accounts or wager tables, writes SQLite, infers missing probabilities,
or treats local timestamps as independently verified pregame receipts.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import sqlite3


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def coherent_vectors(value):
    """Inspect embedded objects without assigning their vector to a release."""
    if isinstance(value,str) and value.lstrip().startswith('{'):
        try:value=json.loads(value)
        except (ValueError,TypeError):return False
    if not isinstance(value,dict):return False
    for keys in [('p_win','p_push','p_loss'),('P win','P push','P loss')]:
        try:
            raw=[value[k] for k in keys]
            if any(isinstance(v,bool) for v in raw):continue
            p=[float(v) for v in raw]
            if all(math.isfinite(v) and 0<=v<=1 for v in p) and abs(sum(p)-1)<1e-8:return True
        except (KeyError,ValueError,TypeError):pass
    # Retained records explicitly use this wrapper; don't infer from arbitrary text.
    return coherent_vectors(value.get('Full source record')) if 'Full source record' in value else False


def audit(path,label):
    path=Path(path).resolve();before=digest(path)
    c=sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)
    c.row_factory=sqlite3.Row
    try:
        assert c.execute('pragma query_only=ON') is not None
        check=c.execute('pragma quick_check').fetchone()[0]
        if check!='ok':raise ValueError('database integrity check failed')
        tables={r[0] for r in c.execute("select name from sqlite_master where type='table'")}
        columns={name:[r[1] for r in c.execute('pragma table_info('+name+')')]
                 for name in ['model_scores','market_quotes','events']}
        rows=c.execute("select score_id,quote_id,game_key,model_role,model_version,scored_at_utc,source_row_json from model_scores where sport='NFL'").fetchall()
        counts=defaultdict(Counter);models=Counter();ids=set();vector_by_score={}
        for row in rows:
            if row['score_id'] in ids:raise ValueError('duplicate score identity')
            ids.add(row['score_id']);role=row['model_role'];counts[role]['rows']+=1
            models[(role,row['model_version'])]+=1
            counts[role]['score_time_present']+=bool(row['scored_at_utc'])
            counts[role]['quote_id_present']+=bool(row['quote_id'])
            vector=coherent_vectors(json.loads(row['source_row_json']))
            vector_by_score[row['score_id']]=vector
            counts[role]['coherent_embedded_vectors']+=vector
        pair_candidates=c.execute("""select quote_id,game_key,count(*) as records
          from model_scores where sport='NFL' and quote_id is not null
          and model_role in ('CHAMPION','CHALLENGER')
          group by quote_id,game_key having count(distinct model_role)=2""").fetchall()
        paired_ids={(r['quote_id'],r['game_key']) for r in pair_candidates}
        complete=0
        for key in paired_ids:
            candidate=[r for r in rows if (r['quote_id'],r['game_key'])==key and r['model_role'] in ('CHAMPION','CHALLENGER')]
            if all(any(r['model_role']==role and vector_by_score[r['score_id']] for r in candidate)
                   for role in ['CHAMPION','CHALLENGER']):complete+=1
        core_missing={
            'model_scores':sorted(set(['release_id','p_win','p_push','p_loss','feature_cutoff_utc','feature_available_utc'])-set(columns['model_scores'])),
            'market_quotes':sorted(set(['received_utc','quote_payload_sha256'])-set(columns['market_quotes']))}
        source_times=c.execute("select min(quote_captured_utc),max(quote_captured_utc) from model_scores where sport='NFL'").fetchone()
        result={'label':label,'database_sha256':before,'bytes':path.stat().st_size,
                'database_integrity':check,'nfl_score_rows':len(rows),
                'physical_game_keys':len({r['game_key'] for r in rows}),
                'roles':{k:dict(v) for k,v in sorted(counts.items())},
                'model_labels':[{'role':role,'model_version':version,'rows':n} for (role,version),n in sorted(models.items())],
                'role_label_paired_quote_candidates':len(pair_candidates),
                'paired_physical_game_keys':len({r['game_key'] for r in pair_candidates}),
                'candidate_quotes_with_vectors_for_both_roles':complete,
                'core_columns_missing':core_missing,
                'shared_modeldata_tables_present':sorted(t for t in tables if t.startswith('md_')),
                'release_registry_table_present':'model_releases' in tables,
                'capture_timestamp_text_range':list(source_times),
                'admitted_pairs_in_this_snapshot':0,
                'admission_basis':('No CHAMPION/CHALLENGER paired complete vectors; release/feature/receipt reconciliation also missing.'
                                   if complete==0 else 'Inventory only: embedded vectors do not establish release, probability basis or receipt/feature chronology.'),
                'scope':'Archived local copy only; not the live shared store or a global zero-cohort claim.',
                'probability_scope':'Embedded-vector presence is only syntactic coherence, not unconditional basis or release attribution.'}
    finally:c.close()
    if digest(path)!=before:raise ValueError('source archive changed during audit')
    result['source_bytes_unchanged']=True
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--database',action='append',required=True,help='label=path to archived SQLite file')
    p.add_argument('--output',required=True);args=p.parse_args()
    audits=[]
    for item in args.database:
        label,path=item.split('=',1);audits.append(audit(path,label))
    result={'schema_version':1,'experiment_id':'NFL_ARCHIVED_PROSPECTIVE_EVIDENCE_INVENTORY_20261204',
            'snapshots':audits,'snapshots_must_not_be_pooled':True,'live_modeldata_store_queried':False,
            'models_refitted':0,'prospective_pairs_admitted':0,'production_authority':False,
            'limitations':['No independently reconciled current modeldata export or receipt bundle was available to this audit.',
                           'Embedded vector discovery is not certification; explicit unconditional basis is required.',
                           'Earlier snapshots overlap and are not independent cohorts.',
                           'Archive-scoped rejection is not evidence that no valid prospective records exist elsewhere.']}
    with open(args.output,'x',encoding='utf-8') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps([{'label':r['label'],'score_rows':r['nfl_score_rows'],
                       'paired_quotes':r['role_label_paired_quote_candidates'],
                       'both_role_vectors':r['candidate_quotes_with_vectors_for_both_roles'],
                       'roles':r['roles']} for r in audits],indent=2))
