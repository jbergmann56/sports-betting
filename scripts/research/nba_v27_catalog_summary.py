"""Summarize a private metadata-only catalog receipt without publishing IDs."""
import json
import re
from collections import Counter

DATASET = 'NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv'

def kind(name):
    if name == DATASET:
        return 'exact_dataset_filename'
    if re.fullmatch(r'NBA_MODEL_AUTHORITY_V2_V27_CONFIG(?:\([1-9][0-9]*\))?\.json', name):
        return 'authority_config_candidate'
    if re.fullmatch(r'NBA_MODEL_AUTHORITY_V2_V27_MANIFEST(?:\([1-9][0-9]*\))?\.txt', name):
        return 'authority_manifest_candidate'
    if re.fullmatch(r'NBA_MODEL_AUTHORITY_V2_V27(?:\([1-9][0-9]*\))?\.xlsx', name):
        return 'authority_workbook_candidate'
    return 'excluded'

def summarize(receipt):
    result = receipt['result']
    if result.get('next_cursor'):
        raise ValueError('unconsumed cursor')
    unique = {}
    for row in result['results']:
        identity = row.get('library_file_id') or row.get('file_id')
        if not identity:
            raise ValueError('missing identity')
        if identity in unique and unique[identity] != row:
            raise ValueError('conflicting duplicate')
        unique[identity] = row
    rows = list(unique.values())
    counts = Counter(kind(r['name']) for r in rows)
    return dict(queries=receipt['queries'],search_scope='Library-only metadata filename/title',
        returned_rows=len(result['results']),unique_file_identities=len(rows),
        classification=dict(sorted(counts.items())),
        exact_frozen_coefficient_filename_rows=sum(r['name']=='v27_coefficients.json' for r in rows),
        catalog_created_range=[min(r['created_at'] for r in rows),max(r['created_at'] for r in rows)] if rows else None,
        cursor_exhausted=True,warnings=result.get('warnings',[]),
        per_query_attribution_available=False,source_payloads_read=0,
        candidate_bytes_verified=False,original_fit_chronology_established=False,
        new_evaluation_games=0,new_fits=0,
        evidence_class='catalog identity leads only; content and chronology unverified')

def validate(receipt):
    assert kind(DATASET)=='exact_dataset_filename'
    assert kind('NBA_MODEL_AUTHORITY_V2_V27_CONFIG(3).json')=='authority_config_candidate'
    assert kind('history-through-Nov27.csv')=='excluded'
    assert kind('NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json.backup')=='excluded'
    a=summarize(receipt)
    assert a==summarize(receipt)
    if receipt['result']['results']:
        duplicate=json.loads(json.dumps(receipt))
        duplicate['result']['results'].append(duplicate['result']['results'][0])
        assert summarize(duplicate)['unique_file_identities']==a['unique_file_identities']
    assert 'library_file_id' not in json.dumps(a) and 'libfile_' not in json.dumps(a)
    a['tests']=dict(deterministic=True,positive_name_fixtures=2,negative_name_fixtures=2,
        duplicate_identity_fixture=True,private_ids_excluded=True)
    return a

if __name__=='__main__':
    import sys
    with open(sys.argv[1]) as f:
        receipt=json.load(f)
    print(json.dumps(validate(receipt),sort_keys=True,indent=2))
