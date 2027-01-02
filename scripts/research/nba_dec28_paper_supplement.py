"""Bounded Dec28 paper endpoint. No new scoring, fitting, outcomes or cash reads."""
from __future__ import annotations
import argparse
import collections
import copy
import csv
import datetime as dt
import hashlib
import io
import json
import math
from pathlib import Path

RUN = "NBA_LIVE_20261228T130346Z_2026-12-28"
PINS = {
    "fullmarket.csv": "2aa89da73fd605e49d9805abd15dc5c99576b3ab7b18ecb8f9546d7e3256311e",
    "inputs/capture_quotes.csv": "2d6b3f8f0e5b69750ce4bf09e559037aabd4d93c0a03d1ee0b66041c7d656278",
    "forecasts.csv": "b71446aed7fbccafbb425a9500746eea6d3e51b73b12c23053f29d8f714a8098",
    "forecasts_r3.csv": "0cd3be2e3f36d222e7e3ff34dc7b42974819b30c1ad0913801586de2f45621f6",
    "manifest.json": "9aeebb27d6b25642767415e54eb9cd0c0f92ed163a7f5a5dbe11592eb5160a03",
    "run_archive.json": "eeafe5e3f32b6edb9dd0ef3d2e08ecd4c169ac41eebdd95a96fde2f0d9871b9c",
}
FEED_PIN = "a9641602f4b1032da7efa57240a6a1819320ba4abb867bd46e6416aa90317537"
SOURCE_ADMISSION_PIN = "2c514e668bcb79b56118dfb077657d63a8c62f33c8bab7ce9ea88bcbf18c89f0"
RELEASES = {"NBA_R3_20261029": "R3", "NBA_R4_V27_20261030": "R4"}
FIELDS = ("Game", "Release ID", "Probability Basis", "Market", "Side", "Line", "American Odds", "Event ID", "Price ID", "Quote As-Of UTC", "Scored UTC", "P(Win)", "P(Push)", "P(Loss)", "EV (per 1u risked)", "Original Tier")


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def utc(text):
    value = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    check(value.utcoffset() is not None, "naive_clock")
    return value.astimezone(dt.timezone.utc)


def number(text, nullable=False):
    if nullable and text == "":
        return None
    value = float(text)
    check(math.isfinite(value), "nonfinite_number")
    return value


def load_sources(root):
    raw = {name: (root / name).read_bytes() for name in PINS}
    check(all(sha(value) == PINS[name] for name, value in raw.items()), "source_pin")
    def rows(name):
        return list(csv.DictReader(io.StringIO(raw[name].decode("utf-8-sig"))))
    # Whitelist model/quote fields. Ignore cash, account, sizing and exposure columns.
    market = [{k: row[k] for k in FIELDS} for row in rows("fullmarket.csv")]
    quotes = rows("inputs/capture_quotes.csv")
    forecasts = {"R4": rows("forecasts.csv"), "R3": rows("forecasts_r3.csv")}
    return market, quotes, forecasts, json.loads(raw["manifest.json"]), json.loads(raw["run_archive.json"])


