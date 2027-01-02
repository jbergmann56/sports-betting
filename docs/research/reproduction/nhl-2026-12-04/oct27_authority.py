"""Hash-linked NHL evidence for October 2026. No scorer execution, prices for use, or settlement."""
import csv
import io
import json
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from zipfile import ZipFile

from day0_forward import csv_report, source

PACKAGE = "NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip"
ROLLOUT = "NHL_EXTERNAL_BASELINES_2026-11-17/inputs/nhl_models/NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip"
FIRST = "nhl_rebuild/day0_first_slate_2026_10_27/"
PROD = "NHL-OU-DAY0-V1-2026-10-25"
CHALLENGER = "NHL V15 Conditional Count"
DAY = "2026-10-27"


def member(z, name, digest=None):
    assert z.namelist().count(name) == 1
    body = z.read(name)
    if digest:
        source.checked(body, digest)
    return body


def archive(z, name, digest):
    return ZipFile(io.BytesIO(member(z, name, digest)))


def linked(z, records, log):
    for label, digest in records.items():
        matches = [name for name in z.namelist() if not name.endswith("/") and
                   sha256(z.read(name)).hexdigest() == digest]
        assert len(matches) == 1, label
        assert label not in log
        log[label] = dict(field=label, path=matches[0], sha256=digest)


def paired(row, quote, game, h, v, original):
    """Read only the stored probability triplets, ignoring all reported returns."""
    assert row["game_id"] == str(game["id"]) and row["start_utc"] == game["startTimeUTC"]
    label = game["awayTeam"]["abbrev"]+" @ "+game["homeTeam"]["abbrev"]
    assert row["game"] == h["game"] == label == quote["away"]+" @ "+quote["home"]
    assert row["date"] == quote["date"] == v["date"] == DAY
    assert v["game"] == label.replace(" ", "") and row["selection"] == h["selection"] == v["selection"]
    assert row["market"] == "OU" and row["model"] in (PROD, CHALLENGER)
    assert row["line"] == h["line"] == float(quote["total"]) == float(v["total"])
    assert row["american_odds"] == h["american_odds"] == int(quote[row["selection"].lower()+"_price"]) == float(v["odds"])
    assert row["source_label"] == "BetUS direct page" and h["wager_authorized"] is False
    vec = [row["model_p_"+k] for k in ("win", "loss", "push")]
    assert all(0 <= x <= 1 for x in vec) and abs(sum(vec)-1) < 1e-10
    if row["model"] == PROD:
        assert vec == [original["model_p_"+k] for k in ("win", "loss", "push")]
        assert vec[0] == h["day0_p"]
    else:
        assert original["model_p_win"] is None and vec[0] == h["v15_p"]
        assert vec == [float(v["p_"+k]) for k in ("win", "loss", "push")]
    return vec


def sizing_status(r):
    status = r["status"]
    if status == "SIZING_BLOCKED_NO_CALIBRATED_POSTERIOR":
        assert r["adjusted_kelly"] == r["recommended_stake"] == ""
    elif status == "NO_NORMAL_WAGER":
        assert float(r["adjusted_kelly"]) == float(r["recommended_stake"]) == 0
    else:
        raise ValueError("unknown sizing status")
    return status


