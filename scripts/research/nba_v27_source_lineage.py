"""Bounded read-only source metadata tracing; no payload or account access."""
import hashlib
import json
import re
import sqlite3
from pathlib import Path

SNAPSHOT = '0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f'
COEF = 'df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771'
DATA = 'f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485'
NAME = 'NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv'
TABLES = ('md_source_files', 'md_run_inputs', 'source_files')
PREDICATE = " OR ".join("lower({}) like '%" + s + "%'" for s in ('v27', 'final_fit', 'fit_record', 'coefficients'))

def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()

def relevant(name):
    # Avoid the Nov27 substring false positive; this is a filename filter only.
    return bool(re.search(r'(?<![a-z0-9])v27(?![a-z0-9])|final_fit|fit_record|coefficients', name, re.I))

def audit(path):
    if digest(path) != SNAPSHOT:
        raise ValueError('snapshot pin')
    c = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)
    try:
        c.execute('pragma query_only=on')
        populations = {t: c.execute('select count(*) from ' + t).fetchone()[0] for t in TABLES}
        exact_source = c.execute('select sha256, parent_sha256 from md_source_files where sha256 in (?,?) or original_name=?', (COEF, DATA, NAME)).fetchall()
        exact_legacy = c.execute('select file_sha256 from source_files where file_sha256 in (?,?) or source_name=?', (COEF, DATA, NAME)).fetchall()
        links = c.execute('select count(*) from md_run_inputs where source_sha256 in (?,?)', (COEF, DATA)).fetchone()[0]
        candidates = {}
        for table, column in (('md_source_files', 'original_name'), ('source_files', 'source_name')):
            predicate = PREDICATE.format(*([column] * 4))
            count = c.execute('select count(*) from ' + table + ' where ' + predicate).fetchone()[0]
            if count > 100:
                raise ValueError('candidate bound exceeded')
            rows = c.execute('select ' + column + ' from ' + table + ' where ' + predicate + ' order by ' + column).fetchall()
            candidates[table] = dict(broad_filename_matches=count,
                qualified_filename_matches=sum(relevant(row[0]) for row in rows),
                rejected_substring_matches=sum(not relevant(row[0]) for row in rows))
        return dict(snapshot_sha256=SNAPSHOT, coefficient_sha256=COEF,
            dataset_sha256=DATA, exact_dataset_name=NAME, metadata_populations=populations,
            exact_md_source_files_rows=len(exact_source), exact_source_files_rows=len(exact_legacy),
            exact_run_input_links=links, filename_search=candidates,
            exact_parent_links=sum(row[1] is not None for row in exact_source),
            new_source_payloads_read=0, new_evaluation_games=0, new_fits=0,
            original_fit_chronology_established=False,
            evidence_class='bounded catalog absence, not universal source absence')
    finally:
        c.close()

def validate(path):
    a = audit(path)
    assert a == audit(path)
    assert relevant('NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv')
    assert relevant('final_fit_record.json')
    assert not relevant('history-through-Nov27.csv')
    assert not relevant('release_effective_date.json')
    assert digest(path) == SNAPSHOT
    a['tests'] = dict(deterministic=True, source_unchanged=True,
        positive_filename_fixtures=2, negative_filename_fixtures=2, read_only=True)
    return a

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('snapshot')
    args = p.parse_args()
    print(json.dumps(validate(args.snapshot), sort_keys=True, indent=2))
