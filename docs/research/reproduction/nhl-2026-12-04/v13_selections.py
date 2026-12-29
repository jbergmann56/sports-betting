"""Audit archived V13 membership and source timing. Does not execute segment rules."""
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import count_input as ci
import count_v6_training as c
import day0_price_lineage as day
import day0_totals_attribution as att
import league_srs_clock as clock
import pre2023_quote_lineage as timed
import workbook_market_origins as wb
from direct_day0 import saved
from november_linkage import pin, write_once
from count_forward import HERE, records, table

REPORTS = "b2023f35848f24d073046c9612a9a6075c65a3a4cc051e2d067327cdc0271503"
SCHEDULES = (
    ("pre2023_official_club_schedules.zip", "pre2023_official_schedule_manifest.json",
     "04f977e312b96b2eacb3a87c7de1f3e6b376638502388c2841e65378b11c4a59"),
    ("gs_v13_clubs.zip", "gs_v13_receipts.json",
     "db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e"))
FIELDS = ("total_line", "over_price", "under_price")


def history(root):
    with ZipFile(root.parent/c.AUTH) as outer:
        blob = pin(outer.read(c.PREFIX+"NHL_original_Day0_V13_history.zip"), c.V13)
    with ZipFile(BytesIO(blob)) as z:
        games = records(pin(z.read("NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"), c.MASTER))
        spec = json.loads(pin(z.read("NHL_OU_DAY0_MODEL_SPEC_V5.json"), ci.V5))
        rules = records(pin(z.read("NHL_OU_V13_SEGMENT_REGISTRY.csv"), ci.REG))
        ci.registry(z, spec, rules)
        summary = records(z.read("NHL_OU_V13_VALIDATION.csv"))
    registry = {r["segment_id"]: r for r in rules}
    assert len(games) == len({g["game_id"] for g in games}) == 6551
    for g in games:
        assert g["v13_authority_version"] == "NHL-OU-DAY0-AUTH-V5-2026-10-08"
        assert (g["v13_final_tier"] == "Pass") == (g["v13_selection"] == "")
        if g["v13_rule_tier"] != "Pass":
            rule = registry[g["v13_segment"]]
            assert rule["tier"] == g["v13_rule_tier"]
            if g["v13_selection"]:
                assert (g["v13_final_tier"], g["v13_selection"]) == (rule["tier"], rule["side_bias"])
        else:
            assert not g["v13_selection"]
    return games, summary


def verify_schedule(games):
    clubs = defaultdict(set)
    by = {g["game_id"]: g for g in games}
    for name, manifest, digest in SCHEDULES:
        with ZipFile(HERE/name) as z:
            for meta in json.loads(pin((HERE/manifest).read_bytes().replace(b"\r\n", b"\n"), digest)):
                for s in json.loads(pin(z.read(meta["file"]), meta["sha256"]))["games"]:
                    i = str(s["id"])
                    if i not in by:
                        continue
                    g = by[i]
                    assert (g["date"], g["start_time_utc"]) == (s["gameDate"], s["startTimeUTC"]), i
                    for side in ("away", "home"):
                        team = s[side+"Team"]
                        assert (g[side+"_abbr"], int(g[side+"_goals"])) == (team["abbrev"], team["score"]), i
                    clubs[i].add(meta["file"].split("_")[0])
    for i, g in by.items():
        assert clubs[i] == {g["away_abbr"], g["home_abbr"]}, i
        assert int(g["total_goals"]) == int(g["away_goals"]) + int(g["home_goals"])


def push(g):
    return int(g["total_goals"]) == float(g["day0_total_line"])


def reconcile(games, record):
    rows = [g for g in games if g["season_end"] == record["season"]
            and g["v13_rule_tier"] != "Pass" and record["tier"] in ("ALL", g["v13_rule_tier"])]
    nonpush = [g for g in rows if not push(g)]
    picks = [g for g in rows if g["v13_selection"]]
    observed = [g for g in picks if g["day0_market_class"] == "observed"]
    for group, key, effective in ((nonpush, "nonpush_games", "effective_nonpush"),
                                  (picks, "bets", "effective_bets")):
        assert len(group) == int(record[key])
        assert abs(sum(float(g["day0_market_weight"]) for g in group) - float(record[effective])) < 1e-8
    assert len(observed) == int(record["observed_bets"])
    return dict(season=record["season"], role=record["role"], tier=record["tier"],
                rule_rows=len(rows), rule_nonpush=len(nonpush), effective_nonpush=record["effective_nonpush"],
                final_selections=len(picks), effective_selections=record["effective_bets"],
                final_nonpush=sum(not push(g) for g in picks), observed=len(observed),
                observed_pushes=sum(map(push, observed)),
                excluded_ids="|".join(g["game_id"] for g in rows if not g["v13_selection"]))


