"""Independent integrity check of NHL week, rolling history and SRS inputs."""
import csv
import hashlib
import io
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from itertools import groupby
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import numpy as np

from league_srs_clock import ledger, pinned_rows, MASTER_SHA
from workbook_market_origins import SOURCE, WORKBOOK
from structural_totals_replay import SCHEDULE, ROOT

V3 = "NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv"
ARCHIVE = "dfb94dd852ab411f81c2bc52288a0dff1205e51d4a2e9d112f8533a6cc6c0d04"
RAW = "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8"
ZONE = ZoneInfo("America/New_York")


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def formula_text(cell, groups, number):
    formula = cell.find("{*}f")
    if formula is None:
        return ""
    if formula.text:
        return formula.text
    start, expression = groups[formula.get("si")]
    return re.sub(r"C(\d+)", lambda m: "C" + str(int(m[1]) + number - start), expression)


def date_week(expression, cells):
    def number(ref):
        c = cells["C" + ref]
        assert c.find("{*}f") is None
        return int(c.findtext("{*}v"))
    if re.fullmatch(r"_xlfn\.CEILING\.MATH\(\(C\d+-C\$2\)/7\)", expression):
        a, b = re.findall(r"C\$?(\d+)", expression)
        return math.ceil((number(a) - number(b)) / 7)
    assert re.fullmatch(r"TRUNC\(1\+\((C\d+-\$C\$496|\$C\$498-C\d+)\)/7,0\)(-1)?", expression)
    a, b = re.findall(r"C\$?(\d+)", expression)
    return math.trunc(1 + (number(a) - number(b)) / 7) - int(expression.endswith("-1"))


