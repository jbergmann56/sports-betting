"""V13 original history coverage and a fixed input sensitivity. No rescoring."""
from collections import defaultdict
from datetime import datetime, timezone
import gzip
import json
from hashlib import sha256
from pathlib import Path
import re
from statistics import mean
from zipfile import ZipFile

import v13_selections as v
from count_forward import HERE, records, table
from november_linkage import pin, write_once

DESIGN = "7e3f8f590dfd541cfcd59e57b5b8847b723db716fda85613878ccc03f9e62467"
CACHE = "1d800f89abe37626431be7c11b592d0747e69c2e78dc71927081a87ab4bc1d13"
PAGES = "983d1d128c0fcb730d249e74d085d40da36e5649c18aae7fd49f08edd5b7cc8f"
SIDES = ("away", "home")


def history_windows(games):
    history = defaultdict(list)
    for g in sorted(games, key=lambda g: (g["date"], g["game_id"])):
        year = int(g["season_end"])
        sides = {}
        for side, opp in (("away", "home"), ("home", "away")):
            club = g[side+"_abbr"]
            now = history[year, club]
            assert not now or now[-1][0] < g["date"]
            assert int(g[side+"_games_before"]) == len(now), (g["game_id"], side)
            assert g[side+"_history_through"] == (now[-1][0] if now else ""), (g["game_id"], side)
            last = [row for row in history[year-1, club] if row[1] == "R"]
            sides[side] = (now, last)
        for n in (5, 10):
            yield window(g, n, sides)
        for side, opp in (("away", "home"), ("home", "away")):
            history[year, g[side+"_abbr"]].append((g["date"], g["game_type"], int(g[side+"_goals"]),
                                                  int(g[opp+"_goals"]), g["game_id"]))


def window(g, n, sides):
    out = dict(game_id=g["game_id"], season=g["season_end"], date=g["date"], window=n,
               selection=g["v13_selection"], tier=g["v13_final_tier"])
    for side in SIDES:
        now, last = sides[side]
        base = now[-n:]
        prior = last[-(n-len(base)):] if len(base) < n else []
        out[side+"_n"] = len(base)
        out[side+"_history"] = "|".join(r[4] for r in base)
        out[side+"_carry"] = "|".join(r[4] for r in prior)
        for j, stat in enumerate(("gf", "ga"), 2):
            key = side+"_"+stat
            saved = g[key+"_last"+str(n)]
            current = mean(r[j] for r in base) if base else ""
            assert (saved == "" if not base else abs(float(saved) - current) <= 1e-7), (
                g["game_id"], key, n, saved, current)
            out[key] = current
            out[key+"_filled"] = mean(r[j] for r in base+prior) if len(base+prior) == n and base else ""
    size = min(out[s+"_n"] for s in SIDES)
    out["short"] = int(size < n)
    out["empty"] = int(size == 0)
    out["paired"] = int(size < n and all(out[s+"_gf_filled"] != "" for s in SIDES))
    for stat in ("gf", "ga"):
        out[stat+"_change"] = (sum(out[s+"_"+stat+"_filled"] - out[s+"_"+stat] for s in SIDES)
                               if out["paired"] else "")
    return out


def summary(rows, role, pool):
    pairs = [r for r in rows if r["paired"]]
    short = sum(r["short"] for r in rows)
    return dict(season=rows[0]["season"], role=role, population=pool, window=rows[0]["window"],
                games=len(rows), short=short, zero_history=sum(r["empty"] for r in rows),
                comparable=len(pairs), short_excluded=short-len(pairs),
                **{s+"_mean_absolute_change":round(mean(abs(r[s+"_change"]) for r in pairs), 6)
                   if pairs else "" for s in ("gf", "ga")})


def coupons(folder):
    files = sorted(f for f in folder.glob("*.json") if re.match(r"^\d{14}-", f.name))
    manifest = []
    starts = []
    for f in files:
        raw = f.read_bytes()
        manifest.append(f.name+":"+sha256(raw).hexdigest()+"\n")
        blocks = json.loads(gzip.decompress(raw) if raw.startswith(b"\x1f\x8b") else raw)
        for block in blocks:
            for e in block["events"]:
                if e.get("type") == "GAMEEVENT" and e.get("sport") == "HCKY":
                    starts.append(datetime.fromtimestamp(e["startTime"]/1000, timezone.utc))
    pin("".join(manifest).encode(), CACHE)
    assert (len(files), len(starts)) == (61, 524)
    return starts


def receipts(root, games):
    starts = coupons(root/"NHL_WAYBACK_COUPON_RECOVERY")
    folder = root/"NHL_V13_OU_PAGES_20261229T141438Z"
    pin(b"".join(p.read_bytes() for p in sorted(folder.glob("*.json"))), PAGES)
    for g in games:
        path = folder/g["date"]
        meta = json.loads(path.with_suffix(".json").read_bytes())
        pin(path.with_suffix(".html").read_bytes(), meta["sha256"])
        assert meta["requested"] == meta["url"] == g["totals_reconstruction_url_v11"]
        assert meta["start"] < meta["received"] and meta["status"] == 403
        start = datetime.fromisoformat(g["start_time_utc"])
        distance = min(abs((x-start).total_seconds()) for x in starts)
        assert distance > 86400
        yield dict(game_id=g["game_id"], start_utc=g["start_time_utc"], source=g["total_source"],
                   snapshot=g["total_snapshot"], source_row=g["total_source_row"],
                   nearest_hockey_start_seconds=int(distance), status="BLOCKED",
                   **{k:meta[k] for k in ("url", "start", "received", "sha256")},
                   http_status=meta["status"])


