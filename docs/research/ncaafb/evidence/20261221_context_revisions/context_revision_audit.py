"""N21-2c: authenticate saved revision bytes without rewriting retrieved evidence.

External originals are required. This audits bytes/receipts, not news truth or timing.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

REPORT_PIN = 'c478b2d98ee58435b32b770fff0b53416c80bf5932d9cd3ac03692cd1711d2a8'
FILES = {'utsa': '1V4rsTMmliwuq9fLe_f0fXnSSs4hfn63y',
         'wm': '1yl9RNFk76GCz4jZKByMhd4Gcr_4b7N8g'}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def bundle_digest(files):
    """Original producer's lexicographic filename order, all HTML and JSON."""
    return digest(''.join(digest(files[name]) for name in sorted(files)).encode())

def authenticate(name, data, receipt, revision):
    require(name in FILES and revision['file_id'] == FILES[name], 'Revision file identity')
    require(bool(revision['revision_id']), 'Missing immutable revision ID')
    require(revision['mime_type'] == 'text/html', 'Revision MIME type')
    require(len(data) == revision['listed_byte_size'], 'Revision size')
    require(digest(data) == receipt['sha256'], 'Revision pin mismatch')

def difference(before, after):
    """Describe observed byte differences only; never transform a candidate."""
    offset = next((i for i in range(min(len(before), len(after)))
                   if before[i] != after[i]), min(len(before), len(after)))
    return {'download_bytes': len(before), 'revision_bytes': len(after),
            'first_differing_offset': offset,
            'download_is_revision_with_single_s_insertion':
                before == after[:offset] + b's' + after[offset:],
            'revision_http_at_difference': after[max(0, offset-4):offset+3] == b'http://',
            'download_sha256': digest(before), 'revision_sha256': digest(after)}

def audit(root='context_originals', manifest='context_revision_manifest.json'):
    root = Path(root)
    raw_report = (root/'review/report.json').read_bytes()
    require(digest(raw_report) == REPORT_PIN, 'Report pin')
    report = json.loads(raw_report)
    revision_meta = json.loads(Path(manifest).read_text())
    require(set(revision_meta) == set(FILES), 'Revision manifest population')
    files = {p.name: p.read_bytes() for p in (root/'sources').iterdir() if p.is_file()}
    expected_names = {key+suffix for key in report['sources'] for suffix in ['.html', '.json']}
    require(set(files) == expected_names, 'Source bundle population')
    for key, receipt in report['sources'].items():
        require(json.loads(files[key+'.json']) == receipt, 'Receipt metadata differs')
    for name, pin in report['files'].items():
        require(digest((root/'review'/name).read_bytes()) == pin, 'Review CSV pin')
    baseline = {key: digest(files[key+'.html']) == receipt['sha256']
                for key, receipt in report['sources'].items()}
    require({key for key, ok in baseline.items() if not ok} == set(FILES), 'Baseline mismatch population')
    overlay = dict(files)
    recovered = {}
    for key in sorted(FILES):
        data = (root/(key+'_revision_text.html')).read_bytes()
        authenticate(key, data, report['sources'][key], revision_meta[key])
        recovered[key] = {**difference(files[key+'.html'], data), **revision_meta[key]}
        overlay[key+'.html'] = data
    corrected = {key: digest(overlay[key+'.html']) == receipt['sha256']
                 for key, receipt in report['sources'].items()}
    require(all(corrected.values()), 'Selected source body mismatch')
    require(bundle_digest(overlay) == report['snapshot'], 'Selected full bundle pin')
    with (root/'review/team_context.csv').open(encoding='utf-8-sig') as file:
        teams = list(csv.DictReader(file))
    links = [row[field] for row in teams for field in ['source', 'crosscheck'] if row[field]]
    authenticated_urls = {receipt['url'] for receipt in report['sources'].values()}
    require(all(url in authenticated_urls for url in links), 'Unbound context source URL')
    return {'analysis': 'N21-2c saved revision byte recovery',
            'report_sha256': REPORT_PIN, 'baseline_matching_bodies': sum(baseline.values()),
            'selected_matching_bodies': sum(corrected.values()), 'total_bodies': len(corrected),
            'source_metadata_files': len(report['sources']), 'total_bundle_files': len(overlay),
            'baseline_bundle_sha256': bundle_digest(files),
            'selected_bundle_sha256': bundle_digest(overlay), 'expected_bundle_sha256': report['snapshot'],
            'selected_bundle_matches': True, 'recovered': recovered,
            'original_downloads_modified': False, 'new_outcome_games': 0,
            'prospective_admissions': 0, 'models_fit': 0,
            'coverage_unchanged': {'context_games': len({row['espn_id'] for row in teams}),
                                   'team_rows': len(teams),
                                   'explicit_unverified_participation_rows': sum(
                                       row['context'] == 'Participation not independently verified' for row in teams),
                                   'source_row_links': len(links),
                                   'authenticated_source_row_links': sum(url in authenticated_urls for url in links)},
            'limits': ['Byte integrity does not authenticate observation time or source assertions.',
                       'Context remains post-freeze context only; original forecast inputs are unchanged.',
                       'No outcome scores, calibration benefit, predictive accuracy or cash returns estimated.',
                       'Only one listed saved revision per file; no older revision or alternate archived copy found.',
                       'The cause of different bytes across retrieval routes is not established.']}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default='context_originals')
    parser.add_argument('--manifest', default='context_revision_manifest.json')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    result = audit(args.root, args.manifest)
    with open(args.output, 'x') as file:
        json.dump(result, file, indent=2, sort_keys=True)
        file.write('\n')
