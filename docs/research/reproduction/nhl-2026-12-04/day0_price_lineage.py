"""Trace historical Day-0 controls. Never train, grade, or replace a price."""
import csv
import hashlib
import io
import runpy
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

from structural_totals_replay import MASTER
from workbook_market_origins import WORKBOOK, source_cells

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
CONTROL = "4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15"
FIELDS = {"ML": ("ml_away", "ml_home"), "PL": ("pl_price_away", "pl_price_home", "pl_away"),
          "OU": ("over_price", "under_price", "total_line")}
SOURCES = {"ML": "ml_source", "PL": "pl_source", "OU": "total_source"}
META = {"date": "date", "away": "away_abbr", "home": "home_abbr", "year": "season_end",
        "week": "analysis_week"}
KEEP = {"game_id", "game_type", "validation_role", *META.values(), *SOURCES.values(),
        *sum(FIELDS.values(), ()), "ml_previous_source", "ml_previous_away", "ml_previous_home",
        "ml_source_row", "pl_source_row", "total_source_row", "total_snapshot", "ml_direct_selected_book",
        "day0_market_class", "day0_total_line", "day0_line_class", "day0_price_class",
        "totals_market_status_v11", "total_line_eligible", "under_price_audit_provenance"}


def checked(raw, expected):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("input digest mismatch")
    return raw


def rows(raw, fields):
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        yield {key: row[key] for key in fields if key in row}


def games(raw):
    table = list(rows(raw, KEEP))
    result = {r["game_id"]: r for r in table}
    assert len(result) == len(table) == 6551
    return result


def controls(raw):
    result = defaultdict(dict)
    for row in rows(raw, {*META, "early", "game_id", "market", "side", "odds", "p_market",
                          "segment", "book_source"}):
        pair = result[row["game_id"], row["market"]]
        if row["side"] in pair:
            raise ValueError("duplicate side")
        pair[row["side"]] = row
    for (_, market), pair in result.items():
        if set(pair) != set(sides(market)):
            raise ValueError("incomplete market")
    return result


def sides(market):
    return ("over", "under") if market == "OU" else ("away", "home")


def lineage(old, new, market):
    fields = FIELDS[market]
    if not all(old[c] for c in fields):
        return "incomplete_before" if any(old[c] for c in fields) else "absent_before"
    if any(float(old[c]) != float(new[c]) for c in fields):
        return "values_changed"
    key = SOURCES[market]
    return "same_values_new_source" if old[key] != new[key] else "same_values_and_source"


def router():
    path = REPO / "legacy_models/nhl_day0/day0_production.py"
    checked(path.read_bytes().replace(b"\r\n", b"\n"),
            "ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579")
    return runpy.run_path(str(path))


def strength(rt, g):
    return max(rt["no_vig"](g["ml_away"], g["ml_home"]))


def verify_pair(rt, g, market, pair):
    values = [float(g[c]) for c in FIELDS[market]]
    probs = rt["no_vig"](*values[:2])
    for i, side in enumerate(sides(market)):
        r = pair[side]
        assert all(r[c] == g[d] for c, d in META.items())
        assert r["early"] == str(int(r["week"]) <= 7)
        assert r["book_source"] == g[SOURCES[market]]
        assert float(r["odds"]) == values[i] and float(r["p_market"]) == probs[i]
        if market == "ML":
            label = rt["ml_segment"](values[i])
        elif market == "PL":
            assert abs(values[2]) == 1.5
            label = rt["pl_segment"](values[2] * (-1 if i else 1), strength(rt, g))
        else:
            label = rt["total_segment"](side, values[2])
        assert r["segment"] == label


def source_relation(g):
    if g["ml_source"] != g["pl_source"]:
        return "different_sources"
    return "same_row" if g["ml_source_row"] == g["pl_source_row"] else "different_rows"