def qualify_rows(market, quotes, forecasts, selection, metadata, manifest, archive):
    check(selection["source_run"] == RUN and manifest["sport"] == "NBA" and "NBA_LIVE_" + manifest["run_id"] + "_" + manifest["slate_date"] == RUN, "run_identity")
    check(selection["scope"] == "FOUR_PENDING_DEC28_RETROSPECTIVE_SUPPLEMENT_ONLY", "scope")
    games = {r["away"] + " @ " + r["home"]: r for r in selection["records"]}
    check(len(selection["records"]) == len(games) == 4, "four_unique_games")
    check(all(r["slate_date"] == "2026-12-28" for r in games.values()), "slate_scope")
    check(len(market) == 49 and len(quotes) == 24, "endpoint_population")
    provider_ids = {g: {r["event_id"] for r in quotes if r["description"] == g} for g in games}
    check(all(len(ids) == 1 for ids in provider_ids.values()) and len(set.union(*provider_ids.values())) == 4, "unique_provider_game_mapping")
    fm = manifest["full_market"]
    check(fm["release_id"] == "NBA_V3_FULL_MARKET_20261122" and fm["rows"] == 49, "V3_identity")
    check(fm["code_sha256"] == "5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff" and fm["config_sha256"] == "02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887", "V3_parameters")
    check(fm["fullmarket_csv_sha256"] == PINS["fullmarket.csv"], "manifest_output_pin")
    archive_pins = {r["path"]: r for r in archive["files"]}
    check(all(archive_pins[name]["sha256"] == value for name, value in PINS.items() if name != "run_archive.json"), "archive_pin")
    registration = utc(metadata["fullmarket.csv"]["registered_utc"])
    check(metadata["fullmarket.csv"]["sha256"] == PINS["fullmarket.csv"], "registration_pin")
    seen, opposite, records = set(), collections.defaultdict(set), []
    for row in market:
        check(row["Game"] in games, "game_identity")
        game = games[row["Game"]]
        check(row["Release ID"] in RELEASES, "release_identity")
        model = RELEASES[row["Release ID"]]
        basis = row["Probability Basis"].split(":")[0]
        check(basis in {"BROAD_V3", "ORIGINAL_TIER"}, "probability_basis")
        check(row["Market"] in {"Spread", "Moneyline", "Total"}, "market")
        check(row["Side"] in ({"Over", "Under"} if row["Market"] == "Total" else {"Home", "Away"}), "side")
        line = number(row["Line"], True)
        check((line is None) == (row["Market"] == "Moneyline"), "line_contract")
        odds = number(row["American Odds"])
        check(abs(odds) >= 100, "American_odds")
        q = [r for r in quotes if r["event_id"] == row["Event ID"] and r["price_id"] == row["Price ID"] and r["description"] == row["Game"] and r["market"] == row["Market"] and r["side"] == row["Side"] and number(r["line"], True) == line and number(r["odds_american"]) == odds and utc(r["snapshot_as_of_utc"]) == utc(row["Quote As-Of UTC"])]
        check(len(q) == 1, "unique_quote_match")
        quote = q[0]
        check(quote["sport"] == "NBA" and quote["live"] == "0" and quote["physical_game"] == "1" and quote["quote_status"] == "OFFERED_PREGAME", "quote_scope")
        tip = utc(game["scheduled_tip"])
        # Provider contract IDs and ESPN pregame IDs are distinct namespaces.
        check(quote["event_id"] in provider_ids[row["Game"]] and utc(quote["start_utc"]) == tip, "quote_game_tip")
        score_marker = utc(row["Scored UTC"])
        freeze = max(utc(x) for x in game["forecast_freezes"][model])
        check(utc(row["Quote As-Of UTC"]) <= score_marker < tip, "quote_recorded_clock")
        check(freeze <= registration < tip, "forecast_registration_clock")
        p, push, loss = (number(row[k]) for k in ("P(Win)", "P(Push)", "P(Loss)"))
        check(min(p, push, loss) >= 0 and max(p, push, loss) <= 1 and abs(p + push + loss - 1) < 1e-8, "probability_vector")
        net_odds = odds / 100 if odds > 0 else -100 / odds
        ev = p * net_odds - loss
        check(abs(ev - number(row["EV (per 1u risked)"])) < 1e-8, "recorded_EV")
        tier = row["Original Tier"] if basis == "ORIGINAL_TIER" else "Shadow"
        if basis == "ORIGINAL_TIER":
            f = [r for r in forecasts[model] if r["Game"] == row["Game"] and r["Market"] == row["Market"]]
            check(len(f) == 1 and f[0]["Tier"] == tier, "original_tier")
            check(number(f[0]["Odds"]) == odds and abs(number(f[0]["Model_P"]) * (1 - push) - p) < 1e-8, "original_tier_probability_price")
        contract = (model, basis, row["Game"], row["Market"], row["Side"], line)
        check(contract not in seen, "duplicate_contract")
        seen.add(contract)
        if ev > 0:
            opposite[model, basis, row["Game"], row["Market"]].add(row["Side"])
        records.append({"game": row["Game"], "slate_date": "2026-12-28", "away": game["away"], "home": game["home"], "tip": game["scheduled_tip"], "model": model, "basis": basis, "market": row["Market"], "side": row["Side"], "line": line, "odds": odds, "p_win": p, "p_push": push, "p_loss": loss, "ev": ev, "tier": tier})
    check(all(len(s) == 1 for s in opposite.values()), "opposing_positive_sides")
    check({r["game"] for r in records} == set(games), "game_coverage")
    counts = collections.Counter((r["model"], r["basis"], r["market"], r["tier"]) for r in records)
    safe = {"classification": "DEC28_RETROSPECTIVE_PAPER_SOURCE_QUALIFIED_NOT_PROSPECTIVE", "source_run": RUN, "source_pins": PINS, "input_market_rows": len(records), "quote_rows": len(quotes), "unique_games": 4, "market_groups": [{"labels": list(k), "rows": n} for k,n in sorted(counts.items())], "private_normalized_sha256": sha(canonical(records)), "fullmarket_registration_utc": metadata["fullmarket.csv"]["registered_utc"], "Scored_UTC_is_independent_completion_witness": False, "recorded_start_marker_precedes_forecast_freezes": all(utc(r["Scored UTC"]) < max(utc(x) for x in games[r["Game"]]["forecast_freezes"][RELEASES[r["Release ID"]]]) for r in market), "manifest_finish_seal_reuse_start": manifest["started_utc"] == manifest["finished_utc"] == archive["sealed_utc"], "new_game_credit": 0, "certified_untouched": 0, "source_time_authentication_limits": "Recorded registration/pins and prior source audit support retrospective use;reused start markers are not independent completion clocks or original fit proof."}
    return safe, records


