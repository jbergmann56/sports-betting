"""Read-only acceptance checks for the November 28 research workbook."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from artifact_tool import Blob, SpreadsheetFile


def validate(path):
    path = Path(path)
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError('Corrupt workbook archive')
        ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        errors = sum(len(ET.fromstring(archive.read(n)).findall('.//s:c[@t="e"]', ns))
                     for n in archive.namelist() if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'))
    w = SpreadsheetFile.import_xlsx(Blob.load(str(path)))
    a = w.worksheets.get_item('All contracts').get_range('A1:AF709').values
    p = w.worksheets.get_item('Positive snapshot').get_range('A1:AF45').values
    h = {name: i for i, name in enumerate(a[0])}
    assert a[0] == p[0] and len(a) == 709 and len(p) == 45
    assert all(r[h['Adjusted Kelly']] in (None, 0) for r in a[1:])
    assert all(r[h['Actual P&L $']] is None for r in a[1:])
    assert all(r[h['Status']].startswith(('RESEARCH ONLY', 'UNSCORED')) for r in a[1:])
    expected = [r for r in a[1:] if isinstance(r[h['EV (refund adjusted)']], (int, float))
                and r[h['EV (refund adjusted)']] > 0 and r[h['Capture state']] == 'pre']
    assert expected == p[1:]
    checked = 0
    for r in a[1:]:
        ev, odds, win, loss, push = (r[h[k]] for k in ('EV (refund adjusted)', 'Odds', 'Win P', 'Loss P', 'Push P'))
        if all(isinstance(v, (int, float)) for v in (ev, odds, win, loss, push)):
            assert all(0 <= x <= 1 for x in (win, loss, push))
            assert abs(win + loss + push - 1) < 1e-8
            b = odds / 100 if odds > 0 else -100 / odds
            assert abs(ev - (win * b - loss)) < 1e-8
            checked += 1
    assert checked == 680 and errors == 0
    return {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'contracts': len(a)-1,
            'positive_snapshot': len(p)-1, 'ev_checks': checked, 'excel_errors': errors,
            'production_authorized': 0, 'status': 'PASS'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook', type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(args.workbook), indent=2))