def exact_clocks(root, rows, games):
    """Supplemental check of existing price matches, independent of the sensitivity."""
    from datetime import timedelta
    matches = v.saved("day0_totals_overlap.csv",
        "0fe2e26fef63ebe82bc8484b7cb12d6224860ec7acd22883f5530baaffb92078")
    clocks = {r["game_id"]:r for r in v.saved("league_srs_clock.csv",
        "48ec025d74b04e8448101036f4e288bcf56ea53eb6c98ae21ec808c35453247b")}
    games = {g["game_id"]:g for g in games}
    lookup = {r["game_id"]:r for r in rows if r["window"] == 10}
    reports = {}
    data = []
    for label, digest in (
        ("NHL_EARLY_SRS_CLOCK_20261229T0617Z", "5d779cf357d6534a6299c3b7aeb804e0522848adffc17dccbc796f814f243bb4"),
        ("NHL_V13_PRAGUE_20261229T141928Z", "9a4fd2f8745e8522ec0f3eb52cd221fd9ccf0c07cbb2b4469ef227d52bd9093d")):
        folder = root/label
        files = sorted(folder.glob("20240200*.json"))
        pin(b"".join(p.read_bytes() for p in files), digest)
        for f in files:
            if f.stem in ("2024020001", "2024020002"):
                # Prague local time on Oct 4 and 5 was CEST (UTC+2).
                raw = f.with_suffix(".htm").read_bytes()
                rec = json.loads(f.read_bytes())
                pin(raw, rec["sha256"])
                assert rec["status"] == 200 and rec["url"] == (
                    "https://www.nhl.com/scores/htmlreports/20242025/GS"+f.stem[4:]+".HTM")
                text = raw.decode("latin1").replace("&nbsp;", " ")
                assert "Game "+f.stem[-4:]+"<" in text
                [times] = re.findall(r"Start (\d+):(\d+) CEST; End (\d+):(\d+) CEST", text)
                scheduled = datetime.fromisoformat(games[f.stem]["start_time_utc"])
                local = scheduled.astimezone(timezone(timedelta(hours=2)))
                start, end = [local.replace(hour=int(times[j])+12, minute=int(times[j+1])).astimezone(timezone.utc)
                              for j in (0, 2)]
                assert abs(start-scheduled) < timedelta(hours=1) and timedelta(hours=1) < end-start < timedelta(hours=5)
                reports[f.stem] = dict(game_id=f.stem, start_utc=start.isoformat(),
                                       end_minute_utc=end.isoformat(), **rec)
            else:
                reports[f.stem] = v.clock.end_report(folder, games[f.stem])
    for m in matches:
        if m["selected"] != "1" or m["comparison"] != "same_values_only":
            continue
        i = m["game_id"]
        r, c = lookup[i], clocks[i]
        assert c["capture_utc"] == m["capture"] and c["date"] == r["date"] == m["date"]
        capture = datetime.strptime(m["capture"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        ids = sorted({x for s in SIDES for x in r[s+"_history"].split("|") if x})
        late = [x for x in ids if datetime.fromisoformat(reports[x]["end_minute_utc"])+timedelta(minutes=1) > capture]
        assert int(c["team_clock_pass"]) == int(not late)
        assert capture < datetime.fromisoformat(games[i]["start_time_utc"])
        data.append(dict(game_id=i, date=r["date"], capture=m["capture"], response=m["response"],
                         v2_line_match=int("OU" in c["matches"].split()), away_n=r["away_n"], home_n=r["home_n"],
                         current_ids="|".join(ids), unfinished_ids="|".join(late),
                         both_nonempty=int(not r["empty"]), forecast_issuance=m["forecast_issuance"]))
    assert len(data) == 10
    used = sorted({x for r in data for x in r["current_ids"].split("|") if x})
    return data, [reports[i] for i in used]


def run(root, dl):
    pin((HERE/"../../decisions/2026-12-29-nhl-v13-window-protocol.md").read_bytes().replace(
        b"\r\n", b"\n"), DESIGN)
    games, valid = v.history(root)
    v.verify_schedule(games)
    roles = {r["season"]:r["role"] for r in valid}
    obs = {g["game_id"]:g for g in games if g["day0_market_class"] == "observed"}
    assert len(obs) == 1720
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        mapped = {int(r["source_row"]): r for r in records(pin(z.read(v.wb.SOURCE), v.att.MAP))}
        cells, formulas = v.wb.source_cells(pin(z.read(v.wb.WORKBOOK), v.att.WORKBOOK))
    rows = []
    for r in history_windows(games):
        if r["game_id"] in obs:
            g = obs[r["game_id"]]
            label, number, _ = v.att.source(g, mapped, cells, formulas)
            entry = mapped.get(number, {})
            rows.append(dict(r, source=label, worksheet_row=number, worksheet_class=entry.get("ou_bet_class", ""),
                             worksheet_side=entry.get("source_ou_side", "")))
    assert len(rows) == 3440
    results = []
    for year, role in sorted(roles.items()):
        for pool in ("observed", "selected"):
            for n in (5, 10):
                group = [r for r in rows if r["season"] == year and r["window"] == n
                         and (pool == "observed" or r["selection"])]
                results.append(summary(group, role, pool))
    later = [g for g in obs.values() if g["v13_selection"] and int(g["season_end"]) >= 2024]
    assert len(later) == 4
    pages = list(receipts(root, later))
    matches, ends = exact_clocks(root, rows, games)
    write_once("v13_window_matches", table(matches))
    write_once("v13_window_reports", table(ends))
    write_once("v13_window_receipts", table(pages))
    write_once("v13_window_summary", table(results))
    write_once("v13_window_inputs", table(rows))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs", Path.home()/"Downloads")