def inputs(db, downloads, recovered):
    with sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("BEGIN")
        name = "NHL_DAY0_20261112/inputs/OBSERVED_PRICE_ALL_CONTROLS.csv"
        assert conn.execute("select original_name from md_source_files where sha256=?", (CONTROL,)).fetchone() == (name,)
        raw = b"".join(b for b, in conn.execute(
            "select data from md_source_file_chunks where sha256=? order by chunk_no", (CONTROL,)))
    assert checked(raw, CONTROL) == (REPO / "tests/golden/fixtures" / name).read_bytes()
    with ZipFile(downloads / "NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip") as z:
        old = games(checked(z.read(MASTER), "9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f"))
    with ZipFile(recovered / "NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip") as z:
        v3 = games(checked(z.read("NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv"),
                           "17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8"))
    v13 = games(checked((downloads / "NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),
                        "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"))
    with ZipFile(recovered / "NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        cells, formulas = source_cells(checked(z.read(WORKBOOK),
            "4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159"))
    assert cells[707]["U"] == "EVEN/-1" and "SBR-12467" in v3["2021020191"]["under_price_audit_provenance"]
    assert cells[2630]["T"] == "9.5" and cells[2630]["U"].strip() == "+125/-165"
    assert not any(c in formulas for c in ["U707", "T2630", "U2630"])
    return controls(raw), old, v3, v13


def csv_text(header, data):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(data)
    return out.getvalue()


def audit(pairs, old, v3, v13):
    rt = router()
    assert set(old) == set(v3) == set(v13)
    expected, added = set(), set()
    for gid, g in v13.items():
        for c in (*META.values(), "game_type", "validation_role"):
            assert old[gid][c] == v3[gid][c] == g[c]
        for market, fields in FIELDS.items():
            if any(g[c] != v3[gid][c] for c in (*fields, SOURCES[market])):
                assert market == "OU" and g["date"] == "2024-03-02"
                assert not any(v3[gid][c] for c in fields)
                assert g["total_snapshot"] == "historical_current_page"
                assert g["total_line_eligible"] == "0" and g["totals_market_status_v11"] == "missing_total_market"
                added.add(gid)
            if g["game_type"] == "R" and all(g[c] for c in fields):
                expected.add((gid, market))
    assert set(pairs) == expected and len(expected) == 10235
    assert len(added) == 13 and added == {k for k, g in v13.items() if g["date"] == "2024-03-02"}
    summary, comparison, flags = Counter(), [], []
    for (gid, market), pair in sorted(pairs.items()):
        g, prior = v13[gid], old[gid]
        verify_pair(rt, g, market, pair)
        source = g[SOURCES[market]]
        link = source_relation(g) if market == "PL" else ""
        status = lineage(prior, g, market)
        key = (g["season_end"], g["validation_role"], market, source, status, link)
        summary[key] += 1
        info = [gid, g["date"], g["validation_role"], market]
        if market == "PL" and g["ml_previous_source"] == "Workbook":
            assert link == "different_sources" and prior["ml_source"] == g["pl_source"] == "Workbook"
            assert float(prior["ml_source_row"]) == float(g["pl_source_row"])
            assert all(float(g["ml_previous_" + s]) == float(prior["ml_" + s]) for s in sides("ML"))
            assert all(float(g[c]) == float(prior[c]) for c in FIELDS["PL"])
            a, b = strength(rt, prior), strength(rt, g)
            before, after = [rt["pl_segment"](-1.5, s) for s in (a, b)]
            comparison.append([*info, int(float(g["pl_source_row"])), g["ml_direct_selected_book"],
                               f"{a:.10f}", f"{b:.10f}", before, after, int(before != after)])
        if market == "OU":
            if gid in added:
                flags.append([*info, "v13_only_historical_page", ""])
            if status == "incomplete_before":
                assert gid == "2021020191" and float(g["under_price"]) == -110
                flags.append([*info, "workbook_over_archive_under", 707])
            if g["day0_market_class"] != "observed":
                assert gid == "2024020057" and g["day0_line_class"] == "replaced_outlier_inferred"
                assert float(g["total_line"]) == 9.5 and float(g["day0_total_line"]) == 6
                assert g["day0_price_class"] == "both_prices_inferred"
                flags.append([*info, "raw_line_differs_from_inferred", 2630])
    assert len(flags) == 15 and len(comparison) == 313
    return {
        "day0_price_sources.csv": csv_text("season_end role market source change_from_oct6 pl_link_to_ml games",
                                            [(*k, n) for k, n in sorted(summary.items())]),
        "day0_pl_source_comparison.csv": csv_text(
            "game_id date role market workbook_row later_book original_strength later_strength original_bucket later_bucket changed",
            comparison),
        "day0_total_exceptions.csv": csv_text("game_id date role market finding workbook_row", flags),
    }
