"""Bounded, read-only nested ZIP digest search; aggregate evidence only."""
from collections import Counter
from contextlib import closing
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
import sqlite3
import tempfile
import zipfile
from lineage_archive_audit import ARCHIVE_SHA, DB_SHA, DB_NAME, SQL, digest

BLOCK = ('account', 'transaction', 'wager', 'credential', 'secret', 'password', 'wallet')
MAX_MEMBER = 256 * 1024**2
MAX_BYTES = 2 * 1024**3
MAX_DEPTH = 3


def scan(archive, targets):
    counts, matches = Counter(), Counter()
    def visit(z, depth):
        for member in z.infolist():
            if member.is_dir() or any(k in member.filename.lower() for k in BLOCK):
                counts['excluded'] += 1
                continue
            if member.file_size > MAX_MEMBER or counts['bytes'] + member.file_size > MAX_BYTES:
                counts['size_limit'] += 1
                continue
            is_zip = member.filename.lower().endswith('.zip')
            # Root non-ZIP members were already audited; do not count them twice.
            if depth == 0 and not is_zip:
                continue
            counts['bytes'] += member.file_size
            try:
                with z.open(member) as f:
                    if is_zip:
                        raw = f.read(MAX_MEMBER + 1)
                        if len(raw) != member.file_size or len(raw) > MAX_MEMBER:
                            counts['size_limit'] += 1
                            continue
                        if depth:
                            h = file_digest(BytesIO(raw), 'sha256').hexdigest()
                            counts['nested_members'] += 1
                            if h in targets:
                                matches[h] += 1
                        if depth >= MAX_DEPTH:
                            counts['depth_limit'] += 1
                        else:
                            with zipfile.ZipFile(BytesIO(raw)) as child:
                                counts['zip_opened'] += 1
                                visit(child, depth + 1)
                    else:
                        h = file_digest(f, 'sha256').hexdigest()
                        counts['nested_members'] += 1
                        if h in targets:
                            matches[h] += 1
            except (OSError, RuntimeError, NotImplementedError, zipfile.BadZipFile):
                counts['read_error'] += 1
    visit(archive, 0)
    return counts, matches


def audit(path):
    if digest(path) != ARCHIVE_SHA:
        raise ValueError('archive digest mismatch')
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as temp:
        if z.namelist().count(DB_NAME) != 1:
            raise ValueError('database ambiguous or missing')
        db_path = Path(z.extract(DB_NAME, temp))
        if digest(db_path) != DB_SHA:
            raise ValueError('database digest mismatch')
        with closing(sqlite3.connect(db_path.as_uri()+'?mode=ro&immutable=1', uri=True)) as db:
            rows = db.execute(SQL).fetchall()
        if len(rows) != len({r[3] for r in rows}):
            raise ValueError('ambiguous score ID')
        targets = {r[7] for r in rows if r[7]}
        counts, matches = scan(z, targets)
        return dict(counts=counts, scores=len(rows), targets=len(targets),
                    matched_hashes=len(matches), matched_rows=sum(r[7] in matches for r in rows),
                    unique_member_rows=sum(matches.get(r[7],0)==1 for r in rows))
