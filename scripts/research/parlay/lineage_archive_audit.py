"""Read-only V4.2b audit of legacy score-source bytes; not a release certification."""
from collections import Counter
from contextlib import closing
from hashlib import file_digest
from pathlib import Path
import sqlite3
import tempfile
import zipfile

ARCHIVE_SHA = 'd48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf'
DB_SHA = 'e484d0b4b9e64882e19c33b481c8dc430d33e19e20685b8e1f8136b5431d628c'
DB_NAME = 'GAMBLING_ROLLING_SCORING_HISTORY.sqlite'
SQL = '''SELECT DISTINCT substr(e.start_utc,1,10),q.sport,q.game_key,s.score_id,
 s.model_version,s.scored_time_provenance,s.model_probability_asof_utc,s.source_sha256
FROM market_quotes q JOIN events e USING(batch_id,sport,event_id,game_key,quote_cohort_id)
JOIN quote_outcomes o USING(quote_id,game_key)
JOIN model_scores s ON s.quote_id=q.quote_id AND s.game_key=q.game_key
 AND s.batch_id=q.batch_id AND s.sport=q.sport AND s.event_id=q.event_id
 AND s.quote_cohort_id=q.quote_cohort_id AND s.market=q.market AND s.selection_side=q.side
 AND s.quoted_odds=q.odds_american AND s.quoted_line IS q.line
 AND julianday(s.quote_captured_utc)=julianday(q.quote_captured_utc)
 AND julianday(q.quote_captured_utc)<=julianday(s.scored_at_utc)
 AND julianday(s.scored_at_utc)<julianday(e.start_utc)
 AND s.scored_time_provenance NOT IN ('NOT_RECORDED','OUTPUT_FILE_MODIFICATION_TIMESTAMP')
 AND s.model_probability BETWEEN 0 AND 1
WHERE e.physical_game=1 AND e.pregame_quote=1
 AND q.market IN ('Moneyline','Spread','Total') AND q.period IN ('Full game','Game')
 AND q.quote_status IN ('OFFERED_PREGAME','OPEN') AND abs(q.odds_american)>=100
 AND julianday(q.quote_captured_utc)<julianday(e.start_utc)
 AND substr(e.start_utc,1,10) NOT IN ('2026-11-10','2026-11-11')
 AND o.result IN ('WIN','PUSH','LOSS')'''


def digest(path):
    with Path(path).open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def require_digest(path, expected):
    if digest(path) != expected:
        raise ValueError('source digest mismatch')


def member_matches(archive, targets):
    """Top-level uncompressed member bytes only, never recursively unzip."""
    matches = Counter()
    scanned = 0
    for member in archive.infolist():
        if member.is_dir() or any(x in member.filename.lower() for x in
                                  ('account', 'transaction', 'wager', 'credential', 'secret')):
            continue
        with archive.open(member) as f:
            h = file_digest(f, 'sha256').hexdigest()
        scanned += 1
        if h in targets:
            matches[h] += 1
    return matches, scanned


def summarize(rows, matches):
    # Refuse conflicting rows for the same score ID rather than inflate counts.
    rows = set(rows)
    if len(rows) != len({r[3] for r in rows}):
        raise ValueError('ambiguous score ID')
    sources = {r[7] for r in rows if r[7]}
    return dict(scores=len(rows), games=len({r[:3] for r in rows}),
                date_sport=dict(Counter(r[0]+' '+r[1] for r in rows)),
                model_labels=dict(Counter(r[1]+' '+r[4] for r in rows)),
                score_time=dict(Counter(r[5] for r in rows)),
                probability_asof_present=sum(bool(r[6]) for r in rows),
                source_hash_present=sum(bool(r[7]) for r in rows),
                distinct_source_hashes=len(sources),
                matched_source_hashes=sum(h in matches for h in sources),
                rows_with_matching_source_bytes=sum(r[7] in matches for r in rows),
                rows_with_unique_source_member=sum(matches.get(r[7],0)==1 for r in rows))


def audit(path):
    require_digest(path, ARCHIVE_SHA)
    with zipfile.ZipFile(path) as archive, tempfile.TemporaryDirectory() as temp:
        if archive.namelist().count(DB_NAME) != 1:
            raise ValueError('missing or ambiguous database')
        database = Path(archive.extract(DB_NAME, temp))
        require_digest(database, DB_SHA)
        with closing(sqlite3.connect(database.as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            rows = db.execute(SQL).fetchall()
            fields = {r[1] for r in db.execute('pragma table_info(model_scores)')}
        matches, scanned = member_matches(archive, {r[7] for r in rows if r[7]})
        return dict(archive_sha256=ARCHIVE_SHA, database_sha256=DB_SHA,
                    archive_entries=len(archive.infolist()), members_scanned=scanned,
                    direct_release_column_present='release_id' in fields,
                    **summarize(rows,matches))