def audit(downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    log = {}
    raw = source.checked((downloads/PACKAGE).read_bytes(),
                         "c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be")
    with ZipFile(io.BytesIO(raw)) as top, archive(top, ROLLOUT,
            "c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91") as z:
        with archive(z, "NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip",
                     "956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91") as inner:
            spec = json.loads(member(inner, "NHL_OU_DAY0_MODEL_SPEC_V5.json",
                              "20748ba922247eb9328e1fc78f78db6f90dc59dfde467a5ada6e0c8580a09bef"))
        assert spec["kelly"]["no_generic_double_haircut"] is True
        assert {s["segment_id"] for s in spec["segments"]} == {
            "V13_BPLUS_OVER_OFFENSE_ACCEL", "V13_B_OVER_RECENT_GA_SHOCK", "V13_LEAN_UNDER_GAP_GF10"}
        def read(name):
            return json.loads(member(z, name))

        def table(name):
            return list(csv.DictReader(io.StringIO(member(z, name).decode("utf-8-sig"))))

        authority = read("nhl_rebuild/NHL_DAY0_PRODUCTION_AUTHORITY_2026_10_26.json")
        assert not authority["wagering_authorized"] and authority["authorized_stake_usd"] == 0
        assert authority["scoring_rules"]["adjusted_kelly"].startswith("N/A until posterior-aware")
        snap = read(FIRST+"2026_10_27_DAY0_PROSPECTIVE_SNAPSHOT.json")
        manifest = read(FIRST+"v15_challenger/frozen_run_manifest.json")
        merge = read(FIRST+"merged/2026_10_27_MERGE_MANIFEST.json")
        for doc in (snap, manifest):
            linked(z, {k: val for k, val in doc.items() if k.endswith("_sha256")}, log)
        linked(z, merge["source_hashes"], log)
        assert len(log) == 12 and log["v15_history_and_market_manifest"]["path"] == FIRST+"v15_challenger/frozen_run_manifest.json"
        assert snap["quote_quality"] == "OBSERVED_WEB_PAGE_QUOTE__NO_INDEPENDENT_CAPTURE_TIMESTAMP"
        assert snap["bookmaker"] == "BetUS" and snap["models"]["OU"] == PROD
        assert snap["authorization_status"] == "RESEARCH_ONLY_ZERO_STAKES"
        assert manifest["totals_authority"] == "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
        assert manifest["automatic_bets_enabled"] is False and not merge["wager_authorized"]
        assert manifest["history_last_date"] == max(r["date"] for r in table(log["history_sha256"]["path"])) == "2026-10-25"
        coeff = read(log["frozen_coefficients_sha256"]["path"])
        assert coeff["implementation_sha256"] == snap["scorer_sha256"]
        assert coeff["controls_sha256"] == snap["training_control_sha256"]
        assert coeff["max_training_season_end"] == 2025
        assert coeff["created_utc"] == snap["created_utc"]
        schedule = read(log["schedule_sha256"]["path"])
        days = [d for d in schedule["gameWeek"] if d["date"] == DAY]
        assert len(days) == 1
        games = {str(g["id"]): g for g in days[0]["games"]}
        assert len(games) == len(days[0]["games"]) == 11
        assert datetime.fromisoformat(snap["created_utc"]) < min(datetime.fromisoformat(g["startTimeUTC"]) for g in games.values())
        quotes = table(log["quotes_sha256"]["path"])
        by_game = {r["away"]+" @ "+r["home"]: r for r in quotes}
        assert len(by_game) == len(quotes) == 10
        rows = read(FIRST+"merged/2026_10_27_UNIFIED_CHAMPION_CHALLENGER_BOARD.json")
        head = read(FIRST+"merged/2026_10_27_TOTALS_HEAD_TO_HEAD.json")
        contracts = read(log["day0_frozen"]["path"])
        alt = table(log["v15_independently_scored"]["path"])
    assert len(contracts) == 120 and len(rows) == 132 and len(head) == len(alt) == 20
    assert all(r["adjusted_kelly"] is None and r["authorized_stake_usd"] == 0 for r in contracts+rows)
    assert Counter(sizing_status(r) for r in alt) == {"SIZING_BLOCKED_NO_CALIBRATED_POSTERIOR": 7, "NO_NORMAL_WAGER": 13}
    assert {r["game_id"] for r in contracts} == set(snap["game_ids"])
    sides = Counter((r["game_id"], r["market"], r["selection"], r["line"], r["american_odds"])
                    for r in contracts)
    assert len(sides) == 60 and set(sides.values()) == {2}
    assert all(r["research_status"] == "NOT_SCORED_PENDING_CERTIFIED_2026_27_CURRENT_SEASON_FEATURES"
               for r in contracts if r["model"] == CHALLENGER)
    assert all(games[r["game_id"]]["startTimeUTC"] == r["start_utc"] and r["date"] == DAY for r in rows)
    assert all(r["source_label"] == "BetUS direct page" for r in contracts)
    assert set(snap["missing_game_ids"]) == {"2026020190"}
    assert set(games)-set(snap["game_ids"]) == set(merge["missing_game_ids"]) == {"2026020190"}
    assert Counter(r["game_id"] for r in rows) == {k: 12 for k in games}
    original = {(r["game_id"], r["model"], r["selection"]): r for r in contracts if r["market"] == "OU"}
    side = {(r["game"], r["selection"]): r for r in head}
    independent = {(r["game"], r["selection"]): r for r in alt}
    assert len(original) == 40 and len(side) == len(independent) == 20
    pairs = defaultdict(dict)
    for r in rows:
        gid = r["game_id"]
        if gid == "2026020190":
            assert r["line"] is None and r["american_odds"] is None and r["model_p_win"] is None
            continue
        if r["market"] != "OU":
            continue
        g, m, s = r["game"], r["model"], r["selection"]
        assert (m, s) not in pairs[gid]
        pairs[gid][m, s] = paired(r, by_game[g], games[gid], side[g, s],
                                  independent[g.replace(" ", ""), s], original[gid, m, s])
    assert set(pairs) == set(snap["game_ids"])
    for items in pairs.values():
        for model in (PROD, CHALLENGER):
            w, l, p = items[model, "Over"]
            assert max(abs(a-b) for a, b in zip((l, w, p), items[model, "Under"])) < 1e-10
    summary = []
    for gid, game in sorted(games.items()):
        state = "BLOCKED_NO_PAIRED_QUOTE" if gid not in pairs else "ARCHIVED_UNVERIFIED_QUOTE_CLOCK"
        summary.append(dict(game_id=gid, away=game["awayTeam"]["abbrev"], home=game["homeTeam"]["abbrev"],
                            start_utc=game["startTimeUTC"], source="BetUS", evidence=state,
                            totals_sides_checked=len(pairs.get(gid, {}))//2, enrollment="BLOCKED"))
    return {"oct27_authority_links.csv": csv_report(list(log.values())),
            "oct27_contract_status.csv": csv_report(summary)}
