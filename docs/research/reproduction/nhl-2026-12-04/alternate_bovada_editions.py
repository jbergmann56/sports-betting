"""Reconcile historical NHL coupon editions independently of results and model scores."""
import base64
import csv
import gzip
import hashlib
import io
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from league_srs_clock import end_report, ledger

ROOT = Path(__file__).resolve().parent
CACHE = "NHL_EDITION_RECOVERY_20261229T0627Z"
STAMP = "20241009134022"
PIN = "8a62c5f7f9be3a4b075f44fcb02ed522e4f4a2f06136f354c4f0df0953006a55"
CDX = "8bf692751fb17e439d372f062bbaa2e2d31e8a4e0e2dbe74513693b7b64635fd"
PINS = {
    "v3_board_comparison": "a8586a52f8dde300c26c2fac69eeb776fd830679ec45fb2192709a0299b3315c",
    "all_available_price_tracks": "e045051d54964df5bf9250e8ca3f5cc877829ff78602274f1911b1d89b840612",
    "historical_complete_slate_archive_receipts": "c3a1ed14ded606059776a692af4f30d543ff67ebb5db301dc0c7c97a3e241877",
    "historical_remaining_archive_receipts": "576dc0f6c7b0736de162843686662a53723b61b64abb5fa2ff9cd8a9d4319762",
    "historical_market_reference_all_editions": "24fc7508f1199e2aa68f2e6671d8fa030d6dc4f283f3303aa0b1e44e71276666",
    "all_editions_previous_game_clock": "de6e23aab2c3bb9b5cb4e4cc0e2ac309586b6d4894c61e33f8aea95ae2f62198",
    "selected_game_boards": "11a4f17b90cf8e6d68317e279fc4b329c710a0ff1d4946c5b827c6357cfe65c5",
    "league_srs_clock": "48ec025d74b04e8448101036f4e288bcf56ea53eb6c98ae21ec808c35453247b",
    "historical_market_recovery_index": "604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861",
    "partial_date_forecast_contracts": "a0be50731a197a90f123b08f6dac02567a7649386ab31308947358b5997e9bd5",
    "complete_slate_structural_contracts": "e8612282d05ac1c54a5dd860997ca34c48b65061065c6eb324a1668cf418b41c",
    "excluded_complete_date_contracts": "8b3a40ab688340ffefc2600318f0864876ea9ac9478174834c918bbfc945495f",
}
MARKETS = {"Moneyline": ("ML", "2W-12", "AH"), "Puck Line": ("PL", "2W-HCAP", "AH"),
           "Total": ("OU", "2W-OU", "OU")}
NAMES = ("Anaheim Ducks|Arizona Coyotes|Boston Bruins|Buffalo Sabres|Calgary Flames|Carolina Hurricanes|"
         "Chicago Blackhawks|Colorado Avalanche|Columbus Blue Jackets|Dallas Stars|Detroit Red Wings|"
         "Edmonton Oilers|Florida Panthers|Los Angeles Kings|Minnesota Wild|Montreal Canadiens|"
         "Nashville Predators|New Jersey Devils|New York Islanders|New York Rangers|Ottawa Senators|"
         "Philadelphia Flyers|Pittsburgh Penguins|San Jose Sharks|Seattle Kraken|St. Louis Blues|"
         "Tampa Bay Lightning|Toronto Maple Leafs|Utah Hockey Club|Vancouver Canucks|Vegas Golden Knights|"
         "Washington Capitals|Winnipeg Jets")
CODES = "ANA ARI BOS BUF CGY CAR CHI COL CBJ DAL DET EDM FLA LAK MIN MTL NSH NJD NYI NYR OTT PHI PIT SJS SEA STL TBL TOR UTA VAN VGK WSH WPG"
TEAMS = dict(zip(NAMES.split("|"), CODES.split(), strict=True))


def utc(stamp):
    return datetime.strptime(stamp, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)


def pin(raw):
    return hashlib.sha256(raw).hexdigest()