def qualify(root):
    sources = load_sources(root)
    return qualify_rows(*sources[:3], json.loads((root/"selection.json").read_text()), json.loads((root/"source_metadata.json").read_text()), *sources[3:])


def settle(row, away, home):
    market, side, line, odds = row["market"], row["side"], row["line"], row["odds"]
    if market == "Spread":
        difference = (home - away if side == "Home" else away - home) + line
    elif market == "Total":
        difference = (home + away - line) * (1 if side == "Over" else -1)
    else:
        difference = (home - away) * (1 if side == "Home" else -1)
    net = odds / 100 if odds > 0 else -100 / odds
    return ("win", 100 * net) if difference > 0 else ("loss", -100.) if difference < 0 else ("push", 0.)


def evaluate(normalized, admission, final_bytes):
    check(SOURCE_ADMISSION_PIN is not None and sha(canonical(admission)) == SOURCE_ADMISSION_PIN, "published_source_admission_pin")
    check(admission["classification"] == "DEC28_RETROSPECTIVE_PAPER_SOURCE_QUALIFIED_NOT_PROSPECTIVE" and admission["source_pins"] == PINS and admission["unique_games"] == 4, "source_admission")
    check(sha(normalized) == admission["private_normalized_sha256"], "normalized_pin")
    check(sha(final_bytes) == FEED_PIN, "final_feed_pin")
    rows = json.loads(normalized)
    check(len(rows) == admission["input_market_rows"] == 49, "normalized_population")
    feed = json.loads(final_bytes)
    check(feed["source_class"] == "NBA_RESULTS_TOOL_FEED_SUPPLEMENT", "final_source_class")
    finals = {(r["slate_date"], r["away"], r["home"]): r for r in feed["records"]}
    check(len(finals) == len(feed["records"]) == 4, "unique_finals")
    groups = collections.defaultdict(list)
    coverage = collections.Counter()
    selected_games = set()
    underlying_contracts = set()
    for r in rows:
        key = r["slate_date"], r["away"], r["home"]
        check(key in finals and finals[key]["status"] == "FINAL" and utc(finals[key]["scheduled_tip"]) == utc(r["tip"]), "final_identity")
        label = r["model"], r["basis"], r["market"], r["tier"]
        coverage[label] += 1
        if r["ev"] <= 0:
            continue
        grade, profit = settle(r, finals[key]["away_score"], finals[key]["home_score"])
        groups[label].append((r["game"], grade, profit, 100 * r["ev"]))
        selected_games.add(key)
        underlying_contracts.add((*key, r["market"], r["side"], r["line"], r["odds"]))
    result = []
    for label, n in sorted(coverage.items()):
        selected = groups[label]
        wins = collections.Counter(x[1] for x in selected)
        profit = sum(x[2] for x in selected)
        result.append({"labels": list(label), "available_rows": n, "selected_contracts": len(selected), "selected_games": len({x[0] for x in selected}), "wins": wins["win"], "losses": wins["loss"], "pushes": wins["push"], "hypothetical_risk": 100 * len(selected), "expected_paper_net": sum(x[3] for x in selected) if selected else None, "realized_paper_net": profit if selected else None, "hypothetical_ROI": profit / (100 * len(selected)) if selected else None, "interval": None})
    return {"classification": "KNOWN_OUTCOME_FOUR_GAME_PAPER_SUPPLEMENT", "source_class": feed["source_class"], "source_admission_sha256": sha(canonical(admission)), "private_normalized_sha256": sha(normalized), "final_feed_sha256": FEED_PIN, "rows_checked": 49, "selected_contracts_across_separate_portfolios": sum(x["selected_contracts"] for x in result), "selected_unique_games": len(selected_games), "selected_unique_underlying_contracts": len(underlying_contracts), "portfolios": result, "date_clusters": 1, "week_clusters": 1, "uncertainty": "No meaningful clustered interval with one slate;endpoint plan followed known outcomes.", "new_game_credit": 0, "new_finals_queried": 0, "previous_89_or_65_recomputed": False, "certified_untouched": 0, "actual_cash_PnL": None, "threshold": "fixed EV>0;no optimization", "decision": "DESCRIPTIVE_PAPER_ONLY_NO_PROMOTION"}


