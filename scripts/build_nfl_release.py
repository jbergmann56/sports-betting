"""Build or verify an NFL research release from pinned Git blobs and CP62 evidence."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import tempfile
import zipfile

INDEX_REV = '6624b5a93a1f9792e2e48049d1aabd5f6138acab'
INDEX_PATH = 'docs/handoff/NFL_CHECKPOINT62_RELEASE_INDEX.json'
INDEX_BLOB = '6b09d17567f2c1beeb66054a92aaa65a219042ce'
RECOVERY_SHA = 'ab859cdf31c93e3ca872232e99d85b964127ff22887feed495ec959162d1c971'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git_read(repo, rev, path):
    return subprocess.check_output(['git', '-C', str(repo), 'show', f'{rev}:{path}'])


def checked_index(raw):
    require(blob(raw) == INDEX_BLOB, 'Pinned release index mismatch')
    index = json.loads(raw)
    require(index['schema'] == 'NFL_PLAN_A_RELEASE_INDEX_V1', 'Wrong index schema')
    require(not index['production_authority'] and not index['wagering_authorized'], 'Invalid scope')
    return index


def recovery_check(raw, index):
    require(digest(raw) == RECOVERY_SHA, 'Recovery bundle checksum mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None, 'Recovery ZIP CRC failure')
        manifest = json.loads(z.read('manifest.json'))
        require(set(z.namelist()) == set(manifest['files']) | {'manifest.json'}, 'Recovery inventory mismatch')
        for name, sha in manifest['files'].items():
            require(digest(z.read(name)) == sha, f'Recovery payload mismatch: {name}')
        for a in index['baseline_archives']:
            data = z.read('baseline/' + a['filename'])
            require(digest(data) == a['sha256'], 'Baseline checksum mismatch: ' + a['filename'])
            if a['filename'] == 'NFL_MANUAL_RESEARCH_RELEASE_CHECKPOINT50.zip':
                with zipfile.ZipFile(io.BytesIO(data)) as base:
                    f = index['frozen_authority']
                    require(digest(base.read(f['archive_member'])) == f['sha256'], 'Frozen authority mismatch')


def source_name(path):
    p = PurePosixPath(path)
    require(not p.is_absolute() and '..' not in p.parts and '\\' not in path, 'Unsafe source path')
    return 'source/' + path


def verify(path):
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None, 'ZIP CRC failure')
        names = z.namelist()
        require(len(names) == len(set(names)), 'Duplicate ZIP entries')
        index_raw = z.read('release_index.json')
        index = checked_index(index_raw)
        manifest = json.loads(z.read('manifest.json'))
        expected = {source_name(p) for p in index['source_blob_sha1']} | {'release_index.json', 'recovery.zip'}
        require(set(manifest['files']) == expected and set(names) == expected | {'manifest.json'}, 'Release inventory mismatch')
        require(manifest['source_commit'] == index['source_commit'], 'Source commit mismatch')
        require(manifest['status'] == 'RESEARCH_RELEASE_CANDIDATE' and manifest['production_authority'] is False and manifest['wagering_authorized'] is False, 'Invalid release scope')
        for name, sha in manifest['files'].items():
            require(digest(z.read(name)) == sha, f'Payload mismatch: {name}')
        for p, sha in index['source_blob_sha1'].items():
            require(blob(z.read(source_name(p))) == sha, f'Source blob mismatch: {p}')
        recovery_check(z.read('recovery.zip'), index)
    return {'verified_source_files': len(index['source_blob_sha1']), 'verified_payloads': len(expected), 'sha256': digest(Path(path).read_bytes())}


def build(repo, recovery, output):
    output = Path(output)
    require(not output.exists(), 'Output already exists')
    raw = git_read(repo, INDEX_REV, INDEX_PATH)
    index = checked_index(raw)
    recovery_raw = Path(recovery).read_bytes()
    recovery_check(recovery_raw, index)
    payloads = {'release_index.json': raw, 'recovery.zip': recovery_raw}
    for p, sha in index['source_blob_sha1'].items():
        data = git_read(repo, index['source_commit'], p)
        require(blob(data) == sha, f'Source blob mismatch: {p}')
        payloads[source_name(p)] = data
    manifest = dict(status='RESEARCH_RELEASE_CANDIDATE', source_commit=index['source_commit'], production_authority=False, wagering_authorized=False, files={k: digest(v) for k, v in payloads.items()})
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        candidate = Path(tmp) / 'candidate.zip'
        with zipfile.ZipFile(candidate, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            for k, v in payloads.items():
                z.writestr(k, v)
            z.writestr('manifest.json', json.dumps(manifest, indent=2) + '\n')
        result = verify(candidate)
        # Exclusive publication: never overwrite an existing release.
        if os.name == 'nt':
            # Windows rename refuses an existing destination and works where
            # creating a hard link is disallowed by the local filesystem.
            candidate.rename(output)
        else:
            os.link(candidate, output)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    b = sub.add_parser('build')
    b.add_argument('--repo', type=Path, required=True)
    b.add_argument('--recovery', type=Path, required=True)
    b.add_argument('--output', type=Path, required=True)
    v = sub.add_parser('verify')
    v.add_argument('package', type=Path)
    a = p.parse_args()
    result = build(a.repo, a.recovery, a.output) if a.command == 'build' else verify(a.package)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
