"""Read-only acceptance checks for the November 28 research workbook."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import re
import posixpath

def read_sheets(path, widths):
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    relkey = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    result = {}
    with ZipFile(path) as z:
        rels = {r.attrib["Id"]: r.attrib["Target"] for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        strings = ["".join(t.text or "" for t in si.findall(".//s:t", ns)) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))] if "xl/sharedStrings.xml" in z.namelist() else []
        for sheet in ET.fromstring(z.read("xl/workbook.xml")).findall(".//s:sheet", ns):
            name = sheet.attrib["name"]
            if name not in widths: continue
            target = rels[sheet.attrib[relkey]]
            target = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl",target))
            rows = []
            for row in ET.fromstring(z.read(target)).findall(".//s:sheetData/s:row", ns):
                ri = int(row.attrib["r"])
                while len(rows) < ri: rows.append([None]*widths[name])
                for c in row.findall("s:c", ns):
                    col = 0
                    for ch in re.match(r"[A-Z]+",c.attrib["r"]).group(): col = col*26+ord(ch)-64
                    if col > widths[name]: continue
                    t = c.get("t","n"); v = c.find("s:v",ns)
                    if t == "inlineStr": value = "".join(e.text or "" for e in c.findall(".//s:t",ns))
                    elif v is None or v.text is None: value = None
                    elif t == "s": value = strings[int(v.text)]
                    elif t == "n": value = float(v.text)
                    elif t == "b": value = v.text == "1"
                    else: value = v.text
                    rows[ri-1][col-1] = value
            result[name] = rows
    if set(result) != set(widths): raise ValueError("Missing worksheet")
    return result


def validate(path):
    path = Path(path)
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError('Corrupt workbook archive')
        ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        errors = sum(len(ET.fromstring(archive.read(n)).findall('.//s:c[@t="e"]', ns))
                     for n in archive.namelist() if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'))
    sheets = read_sheets(path, {'All contracts':32, 'Positive snapshot':32})
    a, p = sheets['All contracts'], sheets['Positive snapshot']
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
