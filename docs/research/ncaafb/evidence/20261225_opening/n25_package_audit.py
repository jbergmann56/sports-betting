"""Read-only ZIP evidence inventory. Does not import or execute packaged code."""
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

ANCHORS = {
    'data/p7/lock.json': 'c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b',
    'data/p6verified_receipt.json': '03804f0ae0dc08335a9c24dd9e028ee104aa3f4acd2aebee0ab81f480890f257',
    'data/w8/receipt.json': '9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def check(value, message):
    if not value:
        raise ValueError(message)

def audit(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        check(len(names) == len(set(names)), 'duplicate ZIP member')
        check(all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\' not in n for n in names), 'unsafe member path')
        check(z.testzip() is None, 'CRC failure')
        contents = {n: z.read(n) for n in names}
    hashes = {n: sha(b) for n, b in contents.items()}
    for n, h in ANCHORS.items():
        check(hashes.get(n) == h, 'anchor mismatch: ' + n)
    manifest = json.loads(contents['input_hashes.json'])
    for n, h in manifest.items():
        check(hashes.get('data/' + n) == h, 'input mismatch: ' + n)
    p6 = json.loads(contents['data/p6verified_receipt.json'])
    p7 = json.loads(contents['data/p7/lock.json'])
    w8 = json.loads(contents['data/w8/receipt.json'])
    bound = set(ANCHORS)
    missing = []
    def bind(n, h):
        if n in hashes:
            check(hashes[n] == h, 'receipt mismatch: ' + n)
            bound.add(n)
        else:
            missing.append({'member': n, 'sha256': h})
    for n, h in w8['files'].items():
        bind('data/w8/' + n, h)
    for n, h in p7['hashes'].items():
        bind('data/' + ('p7_season_tests.csv' if n == 'season_tests.csv' else 'p7/' + n), h)
    bind('data/p6_validation.csv', p6['outputs']['validation.csv'])
    bind('data/ncaafb_p6_inputs.json', p6['inputs']['ncaafb_p6_inputs.json'])
    parents = json.loads(contents['data/ncaafb_p6_inputs.json'])
    bind('data/training.csv', parents['training.csv'])
    runtime = []
    groups = {'P6': p6['inputs'], 'P7': p7['code'], 'active': dict(w8['source_code'], producer=w8['code'])}
    for group, pins in groups.items():
        for n, h in pins.items():
            if n.endswith('.py') or n == 'producer':
                runtime.append({'group': group, 'name': n, 'sha256': h, 'exact_members': [k for k, v in hashes.items() if v == h]})
    inventory = []
    for n in names:
        if n in bound:
            category = 'receipt_bound_copy'
        elif n.startswith('data/'):
            category = 'local_manifest_only_input'
        elif n.startswith('results/'):
            category = 'derived_result_not_adopted'
        elif n.endswith('.py'):
            category = 'separate_analysis_source_not_executed'
        else:
            category = 'documentation_log_or_transcription'
        row = {'member': n, 'bytes': len(contents[n]), 'sha256': hashes[n], 'category': category}
        if n.endswith('.py'):
            tree = ast.parse(contents[n], filename=n)
            row['functions'] = [v.name for v in ast.walk(tree) if isinstance(v, (ast.FunctionDef, ast.AsyncFunctionDef))]
        inventory.append(row)
    from collections import Counter
    return {
        'archive_sha256': sha(Path(path).read_bytes()),
        'archive_bytes': __import__('os').path.getsize(path),
        'members': len(names), 'crc_pass': True, 'input_manifest_matches': len(manifest),
        'receipt_bound_members': len(bound), 'categories': dict(Counter(r['category'] for r in inventory)),
        'runtime_references': runtime, 'missing_referenced_payloads': missing,
        'unbundled_historical_parent_inputs': sorted(n for n in parents if 'data/' + n not in contents),
        'inventory': inventory,
        'limits': ['Package copy identity is not independent historical possession.', 'No packaged code, fitting, sizing or previous performance analysis executed.', 'School-report JSON is a transcription without an observation receipt; not admitted as original final evidence.'],
    }

if __name__ == '__main__':
    import sys
    print(json.dumps(audit(sys.argv[1]), indent=2, sort_keys=True))
