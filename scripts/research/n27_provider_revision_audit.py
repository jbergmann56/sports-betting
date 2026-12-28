"""Audit current-file identity and reported revisions; never certify past possession."""
import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

PINS = {
    'first_source': '21909974720059987df107d6dcf44e9c84ccac969d0b02269ee45fc1bf219bd2',
    'first_review': '6caed8e0339d9e7b3864119c97d57417a0837c6b0041692931f50f1deacc1d52',
    'p7_lock': 'c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b',
}

def clock(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if t.utcoffset() is None:
        raise ValueError('Timezone required')
    return t

def assess_file(record, body, known_pin):
    m = record['current_metadata']
    digest = hashlib.sha256(body).hexdigest()
    if digest != known_pin or digest != m['sha256_checksum']:
        raise ValueError('Known/current provider SHA-256 conflict')
    if hashlib.md5(body).hexdigest() != m['md5_checksum']:
        raise ValueError('Current provider MD5 conflict')
    if len(body) != int(m['size']):
        raise ValueError('Current provider size conflict')
    rl = record['revision_list']
    revisions = rl['revisions']
    ids = [r['id'] for r in revisions]
    if len(ids) != len(set(ids)) or rl['currentRevisionId'] not in ids:
        raise ValueError('Duplicate or missing current revision')
    current = next(r for r in revisions if r['id'] == rl['currentRevisionId'])
    if int(current['size']) != len(body) or current['mimeType'] != m['mime_type']:
        raise ValueError('Current revision metadata conflict')
    if clock(current['modifiedTime']) != clock(m['modified_time']):
        raise ValueError('File/revision time conflict during read')
    if clock(m['created_time']) > clock(m['modified_time']):
        raise ValueError('File creation after modification')
    error = record['revision_fetch']
    if not error['is_error'] or error['error_code'] != 'INVALID_ARGUMENT':
        raise ValueError('New revision response needs separate content-binding review')
    # Matching the current body and listed revision size does not hash-bind revision media.
    return dict(label=record['label'], file_id=record['file_id'],
                current_bytes=len(body), current_sha256=digest,
                current_provider_checksums_match=True,
                created_time=m['created_time'], modified_time=m['modified_time'],
                returned_revisions=revisions, current_revision_id=rl['currentRevisionId'],
                previous_revision_id=rl['previousRevisionId'],
                revision_fetch=error,
                historical_revision_bytes_retrieved=False,
                historical_revision_hash_bound=False,
                independent_pregame_possession_verified=False,
                evidence_level='PROVIDER_CURRENT_CHECKSUM_AND_REVISION_METADATA_ONLY')

def audit(record):
    files = record['files']
    if len(files) != 3 or {f['label'] for f in files} != set(PINS):
        raise ValueError('Wrong three-artifact population')
    results = [assess_file(f, Path(f['local_path']).read_bytes(), PINS[f['label']]) for f in files]
    # Source observation is recorded in the separately hash-bound prior checkpoint;
    # ESPN scheduled event times are never substituted for capture times.
    prior = json.loads(Path(record['previous_result_path']).read_bytes())
    if hashlib.sha256(Path(record['previous_result_path']).read_bytes()).hexdigest() != record['previous_result_sha256']:
        raise ValueError('Prior result pin conflict')
    declared = prior['declared_chronology']
    declared_keys = {'first_source': 'source_observed', 'first_review': 'review_checked', 'p7_lock': 'lock_sealed'}
    for r in results:
        d = declared[declared_keys[r['label']]]
        r['declared_time'] = d
        r['reported_revision_minus_declared_ms'] = round((clock(r['modified_time'])-clock(d)).total_seconds()*1000, 6)
        r['reported_revision_before_first_locked_start_hours'] = round((clock(declared['first_roster_start'])-clock(r['modified_time'])).total_seconds()/3600, 9)
    reported = {r['label']: clock(r['modified_time']) for r in results}
    ordered = reported['p7_lock'] < reported['first_source'] < reported['first_review'] < clock(declared['first_roster_start'])
    return dict(night=record['night'], slot=record['slot'], item=record['item'], baseline_commit=record['baseline_commit'],
                retrieval_window_utc=record['retrieval_window_utc'], files=results,
                current_sha256_matches=sum(r['current_provider_checksums_match'] for r in results),
                returned_revision_count=sum(len(r['returned_revisions']) for r in results),
                revision_content_failures=len(results), historical_revision_hash_bindings=0,
                reported_times_ordered=ordered, independent_pregame_possession_verified=False,
                missing_evidence=['Revision media bytes or revision checksum binding',
                                  'Independent immutable capture or audit-log evidence covering original bytes and timing',
                                  'Historical feature/training/quote availability'],
                source_screen=record['source_screen'], new_outcomes_admitted=0,
                new_probabilities_or_performance=False)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', required=True)
    p.add_argument('--output', required=True)
    a = p.parse_args()
    result = audit(json.loads(Path(a.input).read_text()))
    Path(a.output).write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