def sources(cache):
    for name, digest in PINS.items():
        assert pin((ROOT / (name + ".csv")).read_bytes().replace(b"\r\n", b"\n")) == digest, name
    for name, folder in (("historical_complete_slate_archive_receipts", "NHL_COMPLETE_RECEIPTS_20261222T065314Z"),
                         ("historical_remaining_archive_receipts", "NHL_REMAINING_RECEIPTS_20261222T065535Z")):
        for r in ledger(name):
            if r["status"] == "VERIFIED":
                yield r, cache / folder / (r["capture_utc"] + ".body")
    old = cache / "NHL_WAYBACK_COUPON_RECOVERY"
    cdx = (old / ("cdx-quarter-" + CDX + ".body")).read_bytes()
    assert pin(cdx) == CDX
    entry, = [r for r in json.loads(cdx) if r[0] == STAMP]
    raw = (old / (STAMP + "-" + entry[3] + ".json")).read_bytes()
    assert pin(raw) == PIN and base64.b32encode(hashlib.sha1(raw).digest()).decode() == entry[3]
    receipt = json.loads((cache / CACHE / "20261229T062702843249Z.json").read_text())
    assert entry == [receipt["capture_utc"], receipt["original_url"], "200", receipt["cdx_sha1"]]
    assert receipt["expected_sha256"] == PIN
    yield receipt, cache / CACHE / receipt["local_file"]


def verify_receipt(receipt, raw):
    r = receipt
    assert r["original_url"].startswith("https://www.bovada.lv/")
    replay = "https://web.archive.org/web/" + r["capture_utc"] + "id_/" + r["original_url"]
    assert r["effective_url"] == r["replay_url"] == replay
    assert int(r["curl_exit"]) == 0 and int(r["http_status"]) == 200
    assert utc(r["capture_utc"]) < datetime.fromisoformat(r["request_utc"]) <= datetime.fromisoformat(r["completion_utc"])
    assert pin(raw) == r["received_sha256"] == r["expected_sha256"]


def teams(event):
    people = event["competitors"]
    assert len(people) == 2 and {p["home"] for p in people} == {True, False}
    ordered = sorted(people, key=lambda x: x["home"])
    assert event["description"] == " @ ".join(p["name"] for p in ordered)
    return tuple(TEAMS[p["name"]] for p in ordered)


def prices(event, capture):
    assert event["status"] == "U" and event["live"] is False
    assert event["sport"] == "HCKY" and event["type"] == "GAMEEVENT" and str(event["competitionId"]) == "23142"
    assert event["lastModified"] < (capture.timestamp() + 1) * 1000
    assert capture.timestamp() * 1000 < event["startTime"]
    identities = {p["id"]: "H" if p["home"] else "A" for p in event["competitors"]}
    pairs = {}
    for display in event["displayGroups"]:
        if display["description"] != "Game Lines" or display.get("alternateType") is not False:
            continue
        for m in display["markets"]:
            term = m["period"]
            if term["main"] is not True or term["description"] != "Game":
                continue
            label = m["description"]
            code, key, sides = MARKETS[label]
            assert display["defaultType"] is True and m["key"] == key and label not in pairs
            assert m["status"] == "O" and term["live"] is False and len(m["outcomes"]) == 2
            outcomes = {s["type"]: s for s in m["outcomes"]}
            assert set(outcomes) == set(sides)
            pair = []
            for side in sides:
                s = outcomes[side]
                assert s["status"] == "O"
                if side in "AH":
                    assert identities[s["competitorId"]] == side
                price = s["price"]
                assert all(v for v in (m["id"], s["id"], price["id"]))
                odds = str(price["american"])
                assert odds == "EVEN" or abs(int(odds)) >= 100
                pair.append(dict(market=label, market_id=str(m["id"]), side=side, outcome_id=str(s["id"]),
                                 price_id=str(price["id"]), handicap=str(price.get("handicap", "")), american=odds))
            for field in ("price_id", "outcome_id"):
                assert pair[0][field] != pair[1][field]
            a, b = (r["handicap"] for r in pair)
            if code == "ML":
                assert a == b == ""
            elif code == "PL":
                assert Decimal(a) == -Decimal(b) and Decimal(a) != 0
            else:
                assert Decimal(a) == Decimal(b) > 0
            pairs[label] = pair
    assert set(pairs) == set(MARKETS)
    return pairs


