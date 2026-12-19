"""From a private input directory, run python duplicate_audit.py. No outcome selection."""
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
import openpyxl

pins = {
    'NHL_DB_Gamble91.xlsx': '4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159',
    'NHL_DB_Gamble_Excel.xlsx': '45bc1d96c10951493c0f2c221720e2009a1f801dd62720d18882c69313760526',
    'NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv': 'ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12',
    'manual_rows.csv': 'fbd1c3d57a5d11b03b230a4ca19c952a5d982ebab34c861c5436bab5e7a29ac5',
    'matched_dates.csv': '33b86b7ced7a279e000a1efd4f5f56a3fcfcb8c2ee4dbe9c6735b3d0ded10923',
}
for name, digest in pins.items():
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest, name

def records(name):
    with open(name, encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)

schedule = defaultdict(list)
ids = set()
for game in records('NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv'):
    ids.add(game['game_id'])
    schedule[game['date']].append((game['away_team'], game['home_team'],
                                   game['game_type'], game['game_id']))
assert len(ids) == sum(map(len, schedule.values())) == 6551

def rows(name, cached):
    book = openpyxl.load_workbook(name, read_only=True, data_only=cached)
    it = book.worksheets[0].values
    header = next(it)
    t, k = header.index('Away'), header.index('Over Under')
    result = {n: (str(r[2])[:10], r[t:t+2], r[k]) for n, r in enumerate(it, 2)}
    book.close()
    return result

groups = defaultdict(list)
baseline = {r['date']: r for r in records('matched_dates.csv')}
manual = list(records('manual_rows.csv'))
assert len(manual) == 159
for source, name in zip(('original', 'extension'), list(pins)[:2]):
    data, raw = rows(name, True), rows(name, False)
    markers = [n for n, row in data.items() if row[1] == ('Away Goals', 'Home Goals')]
    assert len(markers) == (150 if source == 'original' else 159)
    for n, r in zip(markers, manual):
        day, _, line = data[n]
        assert (n, day, line) == (int(r['row']), r['date'], float(r['stored_total']))
        if r['source'] != source:
            continue
        games = schedule[day]
        block = [data.get(j, (None, None, None)) for j in range(n+1, n+1+len(games))]
        if not games or any(d != day for d, _, _ in block):
            check = 'date_or_length'
        elif Counter(b[1] for b in block) != Counter(g[:2] for g in games):
            check = 'teams'
        elif not all(type(b[2]) in (int, float) and 2 <= b[2] <= 12 for b in block):
            check = 'missing_or_invalid_game_line'
        else:
            check = 'match'
        assert check == r['block_check']
        valid = (check == 'match' and all(g[2] == 'R' for g in games)
                 and type(raw[n][2]) in (int, float) and line >= 10)
        fingerprint = tuple(sorted((b[1], b[2]) for b in block)) if valid else ()
        groups[day].append((line, valid, fingerprint))
        if valid and r['date_rows'] == '1':
            assert sum(b[2] for b in block) == float(baseline[day]['game_line_sum'])
            assert set(baseline[day]['game_ids'].split('|')) == {g[3] for g in games}

single = {d for d, v in groups.items() if len(v) == 1 and v[0][1]}
assert single == set(baseline) and len(single) == 78
assert all(len(groups[r['date']]) == int(r['date_rows']) for r in manual)
dup = {d: v for d, v in groups.items() if len(v) > 1}
print('Baseline', min(single), max(single), sum(len(schedule[d]) for d in single))
print('Repeated', len(dup), min(dup), max(dup), Counter(map(len, dup.values())))
for label, key in [('none', 0), ('one', 1), ('multiple', 2)]:
    subset = {d: v for d, v in dup.items() if min(2, sum(x[1] for x in v)) == key}
    print(label, 'dates,rows,valid,conflicting totals,distinct valid blocks,regular games once')
    print(len(subset), sum(map(len, subset.values())),
          sum(x[1] for v in subset.values() for x in v),
          sum(len({x[0] for x in v}) > 1 for v in subset.values()),
          sum(len({x[2] for x in v if x[1]}) > 1 for v in subset.values()),
          sum(sum(g[2] == 'R' for g in schedule[d]) for d in subset))
    print('valid line and block pairs per date',
          Counter(len({(x[0], x[2]) for x in v if x[1]}) for v in subset.values()))
    print('same stored total games', sum(len(schedule[d]) for d,v in subset.items()
                                         if len({x[0] for x in v}) == 1))

assert len(groups) == 121 and len(dup) == 29
assert sum(len(schedule[d]) for d in single) == 581
assert Counter(sum(x[1] for x in v) for v in dup.values()) == {0: 5, 1: 23, 2: 1}
consistent = {d for d, v in dup.items() if sum(x[1] for x in v) == 1
              and len({x[0] for x in v}) == 1}
assert len(consistent) == 7 and sum(len(schedule[d]) for d in consistent) == 56
assert not consistent & single
