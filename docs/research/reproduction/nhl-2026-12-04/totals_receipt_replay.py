"""Historical OU_price input sufficiency. No 2024-25 outcomes, enrollment or issuance."""
import csv
import io
import json
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date
from zipfile import ZipFile

import numpy as np
from threadpoolctl import threadpool_limits

from alternate_bovada_editions import ROOT, PINS, history_ok, ledger, pin, utc
from price_totals_replay import implied, push_mass
from structural_totals_replay import MASTER, SCHEDULE, residual_adjustment, total_parameters, training_frame

PATH = "outputs/nhl_segments_2025/"
SAVED = PATH + "NHL_WALK_FORWARD_SEGMENT_PREDICTIONS_2023_2025.csv"
BOARD = PATH + "NHL_2025_SCORING_BOARD.csv"
TEMPLATE = PATH + "NHL_PROSPECTIVE_EVALUATION_LEDGER_TEMPLATE.csv"
LOCKS = {
    MASTER: "9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f",
    SCHEDULE: "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8",
    SAVED: "d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902",
    BOARD: "6754311dc1bc0c46ebb2ac2de4d02693032be3735ea6711f31f820d38b2def87",
    TEMPLATE: "de78431f2542fc6721a64f94e927689a32c1f696efd5aa4d4ae91d99228c7545",
}
TOTALS = "a4f7ffe7023981626932c35ec620dc92d277fb3259f72731e692269ee0e00a5e"
ARCHIVE = "cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96"


def read_csv(raw):
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))


def prior_rates(history):
    stats = defaultdict(list)
    for g in history:
        if g["season"] >= 2025:
            raise ValueError("test season in history")
        if g["season"] == 2024 and g["game_type"] == "R" and g["game_state"] in ("OFF", "FINAL"):
            stats[g["home_team_abbr"]].append([g["home_score"], g["away_score"]])
            stats[g["away_team_abbr"]].append([g["away_score"], g["home_score"]])
    assert len(stats) == 32 and all(len(v) == 82 for v in stats.values())
    return {k: np.mean(v, axis=0) for k, v in stats.items()}


def rest_input(game, side, schedule, clock, capture):
    team = game[side + "_abbr"]
    earlier = [g for g in schedule if g["date"] < game["date"]
               and team in (g["home_abbr"], g["away_abbr"])]
    assert clock["team"] == team
    if not earlier:
        assert not clock["previous_game_id"]
        return 3, history_ok(clock, capture)
    previous = max(earlier, key=lambda g: g["date"])
    assert previous["game_id"] == clock["previous_game_id"]
    days = (date.fromisoformat(game["date"]) - date.fromisoformat(previous["date"])).days
    assert days > 0
    return min(5, days), history_ok(clock, capture)


def features(game, rates, rest):
    def previous(team):
        return rates["ARI" if team == "UTA" else team]
    attack, defense = previous(game["home_abbr"]) + previous(game["away_abbr"])
    return [attack, defense, sum(rest), 1, 0, 0]


def bands(phase, mean, line):
    return phase, bisect_right([-1, -.5, .5, 1], mean-line), bisect_right([5.75, 6.75], line)


def anchor(over, under):
    a, b = implied(float(over)), implied(float(under))
    return a / (a + b)