def controls(root):
    sources = load_sources(root)
    args = [*sources[:3], json.loads((root/"selection.json").read_text()), json.loads((root/"source_metadata.json").read_text()), *sources[3:]]
    qualify_rows(*args)
    cases = []
    def reject(label, mutate):
        values = copy.deepcopy(args)
        mutate(values)
        try:
            qualify_rows(*values)
        except (ValueError, KeyError) as exc:
            cases.append({"case": label, "rejected": str(exc)})
        else:
            raise AssertionError(label)
    reject("quote_price_changed", lambda a: a[0][0].update({"American Odds": "-999"}))
    reject("unknown_event", lambda a: a[0][0].update({"Event ID": "0"}))
    reject("unknown_price", lambda a: a[0][0].update({"Price ID": "0"}))
    reject("quote_live", lambda a: a[1][0].update(live="1"))
    reject("quote_not_physical", lambda a: a[1][0].update(physical_game="0"))
    reject("quote_not_offered", lambda a: a[1][0].update(quote_status="CLOSED"))
    reject("after_tip_registration", lambda a: a[4]["fullmarket.csv"].update(registered_utc="2026-12-30T00:00Z"))
    reject("invalid_probability", lambda a: a[0][0].update({"P(Win)": "NaN"}))
    reject("changed_EV", lambda a: a[0][0].update({"EV (per 1u risked)": "999"}))
    reject("changed_release", lambda a: a[0][0].update({"Release ID": "OTHER"}))
    reject("changed_manifest_pin", lambda a: a[5]["full_market"].update(fullmarket_csv_sha256="0" * 64))
    reject("changed_archive_pin", lambda a: a[6]["files"][10].update(sha256="0" * 64))
    reject("missing_quote", lambda a: a[1].pop(0))
    reject("duplicate_contract", lambda a: a[0].__setitem__(1, copy.deepcopy(a[0][0])))
    reject("provider_id_namespace_conflict", lambda a: a[1][0].update(event_id="999"))
    reject("changed_tip", lambda a: a[1][0].update(start_utc="2026-12-30T00:00Z"))
    reject("late_score_marker", lambda a: a[0][0].update({"Scored UTC": "2026-12-30T00:00Z"}))
    reject("negative_probability", lambda a: a[0][0].update({"P(Win)": "-0.1"}))
    def original_row(a):
        return next(r for r in a[0] if r["Probability Basis"].startswith("ORIGINAL_TIER"))
    reject("original_tier_changed", lambda a: original_row(a).update({"Original Tier": "OTHER"}))
    reject("original_tier_probability_changed", lambda a: next(r for r in a[2]["R4"] if r["Game"] == original_row(a)["Game"] and r["Market"] == original_row(a)["Market"]).update(Model_P="0"))
    reject("manifest_run_alias_changed", lambda a: a[5].update(run_id="OTHER"))
    reject("unknown_probability_basis", lambda a: a[0][0].update({"Probability Basis": "OTHER"}))
    # Eight settlement regressions for the newly integrated endpoint, not new cohorts.
    checks = [("Spread","Home",-3,100,103,-110,"push",0), ("Spread","Away",3,100,103,-110,"push",0), ("Total","Over",203,100,103,-110,"push",0), ("Total","Under",203,100,103,-110,"push",0), ("Moneyline","Away",None,110,100,150,"win",150), ("Moneyline","Home",None,110,100,-200,"loss",-100), ("Moneyline","Home",None,100,110,-200,"win",50), ("Total","Under",204,100,103,100,"win",100)]
    for market, side, line, away, home, odds, grade, profit in checks:
        check(settle(dict(market=market,side=side,line=line,odds=odds),away,home) == (grade, profit), "settlement_regression")
    return {"new_source_rejection_controls": len(cases), "source_rejections": cases, "valid_source_endpoint": True, "settlement_regressions": len(checks), "new_game_credit": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["qualify", "controls", "evaluate"])
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.mode == "qualify":
        result, private = qualify(args.directory)
        (args.directory/"normalized.json").write_bytes(canonical(private))
    elif args.mode == "controls":
        result = controls(args.directory)
    else:
        result = evaluate((args.directory/"normalized.json").read_bytes(), json.loads((args.directory/"admission.json").read_text()), (args.directory/"final_feed.json").read_bytes())
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