def recover(cache):
    historical, by_id = defaultdict(dict), {}
    for r in ledger("historical_market_reference_all_editions"):
        k = (r["capture_utc"], r["response_sha256"], r["book_event_id"])
        assert r["market"] not in historical[k]
        historical[k][r["market"]] = r
        assert by_id.setdefault(k[2], r["game_id"]) == r["game_id"]
    assert len(historical) == 232
    selected = {r["game_id"]: r for r in ledger("selected_game_boards")}
    seen, bodies, sides, excluded, editions = set(), [], [], [], {}
    for r, path in sources(cache):
        raw = path.read_bytes()
        verify_receipt(r, raw)
        clock = r["capture_utc"]
        cap = utc(clock)
        h = pin(raw)
        doc = json.loads(gzip.decompress(raw) if raw.startswith(b"\x1f\x8b") else raw)
        source = dict(capture_utc=clock, original_url=r["original_url"], response_sha256=h,
                      request_utc=r["request_utc"], retrieved_utc=r["completion_utc"])
        bodies.append(dict(**source, replay_url=r["effective_url"], http_status=int(r["http_status"]),
                           cache_file=path.relative_to(cache).as_posix(), cdx_sha1=r.get("cdx_sha1", "")))
        for event in (e for block in doc for e in block.get("events", [])):
            if str(event.get("competitionId")) != "23142" or event["description"] == "Away Goals @ Home Goals":
                continue
            eid = str(event["id"])
            key = clock, h, eid
            assert key not in seen
            seen.add(key)
            away, home = teams(event)
            pairs = prices(event, cap)
            record = dict(**source, book_event_id=eid, book_start_ms=str(event["startTime"]),
                          event_modified_ms=event["lastModified"], away=away, home=home)
            if eid not in by_id:
                assert (eid, away, home, clock) == ("12834526", "CHI", "BUF", "20240116232204")
                excluded.extend(dict(**record, status="BLOCKED_POSTPONED_EVENT", **side)
                                for pair in pairs.values() for side in pair)
                continue
            gid = by_id[eid]
            s = selected[gid]
            assert (away, home) == (s["away"], s["home"])
            diff = event["startTime"]/1000 - datetime.fromisoformat(s["game_start_utc"]).timestamp()
            assert abs(diff) <= 3600 and cap < datetime.fromisoformat(s["cutoff_utc"])
            frozen = (clock, h, eid) == (s["capture_utc"], s["response_sha256"], s["book_event_id"])
            if frozen:
                assert key in historical
            else:
                assert clock < s["capture_utc"]
            category = "selected" if frozen else "previous_alt" if key in historical else "additional_alt"
            meta = dict(game_id=gid, season=s["season"], league_date=s["league_date"], population=s["population"],
                        deadline=s["cutoff_utc"], game_start_utc=s["game_start_utc"], edition=category,
                        **record, start_delta_sec=int(diff))
            if key in historical:
                assert set(historical[key]) == set(pairs)
                for label, pair in pairs.items():
                    prior = historical[key][label]
                    assert (prior["book_start_ms"], prior["original_url"]) == (record["book_start_ms"], r["original_url"])
                    for i, side in enumerate(pair, 1):
                        assert prior["market_id"] == side["market_id"]
                        for name in ("side", "price_id", "american", "line"):
                            assert prior[name + str(i)] == side["handicap" if name == "line" else name]
            editions[key] = (meta, pairs)
            sides.extend(dict(**meta, **side) for pair in pairs.values() for side in pair)
    assert set(historical) <= seen and len(excluded) == 6 and len(bodies) == 39
    assert Counter(r["edition"] for r in sides) == dict(selected=1308, previous_alt=84, additional_alt=192)
    verify = {(s["game_id"], s["market"], s["side"]): s for s in ledger("selected_game_boards")}
    for s in sides:
        if s["edition"] == "selected":
            old = verify.pop((s["game_id"], s["market"], s["side"]))
            assert all(old[col] == s[col] for col in ("outcome_id", "price_id", "handicap", "american", "market_id"))
    assert not verify
    return editions, bodies, sides, excluded

def history_ok(row, cap):
    if not row["previous_game_id"]:
        assert row["timing"] == "NO_PRIOR_IN_SEASON" and not row["end_minute_utc"]
        return True
    assert row["end_source_url"] and row["end_source_sha256"]
    return datetime.fromisoformat(row["end_minute_utc"]) + timedelta(minutes=1) <= cap


def contracts(pairs, target):
    matches = []
    for label, (code, _, _) in MARKETS.items():
        side, line = target[code]
        quote, = [r for r in pairs[label] if r["side"] == side]
        if code == "ML":
            assert side == "H" and line == quote["handicap"] == ""
            matches.append(code)
        elif Decimal(quote["handicap"]) == Decimal(line):
            matches.append(code)
    return set(matches)