def fit(history, master, vectors):
    assert all(g["season"] < 2025 for g in history)
    assert all(int(r["season_end"]) < 2025 for r in master)
    weeks = {int(r["game_id"]): int(r["analysis_week"]) for r in master}
    seasons, ids, phases, x, y = zip(*training_frame(history, weeks))
    assert len(y) == 6353 and max(seasons) == 2024 and len(set(ids)) == len(ids)
    # No target score is present. The shared fitter indexes labels only in earlier seasons.
    test = list(vectors)
    inputs = np.array([*x, *vectors.values()], dtype=float)
    labels = np.r_[y, np.full(len(test), np.nan)]
    years = np.r_[seasons, np.full(len(test), 2025)]
    mu, sd = total_parameters(inputs, labels, years)
    assert np.isfinite(mu[len(y):]).all() and np.isfinite(sd[len(y):]).all()
    pairs = {int(r["game_id"]): r for r in master if r["over_roi_eligible"] == r["under_roi_eligible"] == "1"}
    counts, errors = Counter(), defaultdict(list)
    for i, gid in enumerate(ids):
        if gid not in pairs:
            continue
        row = pairs[gid]
        line = float(row["total_line"])
        if y[i] == line:
            continue
        key = bands(phases[i], mu[i], line)
        counts[seasons[i]] += 1
        value = float(y[i] > line) - anchor(row["over_price"], row["under_price"])
        for depth in range(4):
            errors[key[:depth]].append(value)
    assert len(pairs) == 1648 and counts == {2022: 1283, 2023: 287}
    return {gid: (mu[i], sd[i]) for i, gid in enumerate(test, len(y))}, errors


def depth_counts(errors, key):
    levels = ("global", "phase", "phase+forecast_gap_band", "phase+forecast_gap_band+total_band")
    counts = [len(errors.get(key[:k], ())) for k in range(4)]
    if not (counts[0] >= counts[1] >= counts[2] >= counts[3]):
        raise ValueError("non-nested training counts")
    return counts, levels[max([0] + [k for k, n in enumerate(counts) if n >= 50])]


def verified(path):
    assert pin(path.read_bytes()) == ARCHIVE
    with ZipFile(path) as z:
        files = {name: z.read(name) for name in LOCKS}
    assert {n: pin(b) for n, b in files.items()} == LOCKS
    assert not list(read_csv(files[TEMPLATE]))
    return files