def weeks(bundle):
    assert sha(bundle.read_bytes()) == ARCHIVE
    with ZipFile(bundle) as z:
        normalized, workbook = z.read(SOURCE), z.read(WORKBOOK)
    with ZipFile(io.BytesIO(workbook)) as z:
        strings = ["".join(e.itertext()) for e in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    cells = {c.get("r"): c for c in sheet.findall(".//{*}c")}
    assert [strings[int(cells[r].findtext("{*}v"))] for r in ("B1", "D1")] == ["WEEK", "Net $"]
    groups = {}
    for ref, cell in cells.items():
        f = cell.find("{*}f")
        if re.fullmatch(r"B\d+", ref) and f is not None and f.text and f.get("si"):
            groups[f.get("si")] = int(ref[1:]), f.text
    mapped, exceptions, counts = {}, [], Counter()
    for row in csv.DictReader(io.StringIO(normalized.decode("utf-8-sig"))):
        n, gid = int(row["source_row"]), row["game_id"]
        cell = cells["B" + str(n)]
        stored = cell.findtext("{*}v")
        expression = formula_text(cell, groups, n)
        kind, note, alternate = "literal", "", ""
        if "#REF!" in expression:
            assert n == 731 and stored == "#REF!" and not row["source_week"]
            kind, note = "broken_ref", "elapsed_week_fallback"
        elif expression.startswith("IF("):
            assert n == 159 and expression == "IF(D159>0,1,0)"
            assert cells["D159"].findtext("{*}f") == "E159*1.55"
            kind, note = "net_dependency", "pregame_week_unverified"
        elif expression:
            kind = "date_formula"
            assert date_week(expression, cells) == int(stored)
            ref = int(re.search(r"C(\d+)", expression)[1])
            if ref != n:
                counts["other_row"] += 1
                if "C" + str(n) not in cells:
                    note = "same_row_date_missing"
                else:
                    value = date_week(re.sub(r"C\d+", "C" + str(n), expression), cells)
                    if value != int(stored):
                        alternate = value
                        note = "invalid_same_row_week" if value < 1 else "same_row_week_differs"
        if kind != "broken_ref":
            assert stored == row["source_week"]
            if gid:
                assert mapped.setdefault(gid, int(stored)) == int(stored)
        counts[kind] += 1
        counts["unmapped"] += not gid
        if note:
            exceptions.append(dict(source_row=n, game_id=gid, date=row["date"], formula=expression,
                                   original=stored, hypothetical_same_row=alternate, issue=note))
    return mapped, counts, exceptions


def components(games, teams):
    sets = {t: {t} for t in teams}
    for g in games:
        group = sets[g["home_team_abbr"]] | sets[g["away_team_abbr"]]
        for t in group:
            sets[t] = group
    return {frozenset(group) for group in sets.values()}


def rating(games, teams, prior=None):
    # Fit goal differences directly. Ridge rows represent five prior games per team.
    lookup = {t: i for i, t in enumerate(teams)}
    size = len(teams)
    design = np.zeros((len(games) + size, size))
    target = np.zeros(len(design))
    for i, g in enumerate(games):
        design[i, lookup[g["home_team_abbr"]]] = 1
        design[i, lookup[g["away_team_abbr"]]] = -1
        target[i] = g["home_score"] - g["away_score"]
    if prior is None:
        design[-1] = 1
    else:
        design[-size:] = np.sqrt(5) * np.eye(size)
        target[-size:] = np.sqrt(5) * np.asarray(prior, dtype=float)
    result, _, rank, _ = np.linalg.lstsq(design, target, rcond=None)
    if prior is None:
        # During 2020-21 the regular-season schedule had four disconnected groups.
        # Minimum-norm least squares centers each component separately.
        groups = components(games, teams)
        assert rank == size - len(groups) + 1
        assert all(abs(sum(result[lookup[t]] for t in group)) < 1e-8 for group in groups)
    else:
        assert rank == size
    return dict(zip(teams, result - result.mean()))


def team_fields(past, day):
    n = len(past)
    wins = sum(gf > ga for _, gf, ga in past)
    days = (day - past[-1][0]).days if past else None
    assert days is None or days > 0
    info = dict(games_before=n, wins_before=wins, win_pct_before=wins / n if n else None,
                days_since_game=days, back_to_back=int(days == 1) if n else None,
                history_through=past[-1][0].isoformat() if n else None)
    for k in (5, 10):
        recent = past[-k:]
        for index, key in ((1, "gf"), (2, "ga")):
            info[f"{key}_last{k}"] = sum(r[index] for r in recent) / len(recent) if recent else None
    return info


def compare(row, fields):
    error = 0.
    for name, value in fields.items():
        observed = row[name]
        if value is None or isinstance(value, str):
            assert observed == (value or ""), (row["game_id"], name, observed, value)
        else:
            assert observed and abs(float(observed) - value) < 1e-8, (row["game_id"], name, observed, value)
            error = max(error, abs(float(observed) - value))
    return error

def audit(package, direct, bundle):
    source, counts, issues = weeks(bundle)
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert sha(package.read_bytes()) == pins["package_sha256"]
    with ZipFile(package) as z:
        raw = z.read(SCHEDULE)
    assert sha(raw) == RAW
    by_year = defaultdict(list)
    for g in json.loads(raw):
        if 2020 <= g["season"] <= 2025 and g["game_type"] in ("R", "P") and g["game_state"] in ("OFF", "FINAL"):
            g["day"] = datetime.fromisoformat(g["game_time"]).astimezone(ZONE).date()
            by_year[g["season"]].append(g)
    master = {r["game_id"]: r for r in pinned_rows(direct, V3, MASTER_SHA)}
    exact = {r["game_id"]: r for r in ledger("v3_exact_pair_clocks")}
    seen, detail, annual, last = set(), [], [], {}
    assert len(by_year[2020]) == 1200
    diagnostics = []
    for year in range(2020, 2026):
        games = sorted(by_year[year], key=lambda g: (g["day"], g["game_id"]))
        teams = sorted({g[s + "_team_abbr"] for g in games for s in ("home", "away")})
        if year == 2020:
            regular = [g for g in games if g["game_type"] == "R"]
            groups = components(regular, teams)
            last = rating(regular, teams)
            continue
        prior = {t: last.get("ARI" if t == "UTA" else t) for t in teams}
        warm = np.array([prior[t] or 0. for t in teams])
        history, regular, snapshots = defaultdict(list), [], []
        summary = Counter()
        max_error = 0.
        for day, group in groupby(games, key=lambda g: g["day"]):
            slate = list(group)
            ratings = rating(regular, teams, warm)
            lag = next(((d, values) for d, values in reversed(snapshots) if d <= day - timedelta(days=7)), None)
            regimes = set()
            assert len({g[s + "_team_abbr"] for g in slate for s in ("home", "away")}) == 2 * len(slate)
            for g in slate:
                gid = str(g["game_id"])
                assert gid not in seen
                seen.add(gid)
                r = master[gid]
                postseason = g["game_type"] == "P"
                elapsed = 1 + (day - games[0]["day"]).days // 7
                week = source.get(gid, 90 + (g["playoff_round"] or 1) if postseason else elapsed)
                early = 1 <= week <= 7 and not postseason
                origin = ("recorded_source_week" if gid in source else
                          "reconstructed_90_plus_official_round" if postseason else "reconstructed_elapsed_season_week")
                info = dict(season_end=year, date=day.isoformat(), start_time_utc=g["game_time"],
                            feature_cutoff_exclusive=day.isoformat(), game_type=g["game_type"],
                            season_week=elapsed, source_week=source.get(gid), analysis_week=week, week_origin=origin,
                            week_90_playoff_exception=int(week == 90 and postseason), is_postseason=int(postseason),
                            srs_input_regime="previous_season" if early else "current_season_pregame")
                for s in ("away", "home"):
                    team = g[s + "_team_abbr"]
                    values = team_fields(history[team], day)
                    values.update(abbr=team, pregame_srs=ratings[team], prior_season_srs=prior[team],
                                  srs_slope_7d=ratings[team] - lag[1][team] if lag else None,
                                  model_srs=(prior[team] or 0.) if early else ratings[team],
                                  srs_source_season=year - int(early))
                    info.update({s + "_" + k: v for k, v in values.items()})
                info["srs_home_minus_away"] = info["home_pregame_srs"] - info["away_pregame_srs"]
                gap = info["home_model_srs"] - info["away_model_srs"]
                info["model_srs_home_minus_away"] = gap
                error = compare(r, info)
                max_error = max(max_error, error)
                summary["checks"] += len(info)
                summary["date_differences"] += g["game_date"] != day.isoformat()
                summary["recorded"] += gid in source
                summary["week90"] += info["week_90_playoff_exception"]
                summary["prior"] += early
                if early:
                    a, h = [info[s + "_abbr"] for s in ("away", "home")]
                    if prior[a] is None or prior[h] is None:
                        summary["missing_prior"] += 1
                    elif not any({"ARI" if a == "UTA" else a, "ARI" if h == "UTA" else h} <= group
                                 for group in groups):
                        summary["cross_group"] += 1
                if not postseason:
                    regimes.add(early)
                    if early != (elapsed <= 7):
                        other = ((info["home_prior_season_srs"] or 0.) - (info["away_prior_season_srs"] or 0.)
                                 if elapsed <= 7 else info["srs_home_minus_away"])
                        diagnostics.append(dict(game_id=gid, date=info["date"], away=info["away_abbr"],
                                                home=info["home_abbr"], analysis_week=week, elapsed_week=elapsed,
                                                origin=origin, original_gap=f"{gap:.10f}",
                                                elapsed_gap=f"{other:.10f}", sign_flip=int(gap * other < 0)))
                        summary["switch"] += 1
                        summary["sign_flip"] += int(gap * other < 0)
                        summary["gap_abs"] += abs(gap - other)
                        summary["max_gap"] = max(summary["max_gap"], abs(gap - other))
                if gid in exact or gid in {"2020020682", "2021020216"}:
                    item = exact.get(gid, {})
                    detail.append(dict(game_id=gid, date=info["date"], away=info["away_abbr"], home=info["home_abbr"],
                                       source_week=info["source_week"], elapsed_week=elapsed, analysis_week=week,
                                       regime=info["srs_input_regime"], latest_away=info["away_history_through"],
                                       latest_home=info["home_history_through"], slope_reference=lag[0] if lag else "",
                                       strength_gap=f"{gap:.10f}", current_gap=f"{info['srs_home_minus_away']:.10f}",
                                       max_error=f"{error:.5g}", input_status=item.get("input_status", "WEEK_AUDIT"),
                                       enrollment="BLOCKED"))
            summary["mixed_dates"] += len(regimes) > 1
            snapshots.append((day, ratings))
            # Append the entire date only after all of its features have been checked.
            for g in slate:
                for s, other in (("home", "away"), ("away", "home")):
                    history[g[s + "_team_abbr"]].append((day, g[s + "_score"], g[other + "_score"]))
                if g["game_type"] == "R":
                    regular.append(g)
        preceding_groups = len(groups)
        if year < 2025:
            last = rating(regular, teams)
            groups = components(regular, teams)
        keys = "checks date_differences recorded week90 prior cross_group missing_prior switch sign_flip mixed_dates".split()
        annual.append(dict(season_end=year, games=len(games), game_dates=len(snapshots), prior_groups=preceding_groups,
                           **{k: summary[k] for k in keys}, max_error=f"{max_error:.6g}",
                           sum_gap_change=f"{summary['gap_abs']:.9f}", max_gap_change=f"{summary['max_gap']:.9f}"))
    assert seen == master.keys() and len(seen) == 6551
    assert set(source).issubset(seen) and len(detail) == 12
    assert all(r["input_status"] == "WEEK_AUDIT" or (not r["source_week"] and r["analysis_week"] == r["elapsed_week"] > 7) for r in detail)
    assert len(source) == 2130 and sum(r["recorded"] for r in annual) == len(source)
    return annual, detail, issues, counts, diagnostics


def shadow_tag(playoff, week, gap):
    # This is the October 6 challenger description, separate from the v0.1 router.
    return not playoff and week >= 8 and abs(gap) <= .25 and abs(gap) < .5


def shadow_check(package, diagnostics):
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert sha(package.read_bytes()) == pins["package_sha256"]
    prefix = "outputs/nhl_segments_2025/"
    with ZipFile(package) as archive:
        registry = archive.read(prefix + "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.csv")
        forecasts = archive.read(prefix + "NHL_WALK_FORWARD_SEGMENT_PREDICTIONS_2023_2025.csv")
    assert sha(registry) == "51a7152c44982ed2119e8e457994821b9c2b9c3c5950382f68cefe316c65d9c1"
    assert sha(forecasts) == "d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902"
    rule, = [r for r in csv.DictReader(io.StringIO(registry.decode("utf-8-sig")))
             if r["track"] == "ML_outcome" and r["challenger"] == "OffsetLinear"]
    label = rule["frozen_nominated_cell"]
    assert label == "phase=Week 8+ regular | rating_direction=Near equal | strength_gap_band=<0.5"
    shifts = {r["game_id"]: r for r in diagnostics}
    candidates = {r["game_id"]: r for r in ledger("v3_exact_pair_clocks")}
    captured = {r["game_id"] for r in ledger("selected_game_boards")}
    assert captured.isdisjoint(shifts)
    stats = defaultdict(Counter)
    seen = set()
    for row in csv.DictReader(io.StringIO(forecasts.decode("utf-8-sig"))):
        if row["track"] != "ML_outcome":
            continue
        gid = row["game_id"]
        assert gid not in seen
        seen.add(gid)
        week, gap = int(row["analysis_week"]), float(row["strength_diff"])
        playoff = row["game_type"] == "P"
        tagged = shadow_tag(playoff, week, gap)
        assert tagged == (row["champion_cell"] == label)
        alt = tagged
        if gid in shifts:
            d = shifts[gid]
            assert week == d["analysis_week"] and abs(gap - float(d["original_gap"])) < 1e-8
            alt = shadow_tag(playoff, d["elapsed_week"], float(d["elapsed_gap"]))
        count = stats[row["season_end"]]
        count["games"] += 1
        count["tagged"] += tagged
        count["gap_only"] += not playoff and week >= 8 and abs(gap) < .5
        count["added"] += alt and not tagged
        count["lost"] += tagged and not alt
        count["selected_boards"] += tagged and gid in captured
        count["same_prices"] += tagged and gid in candidates
        count["same_prices_clocks_clear"] += tagged and gid in candidates and candidates[gid]["input_status"] == "CLOCKS_CLEAR_ONLY"
    assert len(seen) == 4198 and captured.issubset(seen)
    return [dict(season_end=year, **count) for year, count in sorted(stats.items())]

if __name__ == "__main__":
    annual, detail, issues, counts, diagnostics = audit(*map(Path, sys.argv[1:]))
    print(json.dumps(dict(annual=annual, detail=detail, issues=issues, counts=counts, diagnostics=diagnostics, shadow=shadow_check(Path(sys.argv[1]), diagnostics)), default=str, indent=2))