def audit(cache, editions):
    clocks = {r["game_id"]: r for r in ledger("league_srs_clock")}
    selected = {m["game_id"]: (m, p) for m, p in editions.values() if m["edition"] == "selected"}
    assert len(selected) == 218 and selected.keys() == clocks.keys()
    targets = defaultdict(dict)
    for name in ("complete_slate_structural_contracts", "excluded_complete_date_contracts",
                 "partial_date_forecast_contracts"):
        for r in ledger(name):
            gid, code = r["game_id"], r["track"].split("_")[0]
            assert code not in targets[gid]
            targets[gid][code] = r["side"], r["forecast_line"]
    team = defaultdict(dict)
    for r in ledger("all_editions_previous_game_clock"):
        gid = r["game_id"]
        meta, _ = selected[gid]
        if (meta["capture_utc"], meta["response_sha256"]) == (r["capture_utc"], r["response_sha256"]):
            assert meta[r["side"]] == r["team"] and r["side"] not in team[gid]
            team[gid][r["side"]] = r
    for gid, (meta, pairs) in selected.items():
        assert contracts(pairs, targets[gid]) == set(clocks[gid]["matches"].split())
        assert set(team[gid]) == {"home", "away"}
        ok = all(history_ok(r, utc(meta["capture_utc"])) for r in team[gid].values())
        assert int(ok) == int(clocks[gid]["team_clock_pass"])
    schedule = ledger("historical_market_recovery_index")
    evidence, comparisons = {}, []
    for meta, pairs in editions.values():
        if meta["edition"] == "selected":
            continue
        gid = meta["game_id"]
        baseline, original = selected[gid]
        cap = utc(meta["capture_utc"])
        history = clocks[gid]
        missing = [r["previous_game_id"] for r in team[gid].values() if not history_ok(r, cap)]
        checked, late = [], []
        if history["regime"] == "current_season_pregame":
            for game in schedule:
                if (game["season_label"] != meta["season"] or game["game_id"][4:6] != "02" or
                        game["date"] >= meta["league_date"] or
                        datetime.fromisoformat(game["start_time_utc"]) < cap - timedelta(hours=24)):
                    continue
                key = game["game_id"]
                checked.append(key)
                if key not in evidence:
                    evidence[key] = end_report(cache / CACHE / "ends", game)
                if datetime.fromisoformat(evidence[key]["end_minute_utc"]) + timedelta(minutes=1) > cap:
                    late.append(key)
        else:
            assert history["regime"] == "previous_season"
        # Prior-only strength still requires date-appropriate initialization and forecast issuance.
        current = contracts(pairs, targets[gid])
        frozen = contracts(original, targets[gid])
        passed = not missing and not late
        frozen_pass = history["team_clock_pass"] == "1" and not history["late_games"]
        assert not passed or frozen_pass
        changed = []
        for label, (code, _, _) in MARKETS.items():
            def fields(group):
                return {s["side"]: (s["handicap"], s["american"]) for s in group}
            if fields(pairs[label]) != fields(original[label]):
                changed.append(code)
        comparisons.append(dict(game_id=gid, role=history["role"], population=meta["population"],
                                edition=meta["edition"], capture_utc=meta["capture_utc"],
                                response_sha256=meta["response_sha256"], book_event_id=meta["book_event_id"],
                                selected_utc=baseline["capture_utc"], selected_event=baseline["book_event_id"],
                                same_event=int(meta["book_event_id"] == baseline["book_event_id"]),
                                deadline=meta["deadline"], regime=history["regime"],
                                missing_team=" ".join(sorted(missing)), checked=" ".join(sorted(checked)),
                                late_league=" ".join(sorted(late)), timing_pass=int(passed),
                                selected_timing_pass=int(frozen_pass), changed_terms=" ".join(changed),
                                matches=" ".join(sorted(current)), selected_matches=" ".join(sorted(frozen)),
                                added=" ".join(sorted(current-frozen)), lost=" ".join(sorted(frozen-current))))
    assert len(comparisons) == 46 and len(evidence) == 21
    return comparisons, [evidence[k] for k in sorted(evidence)]


def price_versions(sides):
    """A prior price can persist in multiple bodies. Never collapse captures."""
    prices, identities = {}, defaultdict(list)
    for row in sides:
        key = tuple(row[name] for name in ("book_event_id", "market_id", "outcome_id"))
        detail = key + tuple(row[name] for name in ("game_id", "market", "side", "handicap", "american"))
        assert prices.setdefault(row["price_id"], detail) == detail
        identities[key].append(row)
    result = []
    for (event, market, outcome), group in sorted(identities.items()):
        times = sorted(r["capture_utc"] for r in group)
        assert len(times) == len(set(times))
        assert len({(r["game_id"], r["market"], r["side"]) for r in group}) == 1
        result.append(dict(game_id=group[0]["game_id"], book_event_id=event, market_id=market,
                           outcome_id=outcome, market=group[0]["market"], side=group[0]["side"],
                           first_utc=times[0], last_utc=times[-1], observations=len(group),
                           price_ids=len({r["price_id"] for r in group}),
                           terms=len({(r["handicap"], r["american"]) for r in group})))
    return result