def audit(package):
    source = verified(package)
    for key in ("all_editions_previous_game_clock", "historical_market_recovery_index", "alternate_bovada_totals"):
        expected = TOTALS if key == "alternate_bovada_totals" else PINS[key]
        assert pin((ROOT / (key + ".csv")).read_bytes().replace(b"\r\n", b"\n")) == expected
    links = ledger("alternate_bovada_totals")
    gids = {r["game_id"] for r in links}
    assert len(gids) == 20 and len(links) == 34
    schedule = {r["game_id"]: r for r in ledger("historical_market_recovery_index")
                if r["season_label"] == "2024-25"}
    assert len(schedule) == 1398
    clocks = {}
    for r in ledger("all_editions_previous_game_clock"):
        if r["game_id"] in gids:
            record = {k: r[k] for k in ("team", "previous_game_id", "end_minute_utc",
                                         "end_source_url", "end_source_sha256")}
            if not r["previous_game_id"]:
                record["timing"] = "NO_PRIOR_IN_SEASON"
                assert r["timing"] == record["timing"]
            assert clocks.setdefault((r["game_id"], r["side"]), record) == record
    history = [g for g in json.loads(source[SCHEDULE]) if 2020 <= g["season"] < 2025]
    prior = prior_rates(history)
    master = [r for r in read_csv(source[MASTER]) if int(r["season_end"]) < 2025]
    vectors, screened = {}, []
    for r in links:
        gid = r["game_id"]
        g = schedule[gid]
        assert r["role"] == "holdout_2025" and r["forecast_issuance"] == "UNVERIFIED"
        assert r["workbook_clock"] == "UNKNOWN" and r["enrollment"] == "BLOCKED"
        assert gid.startswith("202402") and "2024-10-08" <= g["date"] <= "2024-10-12"
        cap = utc(r["capture_utc"])
        rest, ready = zip(*(rest_input(g, side, schedule.values(), clocks[gid, side], cap)
                            for side in ("away", "home")))
        assert int(all(ready)) == int(r["timing_pass"])
        screened.append((r, rest, all(ready)))
        if all(ready):
            vector = features(g, prior, rest)
            assert vectors.setdefault(gid, vector) == vector
    assert len(vectors) == 12 and len(screened) == 34
    with threadpool_limits(limits=1):
        params, errors = fit(history, master, vectors)
    # Reference values enter only after fitting. Skip unqualified games and all outcome fields.
    refs = {}
    for file, key, value in ((SAVED, "track", "OU_price"), (BOARD, "market", "OU")):
        reader = read_csv(source[file])
        assert not any(field in reader.fieldnames for field in ("quote_timestamp", "scored_timestamp", "issued_at"))
        for row in reader:
            gid = row["game_id"]
            if gid in vectors and row[key] == value:
                assert (file, gid) not in refs
                refs[file, gid] = row
    assert len(refs) == 2*len(vectors)
    result = []
    for r, rest, passed in screened:
        gid = r["game_id"]
        g = schedule[gid]
        out = {k: r[k] for k in ("game_id", "workbook_row", "capture_utc", "response_sha256",
                                    "market_id", "book_event_id", "selected_exact", "timing_pass")}
        out.update(date=g["date"], away=g["away_abbr"], home=g["home_abbr"],
                   away_prior=clocks[gid, "away"]["previous_game_id"],
                   home_prior=clocks[gid, "home"]["previous_game_id"],
                   rest_total="", phase_n="", gap_n="", leaf_n="", level="", evidence="", mean_error="", sd_error="", conditional_error="", push_error="",
                   calculation="BLOCKED_INPUT_TIMING", forecast_receipt="UNVERIFIED", enrollment="BLOCKED")
        if passed:
            saved, board = refs[SAVED, gid], refs[BOARD, gid]
            for row in (saved, board):
                assert all(row[col] == g[col] for col in ("date", "away_abbr", "home_abbr"))
                assert row["phase"] == "Weeks 1-7" and row["analysis_week"] == "1"
            assert saved["feature_cutoff_exclusive"] == g["date"] and saved["validation_role"] == "holdout_2025"
            assert all(saved[c] == "2024" for c in ("base_fit_through_season", "base_calibration_through_season",
                                                    "prediction_fit_through_season"))
            assert saved["champion_fields"] == "phase+forecast_gap_band+total_band" and saved["champion_schema"] == "0"
            assert saved["total_snapshot"] == "capture_time_unknown" and board["price_available"] == "True"
            assert board["probability_basis"] == "Quoted line/market; timing unverified"
            assert tuple(map(int, (saved["away_rest"], saved["home_rest"]))) == rest
            line = float(r["line"])
            assert line == float(board["quoted_line"]) == float(saved["line"])
            assert float(r["over_price"]) == float(board["home_or_over_odds"]) == float(saved["home_price"])
            assert float(r["under_price"]) == float(board["away_or_under_odds"]) == float(saved["away_price"])
            mu, sigma = params[gid]
            key = bands("Weeks 1-7", mu, line)
            counts, level = depth_counts(errors, key)
            assert saved["champion_backoff_level"] == level and saved["champion_schema_selected_in"] == "2023"
            count, shift = residual_adjustment(errors, key)
            assert count == int(saved["champion_evidence_n"])
            prob = np.clip(anchor(r["over_price"], r["under_price"]) + shift, .01, .99)
            push = push_mass(line, mu, sigma)
            diffs = (abs(mu - float(saved["total_forecast"])), abs(sigma - float(saved["total_sd"])),
                     max(abs(prob - float(saved["SegmentChampion_probability"])),
                         abs(prob - float(board["champion_probability"]))),
                     max(abs(push - float(q["push_probability"])) for q in (saved, board)))
            assert max(diffs) < 1e-8
            out.update(rest_total=sum(rest), phase_n=counts[1], gap_n=counts[2], leaf_n=counts[3],
                       level=level, evidence=count, calculation="RETROSPECTIVE_MATCH",
                       **dict(zip(("mean_error", "sd_error", "conditional_error", "push_error"),
                                  [f"{v:.3g}" for v in diffs])))
        result.append(out)
    return result


def render(package):
    rows = audit(package)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()