def membership(observed, roles, dl):
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        mapped = {int(r["source_row"]): r for r in records(pin(z.read(wb.SOURCE), att.MAP))}
        cells, formulas = wb.source_cells(pin(z.read(wb.WORKBOOK), att.WORKBOOK))
    controls = day.REPO/"tests/golden/fixtures/NHL_DAY0_20261112/inputs/OBSERVED_PRICE_ALL_CONTROLS.csv"
    pairs = day.controls(pin(controls.read_bytes(), day.CONTROL))
    rows = defaultdict(list)
    for n, r in mapped.items():
        rows[r["game_id"]].append(n)
    result = []
    for g in observed:
        i = g["game_id"]
        label, n, identity = att.source(g, mapped, cells, formulas)
        assert label == "dated_page" or (label, identity) == ("workbook", "exact")
        assert all(float(g[f]) == float(g["day0_"+f]) for f in FIELDS)
        alts = []
        for m in sorted(rows[i]):
            if m == n:
                continue
            r = mapped[m]
            assert r["identity_status"] == "exact"
            alts.append("/".join([str(m), r["source_total"], r["source_over_price"], r["source_under_price"]]))
        d = date.fromisoformat(g["date"])
        result.append(dict(game_id=i, season=g["season_end"], role=roles[g["season_end"]],
                           date=d, week=d-timedelta(days=d.weekday()), game_type=g["game_type"],
                           away=g["away_abbr"], home=g["home_abbr"], tier=g["v13_final_tier"],
                           segment=g["v13_segment"], side=g["v13_selection"], push=int(push(g)),
                           source=label, snapshot=g["total_snapshot"], source_row=n,
                           line=g["total_line"], over=g["over_price"], under=g["under_price"],
                           other_mapped_rows="|".join(alts), later_control=int((i, "OU") in pairs)))
    return result


def compare(g, pair, prior, reports):
    over, under = pair["O"], pair["U"]
    keys = ("capture_utc", "original_url", "response_sha256", "book_event_id", "market_id", "handicap")
    assert all(over[k] == under[k] for k in keys)
    assert all(r["game_id"] == g["game_id"] and r["side"] == key and r["market"] == "Total"
               for key, r in pair.items())
    when = datetime.strptime(over["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    lead = (datetime.fromisoformat(g["start_time_utc"]) - when).total_seconds()
    assert lead > 0 and lead == int(over["seconds_before_league_start"])
    exact = tuple(map(float, (over["handicap"], over["american"], under["american"]))) == tuple(
        float(g[k]) for k in FIELDS)

    def available(i):
        return datetime.fromisoformat(reports[i]["end_minute_utc"]) + timedelta(minutes=1) <= when

    previous = []
    for side in ("away", "home"):
        team = g[side+"_abbr"]
        latest = max((a for a in prior if team in (a["away_abbr"], a["home_abbr"])),
                     key=lambda a: a["start_time_utc"])
        assert latest["date"] == g[side+"_history_through"]
        previous.append(latest["game_id"])
    last = max(a["date"] for a in prior)
    league = sorted(a["game_id"] for a in prior if a["date"] == last)
    late = [i for i in league if not available(i)]
    return dict(game_id=g["game_id"], **{k: over[k] for k in keys}, over=over["american"],
                under=under["american"], over_outcome=over["outcome_id"], over_price_id=over["price_id"],
                under_outcome=under["outcome_id"], under_price_id=under["price_id"],
                seconds_before_start=int(lead), same_line_and_prices=int(exact),
                away_previous=previous[0], home_previous=previous[1],
                both_previous_ended=int(all(available(i) for i in previous)),
                preceding_league_date=last, preceding_games=len(league),
                unresolved_at_capture="|".join(late), issuance="UNVERIFIED")


def run(root, dl):
    games, summary = history(root)
    verify_schedule(games)
    by = {g["game_id"]: g for g in games}
    counts = [reconcile(games, row) for row in summary]
    obs = [g for g in games if g["v13_selection"] and g["day0_market_class"] == "observed"]
    rows = membership(obs, {r["season"]: r["role"] for r in summary}, dl)
    boards = saved("selected_game_boards.csv", att.BOARDS)
    assert not {r["game_id"] for r in boards}.intersection(g["game_id"] for g in obs)
    sides = saved("wayback_pre2023_multisport_side_observations.csv",
                  "e9f3cb2f4f914d1dd9e6f454c42b6085878aa9a0797dab42d4935e7914d24542")
    timed.audit(root/"NHL_WAYBACK_COUPON_RECOVERY")
    pairs = defaultdict(dict)
    for r in sides:
        if r["market"] == "Total":
            pairs[r["game_id"]][r["side"]] = r
    folder = root/"NHL_V13_SELECTION_CLOCK_20261229T140525Z"
    files = sorted(folder.glob("*.json"))
    assert sha256(b"".join(p.read_bytes() for p in files)).hexdigest() == REPORTS
    reports = {p.stem: clock.end_report(folder, by[p.stem]) for p in files}
    timing = []
    for g in obs:
        if g["game_id"] in pairs:
            prior = [a for a in games if a["season_end"] == g["season_end"] and a["date"] < g["date"]]
            timing.append(compare(g, pairs[g["game_id"]], prior, reports))
    assert (len(counts), len(rows), len(timing), len(reports)) == (16, 296, 4, 19)
    for name, data in (("counts", counts), ("membership", rows), ("timing", timing),
                       ("reports", list(reports.values()))):
        write_once("v13_selection_"+name, table(data))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs", Path.home()/"Downloads")