def price_match(pair, sides, line, prices):
    ordered = {q["side"]: q for q in pair}
    if line and Decimal(ordered[sides[0]]["handicap"]) != Decimal(line):
        return "DIFFERENT_LINE"
    def odds(value):
        return Decimal(100) if value == "EVEN" else Decimal(value)
    if all(odds(ordered[s]["american"]) == odds(p) for s, p in zip(sides, prices, strict=True)):
        return "LINE_AND_BOTH_PRICES_MATCH"
    return "LINE_ONLY"


def crosswalk(editions):
    original = {(r["game_id"], r["track"][:2]): r for r in ledger("all_available_price_tracks")}
    v3 = {r["game_id"]: r for r in ledger("v3_board_comparison")}
    result = []
    for meta, pairs in editions.values():
        gid = meta["game_id"]
        for name, (code, _, _) in MARKETS.items():
            order = "OU" if code == "OU" else "HA"
            f = original.get((gid, code))
            saved = "NO_PRICE_FORECAST"
            if f:
                assert f["side"] == order[0]
                saved = price_match(pairs[name], order, f["forecast_line"],
                                    [f["forecast_price"], f["opposite_forecast_price"]])
                if meta["edition"] == "selected":
                    assert saved == f["status"]
            v = v3[gid]
            status = ""
            if code == "ML":
                status = "NO_V3_ROW"
                if v["matching_prices"]:
                    status = price_match(pairs[name], order, "", [v["v3_home"], v["v3_away"]])
                if meta["edition"] == "selected":
                    assert (status == "LINE_AND_BOTH_PRICES_MATCH") == (v["matching_prices"] == "2")
            result.append(dict(game_id=gid, edition=meta["edition"], capture_utc=meta["capture_utc"],
                               response_sha256=meta["response_sha256"], book_event_id=meta["book_event_id"],
                               market=code, market_id=pairs[name][0]["market_id"], price_track=saved,
                               v3_ml=status, selected_v3_side_count=v["matching_prices"] if code == "ML" else "",
                               v3_book=v["v3_book"] if code == "ML" else ""))
    return result


def exact_totals(matches, comparisons):
    """Retain all matching observations. Clock pass cannot establish workbook or forecast time."""
    timing = {(r["game_id"], r["capture_utc"], r["response_sha256"]): r for r in comparisons}
    source = {r["game_id"]: r for r in ledger("all_available_price_tracks") if r["track"] == "OU_price"}
    clocks = {r["game_id"]: r for r in ledger("league_srs_clock")}
    result = []
    for r in matches:
        if r["price_track"] != "LINE_AND_BOTH_PRICES_MATCH":
            continue
        gid = r["game_id"]
        assert r["market"] == "OU"
        row, league = source[gid], clocks[gid]
        assert row["source"] == "Workbook" and row["source_snapshot"] == "capture_time_unknown"
        if r["edition"] == "selected":
            ok = league["team_clock_pass"] == "1" and not league["late_games"]
        else:
            check = timing[(gid, r["capture_utc"], r["response_sha256"])]
            ok = bool(check["timing_pass"])
        result.append(dict(game_id=gid, role=league["role"], workbook_row=row["source_row"],
                           line=row["forecast_line"], over_price=row["forecast_price"],
                           under_price=row["opposite_forecast_price"], edition=r["edition"],
                           selected_exact=int(row["status"] == "LINE_AND_BOTH_PRICES_MATCH"),
                           capture_utc=r["capture_utc"], response_sha256=r["response_sha256"],
                           book_event_id=r["book_event_id"], market_id=r["market_id"], timing_pass=int(ok),
                           workbook_clock="UNKNOWN", forecast_issuance="UNVERIFIED", enrollment="BLOCKED"))
    return result


def ledgers(cache):
    editions, bodies, sides, blocked = recover(cache)
    comparisons, reports = audit(cache, editions)
    links = crosswalk(editions)
    for name, rows in (("sides", sides), ("sources", bodies), ("blocked", blocked),
                       ("timing", comparisons), ("end_reports", reports), ("versions", price_versions(sides)),
                       ("crosswalk", links), ("totals", exact_totals(links, comparisons))):
        f = io.StringIO()
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: tuple(str(v) for v in r.values())))
        yield "alternate_bovada_" + name + ".csv", f.getvalue()
