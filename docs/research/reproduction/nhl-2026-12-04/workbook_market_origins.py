"""Trace frozen workbook markets to literal cells, constants and dependent formulas."""
import csv
import hashlib
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from structural_totals_replay import MASTER, ROOT

SOURCE = "outputs/nhl_rebuild_2025/NHL_SOURCE_RECORDS_NORMALIZED.csv"
WORKBOOK = "upload/NHL_DB_Gamble91.xlsx"
CELLS = {"ml": "RS", "pl": "OPQ", "total": "TU"}


def source_cells(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as book:
        assert not any(name.startswith("xl/revisions/") for name in book.namelist())
        strings = ["".join(e.itertext()) for e in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    cells = defaultdict(dict)
    formulas = {}
    for cell in sheet.findall(".//{*}c"):
        ref = cell.get("r")
        column, number = re.fullmatch(r"([A-Z]+)([0-9]+)", ref).groups()
        if column not in {"C", "K", "L", "O", "P", "Q", "R", "S", "T", "U", "AL", "AM"}:
            continue
        value = cell.findtext("{*}v")
        if cell.get("t") == "s" and value is not None:
            value = strings[int(value)]
        cells[int(number)][column] = value
        formula = cell.find("{*}f")
        if formula is not None:
            formulas[ref] = (formula.text, formula.get("si"), formula.get("ref"))
    assert cells[1]["AL"] == "Date2" and cells[1]["AM"] == "Time"
    return cells, formulas


def origin(number, market, cells, formulas):
    columns = "".join(c for c in CELLS[market] if f"{c}{number}" in formulas)
    if not columns:
        return "literal"
    if columns in ("O", "S"):
        formula = formulas[f"{columns}{number}"][0]
        assert Decimal(formula) == Decimal(cells[columns])
        return "numeric_constant"
    assert columns in ("Q", "OPQ") and 2619 <= number <= 2629
    text, group, area = formulas["Q2619"]
    assert text == "IF(R2619>=-110,1.5,-1.5)" and area == "Q2619:Q2629"
    assert group and formulas[f"Q{number}"][1] == group
    expected = Decimal("1.5") if Decimal(cells["R"]) >= -110 else Decimal("-1.5")
    assert Decimal(cells["Q"]) == expected
    if columns == "OPQ":
        for col, source in (("O", "S"), ("P", "R")):
            assert formulas[f"{col}{number}"][0] == f"{source}{number}"
            assert cells[col] == cells[source]
        return "line_and_prices_from_ml"
    return "line_from_ml"


def market_values(market, cells, reversed_teams):
    if market == "total":
        prices = cells["U"].replace("(", "").replace(")", "").replace("EVEN", "100")
        over, under = prices.split("/")
        return {"total_line": cells["T"], "over_price": over, "under_price": under}
    left, right = CELLS[market][:2]
    away, home = (cells[right], cells[left]) if reversed_teams else (cells[left], cells[right])
    if market == "ml":
        return {"ml_away": away, "ml_home": home}
    line = Decimal(cells["Q"])
    return {"pl_away": -line if reversed_teams else line, "pl_price_away": away, "pl_price_home": home}


def audit(package, bundle):
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    with zipfile.ZipFile(package) as archive:
        master = list(csv.DictReader(io.StringIO(archive.read(MASTER).decode("utf-8-sig"))))
    with zipfile.ZipFile(bundle) as archive:
        raw = archive.read(WORKBOOK)
        source = archive.read(SOURCE)
    assert hashlib.sha256(raw).hexdigest() == "4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159"
    assert hashlib.sha256(source).hexdigest() == "544ae12fca6485420b9a05064eb3a1ea0ffd9a7c48e99f611845fe4a99aecbd6"
    mapped = {int(r["source_row"]): r for r in csv.DictReader(io.StringIO(source.decode("utf-8-sig")))}
    cells, formulas = source_cells(raw)
    counts = defaultdict(Counter)
    used = defaultdict(set)
    exceptions = []
    for game in master:
        for market in CELLS:
            if game[market + "_source"] != "Workbook":
                continue
            if market == "total":
                if game["over_roi_eligible"] != "1" or game["under_roi_eligible"] != "1":
                    continue
            elif game[market + "_eligible"] != "1":
                continue
            number = int(game[market + "_source_row"])
            original = cells[number]
            row = mapped[number]
            assert (row["game_id"], row["away"], row["home"], row["date"]) == (
                game["game_id"], game["away_abbr"], game["home_abbr"], game["date"])
            assert (original["K"], original["L"]) == (row["source_away"], row["source_home"])
            serial = original.get("C")
            entered = (date(1899, 12, 30) + timedelta(days=int(serial))).isoformat() if serial else ""
            assert entered == row["source_date"]
            assert not original.get("AL") and not original.get("AM")
            assert game[market + "_snapshot"] == "capture_time_unknown"
            kind = origin(number, market, original, formulas)
            values = market_values(market, original, row["reversed_orientation"] == "1")
            for field, value in values.items():
                assert Decimal(value) == Decimal(game[field]), (number, field, value, game[field])
            counts[game["season_end"], market][kind] += 1
            used[game["game_id"]].add(number)
            if kind != "literal" or row["identity_status"] != "exact":
                exceptions.append(dict(game_id=game["game_id"], market=market, workbook_row=number,
                                       origin=kind, identity=row["identity_status"], source_date=entered,
                                       league_date=game["date"]))
    assert len(used) == 2125 and len(set.union(*used.values())) == 2133
    assert sum(sum(c.values()) for c in counts.values()) == 5799
    test_pl = {r["game_id"] for r in master if r["season_end"] == "2025" and r["pl_eligible"] == "1"}
    assert len(test_pl) == 12
    with (ROOT / "historical_market_reference_all_editions.csv").open() as stream:
        assert test_pl.isdisjoint(r["game_id"] for r in csv.DictReader(stream))
    print("Games", len(used), "rows", len(set.union(*used.values())),
          "split across rows", sum(len(v) > 1 for v in used.values()), file=sys.stderr)
    for key, counter in sorted(counts.items()):
        print(key, dict(counter), file=sys.stderr)
    return exceptions


if __name__ == "__main__":
    records = audit(*map(Path, sys.argv[1:]))
    writer = csv.DictWriter(sys.stdout, fieldnames=records[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
