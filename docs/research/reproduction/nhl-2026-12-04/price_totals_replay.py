"""Check archived OU_price probabilities and the lineage of their training rows."""
import csv
import hashlib
import io
import json
import sys
import zipfile
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.special import ndtr

from structural_totals_replay import MASTER, ROOT, SCHEDULE, residual_adjustment, total_parameters, training_frame

V3 = "NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv"
V3_HASH = "17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8"


def paired(rows):
    return {r["game_id"]: r for r in rows if r["over_roi_eligible"] == r["under_roi_eligible"] == "1"}


def check_editions(master, later):
    assert len(master) == len(later) == 6551
    assert {r["game_id"]: r["analysis_week"] for r in master} == {
        r["game_id"]: r["analysis_week"] for r in later}
    original = paired(master)
    revised = paired(later)
    assert len(original) == 1707 and set(original) <= set(revised)
    for gid, row in original.items():
        assert row["total_source"] == "Workbook" and row["total_snapshot"] == "capture_time_unknown"
        for field in ("total_line", "over_price", "under_price", "total_source_row"):
            assert float(row[field]) == float(revised[gid][field])
    mixed = {gid for gid, row in revised.items()
             if row["over_price_audit_provenance"] != row["under_price_audit_provenance"]}
    assert mixed == set(revised) - set(original) == {"2021020191"}
    extra = revised["2021020191"]
    assert float(extra["under_price"]) == -110 and "SBR-12467" in extra["under_price_audit_provenance"]
    assert "Workbook" in extra["over_price_audit_provenance"]
    return original


def implied(odds):
    return 100 / (100 + odds) if odds > 0 else -odds / (100 - odds)


def push_mass(line, mean, sd):
    if not line.is_integer():
        return 0.
    upper = ndtr((line + .5 - mean) / sd)
    lower = ndtr((line - .5 - mean) / sd)
    return (upper - lower) / ndtr((mean + .5) / sd)


def replay(package, later_archive):
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    member, = [n for n in pins["members"] if "WALK_FORWARD_SEGMENT_PREDICTIONS" in n]
    with zipfile.ZipFile(later_archive) as archive:
        data = archive.read(V3)
        assert hashlib.sha256(data).hexdigest() == V3_HASH
        later = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    with zipfile.ZipFile(package) as archive:
        raw = json.loads(archive.read(SCHEDULE))
        master = list(csv.DictReader(io.StringIO(archive.read(MASTER).decode("utf-8-sig"))))
        saved = {}
        with io.TextIOWrapper(archive.open(member), encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                if row["track"] == "OU_price":
                    assert row["game_id"] not in saved
                    saved[row["game_id"]] = row
    quotes = check_editions(master, later)
    weeks = {int(row["game_id"]): int(row["analysis_week"]) for row in master}
    seasons, ids, phases, inputs, goals = zip(*training_frame(raw, weeks))
    mean, sd = total_parameters(np.asarray(inputs, dtype=float), np.asarray(goals), np.asarray(seasons))
    cohorts = defaultdict(list)
    for i, gid in enumerate(ids):
        if str(gid) in quotes:
            cohorts[seasons[i]].append(i)
    assert sum(map(len, cohorts.values())) == len(quotes)
    errors = defaultdict(list)
    result = {}
    for season, indices in sorted(cohorts.items()):
        updates = []
        for i in indices:
            gid = str(ids[i])
            quote = quotes[gid]
            line = float(quote["total_line"])
            over = implied(float(quote["over_price"]))
            under = implied(float(quote["under_price"]))
            anchor = over / (over + under)
            gap = bisect_right([-1, -.5, .5, 1], mean[i] - line)
            band = bisect_right([5.75, 6.75], line)
            fields = (phases[i], gap, band)
            if season >= 2023:
                row = saved[gid]
                assert row["champion_fields"] == "phase+forecast_gap_band+total_band"
                assert row["phase"] == phases[i] and row["champion_schema"] == "0"
                assert int(row["prediction_fit_through_season"]) == season - 1
                count, shift = residual_adjustment(errors, fields)
                assert count == int(row["champion_evidence_n"])
                push = push_mass(line, mean[i], sd[i])
                probability = np.clip(anchor + shift, .01, .99)
                assert abs(mean[i] - float(row["total_forecast"])) < 1e-8
                assert abs(sd[i] - float(row["total_sd"])) < 1e-8
                assert abs(anchor - float(row["anchor"])) < 1e-8
                delta = abs(probability - float(row["SegmentChampion_probability"]))
                push_error = abs(push - float(row["push_probability"]))
                assert max(delta, push_error) < 1e-8
                result[gid] = dict(season=season, line=line, shift=shift, evidence=count,
                                   over=float(quote["over_price"]), under=float(quote["under_price"]),
                                   source_row=quote["total_source_row"], push=push,
                                   error=delta, push_error=push_error,
                                   week=quote["analysis_week"], week_origin=quote["week_origin"])
            # A push supplies no binary residual. Never train on the last test season.
            if season < 2025 and goals[i] != line:
                updates.append((fields, float(goals[i] > line) - anchor))
        for fields, error in updates:
            for depth in range(len(fields) + 1):
                errors[fields[:depth]].append(error)
        print(season, "archived pairs", len(indices), "decisive rows added to later fits", len(updates), file=sys.stderr)
    assert result.keys() == saved.keys()
    return result


def exact_matches(result):
    with (ROOT / "league_srs_clock.csv").open() as stream:
        clocks = {r["game_id"]: r for r in csv.DictReader(stream)}
    with (ROOT / "selected_game_boards.csv").open() as stream:
        boards = {(r["game_id"], r["side"]): r for r in csv.DictReader(stream) if r["market"] == "Total"}
    with (ROOT / "all_available_price_tracks.csv").open() as stream:
        for row in csv.DictReader(stream):
            if row["track"] != "OU_price" or row["status"] != "LINE_AND_BOTH_PRICES_MATCH":
                continue
            gid = row["game_id"]
            values = result[gid]
            assert values["source_row"] == row["source_row"]
            for side, key in (("O", "over"), ("U", "under")):
                board = boards[gid, side]
                for field in ("capture_utc", "market_id", "response_sha256"):
                    assert board[field] == row[field]
                assert values["line"] == float(board["handicap"])
                price = 100 if board["american"] == "EVEN" else int(board["american"])
                assert values[key] == price
            assert clocks[gid]["capture_utc"] == row["capture_utc"]
            yield dict(game_id=gid, workbook_row=row["source_row"], capture_utc=row["capture_utc"],
                       team_clock_pass=clocks[gid]["team_clock_pass"], line=values["line"],
                       week=values["week"], week_origin=values["week_origin"], evidence=values["evidence"],
                       shift=f"{values['shift']:.10f}", push_probability=f"{values['push']:.10f}",
                       probability_error=f"{values['error']:.3g}", push_error=f"{values['push_error']:.3g}")


if __name__ == "__main__":
    result = replay(*map(Path, sys.argv[1:]))
    print(Counter(r["season"] for r in result.values()), file=sys.stderr)
    for key in ("error", "push_error"):
        print(key, max(r[key] for r in result.values()), file=sys.stderr)
    matches = list(exact_matches(result))
    writer = csv.DictWriter(sys.stdout, fieldnames=matches[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(matches)
