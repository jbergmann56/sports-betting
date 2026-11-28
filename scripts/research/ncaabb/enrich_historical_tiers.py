"""Attach archived paper tier evidence without modifying model or staking fields."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from artifact_tool import Blob, SpreadsheetFile

MODELS = {'V4': 'NCAABB_V4_THROUGH2025', 'V5': 'NCAABB_V5_PROSPECTIVE_SHADOW'}
HEADERS = ['Historical tier priced N', 'Historical tier paper P&L (u)', 'Historical tier P&L / contract (u)', 'Historical tier evidence basis']


def enrich(source, ledger, output):
    if Path(output).exists():
        raise FileExistsError(output)
    with open(ledger, newline='', encoding='utf-8-sig') as f:
        records = list(csv.DictReader(f))
    groups = defaultdict(lambda: [0, 0.0])
    seen = set()
    for r in records:
        key = tuple(r[k] for k in ('Historical model version', 'Market', 'Original tier'))
        unique = (*key, r['Original production authorized'])
        if unique in seen:
            raise ValueError(f'Duplicate tier evidence: {unique}')
        seen.add(unique)
        n = int(r['Priced settled N'])
        if n != sum(int(r[k]) for k in ('Priced wins', 'Priced losses', 'Priced pushes')):
            raise ValueError(f'Settlement mismatch: {unique}')
        groups[key][0] += n
        groups[key][1] += float(r['Paper P&L units'])
    w = SpreadsheetFile.import_xlsx(Blob.load(str(source)))
    coverage = {}
    for name in ('All contracts', 'Positive snapshot'):
        s = w.worksheets.get_item(name)
        rows = s.get_range('A1').get_current_region().values
        h = {v: i for i, v in enumerate(rows[0])}
        if len(rows[0]) != 28 or any(x in h for x in HEADERS):
            raise ValueError('Expected un-enriched 28-column research board')
        added = []
        for r in rows[1:]:
            key = (MODELS.get(r[h['Model']]), r[h['Market']], r[h['Tier (original selection only)']])
            n, net = groups.get(key, (0, 0))
            added.append([n, net, net/n, 'Tier-level paper; authorization groups pooled'] if n else [None, None, None, 'No matching original tier evidence'])
        coverage[name] = sum(r[0] is not None for r in added)
        s.get_range_by_indexes(0, 28, len(rows), 4).values = [HEADERS] + added
        s.get_range('AC1:AF1').format = {'fill':'#16324F','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True}
        s.get_range('AC:AE').format.column_width = 22
        s.get_range('AF:AF').format.column_width = 48
        s.get_range(f'AD2:AE{len(rows)}').set_number_format('0.0000')
    s = w.worksheets.add('Historical tier audit')
    headers = list(records[0])
    numeric = set(headers[3:12])
    matrix = [headers] + [[float(r[k]) if k in numeric else r[k] for k in headers] for r in records]
    s.get_range_by_indexes(0,0,len(matrix),len(headers)).values = matrix
    s.get_range('A1:O1').format = {'fill':'#16324F','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True}
    s.get_range('A:O').format.column_width = 20
    s.get_range('A:A').format.column_width = 38
    s.get_range('O:O').format.column_width = 60
    s.freeze_panes.freeze_rows(1)
    SpreadsheetFile.export_xlsx(w).save(str(output))
    return coverage


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'ledger', 'output'):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    print(enrich(a.source, a.ledger, a.output))
