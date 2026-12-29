"""Forensic comparison only. No November 19 row establishes independent issuance."""
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import nov22_parity as src
from november_linkage import pin, num, write_once
from count_forward import records, table

DATE = "2026-11-19"
V11 = "9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a"
OUTER = "af27aaf8e37191e5322386473f5496abcf6cc5f9e30401864bd37bc4d7b68f5f"
PASTE = "be28fe9137b76d12a148cba56fd0d022c6a500d206d18ab41086adf9bb267519"
TEXT = "95bce6758ed66e053f4fb75d7aad2bd9b23f71c989b4c0ef490408b160ebb170"
PARAMS = "32461fb1adf0e3dfa8ede4e2109522f6b00465bd7f2c94b8bc2a181c28e42437"
PREFIX = "NHL_BETSHEET_AUTHORITY_V11/source_archives/"


def archives(data, downloads):
    file = data/"nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip"
    raw = pin(file.read_bytes(), V11)
    post = downloads/"NHL_POST_DEC05_RUN_EVIDENCE_2026-12-06_to_10.zip"
    with ZipFile(BytesIO(pin(post.read_bytes(), OUTER))) as package:
        assert raw == package.read("authority/"+file.name)
    with ZipFile(BytesIO(raw)) as pkg:
        def child(name, expected):
            return ZipFile(BytesIO(pin(pkg.read(PREFIX+name+".zip"), expected)))
        page = child("NHL_NOV19_2026_BOVADA_FROZEN_DAY0_RESEARCH_SNAPSHOT",
                     "12630e8dd8a77860e287f87b80b176065b53ec186746e2d46389a815766cd0eb")
        model = child("NHL_PHASE1_2_V15_RESEARCH_REPRO_20261119",
                      "2ef0676a730092d2841752040a63581fce8cab1f49139b6b54b8ec5cc7f85e2b")
        week = child("NHL_WEEK8_NOV19_REPRODUCIBILITY",
                     "dbc3f406002b335263827f31a8d2152bdf55b9b1302b3664518c20c9ae2c4464")
        assert pkg.read("NHL_BETSHEET_AUTHORITY_V11/fixtures/nov19_user_api_derived_board.json") == week.read(
            "NHL_NOV19_API_PASTE_MAIN_QUOTE_BOARD.json")
        for z in (page, model, week):
            for n in z.namelist():
                b = z.read(n)
                assert src.digest(b) != PASTE
                for marker in (b"pl_early_composite", b"ou_late_over_consensus", b"segment_router", b"v0.1", b"v0_1"):
                    assert marker not in b.lower(), (marker, n)
        return page, model, week, child("NHL_2026-11-22_MODEL_REPLAY_AUDIT_PACKAGE", src.PACKAGE)


def parity(root, model, history, binary, prior):
    old = records(model.read("NHL_V15_NOV6_ARCHIVE_PARITY.csv"))
    first = src.morning(history, binary, prior, src.messages(root))
    result = []
    for r in old:
        game = r["game"].replace(" @ ", "-")
        am, pm = [s for s in first if s["game"] == game]
        assert r["date"] == "2026-11-06" and float(r["line"]) == 6.5
        assert (float(r["over_odds"]), float(r["under_odds"])) == (pm["over"], pm["under"])
        assert abs(float(r["original_p_under_frozen"])-am["displayed_p"]) < 1e-15
        assert abs(float(r["market_no_vig_over"])-pm["market_no_vig_over_p"]) < 1e-12
        assert abs(float(r["replayed_p_under"])-pm["p_under"]) < 1e-12
        assert r["original_forecast_parity"] == "FAIL"
        result.append(dict(game=game, event_id=r["event_id"], original_over=r["over_odds"],
                           original_under=r["under_odds"], displayed=am["displayed_p"], morning=am["p_under"],
                           original_replay=r["replayed_p_under"], reproduced=pm["p_under"],
                           difference_pp=pm["delta_points"], receipt="UNVERIFIED"))
    assert len({r["game"] for r in result}) == len(result) == 3
    return result


def terms(game, side, market):
    q = game["quote_"+side]
    prefix = {"ML":"ml", "PL":"pl", "OU":"total"}[market]
    return num(q.get(prefix+"_line")), int(q[prefix+"_price"])


def check_board(page, week, board, text):
    past = json.loads(page.read("NHL_NOV19_INPUT_QUOTES.json"))
    data = records(week.read("NHL_NOV19_API_PASTE_QUOTES.csv"))
    assert len(board) == len(past) == 12 and len(data) == 72
    for k, n in (("event_id",12), ("market_id",36), ("outcome_id",72), ("price_id",72)):
        assert len({r[k] for r in data}) == n and all(r[k].isdigit() for r in data)
    assert all(n == 2 for n in Counter((r["event_id"], r["market"], r["market_id"]) for r in data).values())
    assert len({(r["event_id"],r["market"],r["side"]) for r in data}) == 72
    result = []
    for r in data:
        g, = [x for x in board if x["game_id"] == r["event_id"]]
        a, h = g["away"], g["home"]
        prev, = [x for x in past if (x["away"], x["home"]) == (a,h)]
        assert r["game"] == a+" @ "+h and r["date_ct"] == DATE
        assert r["source"] == g["source"] == "https://www.bovada.lv/services/sports/event/v2/events/A/description/hockey/nhl?lang=en"
        assert r["source_time_type"] == "EVENT_LAST_MODIFIED_NOT_BOOKMAKER_QUOTE_TIMESTAMP"
        assert r["event_last_modified_utc"] == g["event_last_modified_utc"] < text[0]["ended"]
        assert r["start_utc"] == g["start_utc"] and max(m["ended"] for m in text[:4]) < r["start_utc"] < text[4]["ended"]
        assert r["live"] == "False" and r["outcome_status"] == r["market_status"] == "O"
        m, side = r["market"], r["side"]
        old, before = terms(prev, side, m)
        new, after = terms(g, side, m)
        assert (old,before) == (num(r["previous_line"]),int(r["previous_odds"]))
        assert (new,after) == (num(r["line"]),int(r["american_odds"]))
        assert (str(old != new),str(before != after)) == (r["line_changed"],r["odds_changed"])
        result.append(dict(game=a+"-"+h, event_id=g["game_id"], market=m, side=side, market_id=r["market_id"],
                           outcome_id=r["outcome_id"], price_id=r["price_id"], modified=r["event_last_modified_utc"],
                           web_line=old, web_odds=before, api_line=new, api_odds=after,
                           price_changed=int(before != after), line_changed=int(old != new),
                           received_at="", provenance="DERIVED_ONLY", enrollment="BLOCKED"))
    assert "32 changed selections out of 72" in text[0]["text"]
    assert sum(r["price_changed"] for r in result) == 32
    return data, result


def verify_scores(page, week, board, data):
    pin(page.read("FROZEN_day0_production.py"), src.DAY0)
    pin(page.read("FROZEN_DAY0_SEGMENT_PARAMETERS.json"), PARAMS)
    path, ct, *_ = src.inputs()
    score, params = src.frozen(path, ct, "accurate")
    rerun, _ = score(board, params)
    saved = records(week.read("NHL_NOV19_API_PASTE_MODEL_ROWS.csv"))
    assert len(rerun) == 144 and len(saved) == 154
    assert Counter(r["score_status"] for r in saved) == {"CALCULATED":96, "UNSCORED":58}
    assert all(r["source_hash_sha256"] == PASTE and r["authorized_stake_usd"] == "0" for r in saved)
    assert all(not r["model_p_win"] and r["score_status"] == "UNSCORED" for r in saved if r["market"].startswith("GS"))
    by_key = {(r["event_id"],r["market"],r["selection"]):r for r in data}
    assert len(by_key) == 72
    comparisons = set()
    for x in rerun:
        k = x["game_id"],x["market"],x["selection"]
        q = by_key[k]
        r, = [r for r in saved if all(r[t] == x[t] for t in ("game_id","market","selection","model"))]
        assert r["model_source_sha256"] == src.DAY0
        if x["model_role"] == "CHAMPION":
            assert r["params_sha256"] == PARAMS
        assert all(q[t] == r[t] for t in ("market_id","outcome_id","price_id","event_last_modified_utc"))
        assert num(q["line"]) == num(x["line"]) == num(r["line"])
        assert num(q["american_odds"]) == num(x["american_odds"]) == num(r["american_odds"])
        for t in ("model_p_win","model_p_loss","model_p_push","model_ev"):
            if x[t] is None:
                assert r[t] == ""
            else:
                assert abs(float(r[t])-x[t]) < 1e-12
        comparisons.add((k,x["model"]))
    assert len(comparisons) == 144
    structural = records(week.read("NHL_NOV19_FROZEN_WEEK8_STRUCTURAL_RESEARCH_ALL_CONTRACTS.csv"))
    assert len(structural) == 216
    seen = set()
    for r in structural:
        k = r["event_id"],r["family"],r["selection"]
        q, = [s for s in data if (s["event_id"],s["market"],s["selection"].split()[0]) == k]
        assert num(r["handicap"]) == num(q["line"]) and num(r["american_odds"]) == num(q["american_odds"])
        assert r["quote_last_modified_utc"] == q["event_last_modified_utc"]
        assert r["model_package_sha256"] == "88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0"
        assert r["feature_cutoff_exclusive"] == DATE and r["authorization"] == "NOT_AUTHORIZED"
        seen.add((k,r["model"]))
    assert len(seen) == 216
    primary = [r for r in structural if r["model"] == "Legacy SegmentChampion (research)"]
    assert Counter(r["family"] for r in primary if float(r["ev"]) > 0) == {"OU":12, "ML":5, "PL":6}
    return saved, primary


def displayed(item, game):
    lines = item["text"].replace("\\","").replace("\u2212","-").splitlines()
    row, = [line for line in lines if line.startswith("| "+game+" |")]
    return [v.strip() for v in row.strip("|").split("|")][1:]


def verify_model(root, model, week, history, binary, prior, board, text, saved, primary):
    stage = "NHL_2026_27_COMPLETE_346_GAMES_THROUGH_NOV18.csv"
    assert model.read(stage) == week.read(stage)
    assert model.read("NHL_OU_CONDITIONAL_COUNT_V6.joblib") == binary
    pin(model.read("PRIOR_SRS_FROZEN.csv"), "717d8b0cd167a6ebfc0c3baa2e6541ee9ad8a70a5a142d0ee2245b02edc8acea")
    pin(model.read("score_next_slate_original.py"), "9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff")
    exported = root/"GAMBLING_PROJECT_SETTINGS_EXPORT_20261128/source_texts/15_NHL_PHASE1_2_EXECUTION_REPORT_20261119.md"
    assert exported.read_bytes().splitlines() == model.read("NHL_PHASE1_2_EXECUTION_REPORT_20261119.md").splitlines()
    past = {key:v for key,v in history.items() if key[0] < DATE}
    stage_rows = records(model.read(stage))
    assert len(stage_rows) == len(past) == 346
    assert past == {(r["date"],r["away"],r["home"]):(int(r["away_goals"]),int(r["home_goals"]),r["outcome"]) for r in stage_rows}
    original = records(model.read("NHL_V15_NOV19_FEATURE_INPUTS.csv"))
    totals = records(model.read("NHL_V15_NOV19_FROZEN_RESEARCH_SCORE_24_SIDES.csv"))
    assert len(original) == 12 and len(totals) == 24
    chat = text[2]["text"].replace("\\","").replace("\u2212","-")
    assert chat.count("| Week 8 |") == 17
    for s in primary:
        if float(s["ev"]) <= 0 or s["family"] == "PL":
            continue
        label = "Over "+s["handicap"] if s["family"] == "OU" else s["selection"]+" ML"
        assert f'{s["matchup"]} \u2014 {label} ({int(s["american_odds"]):+d}) | Week 8 | Lean | {float(s["ev"]):+.2%} |' in chat
    results = []
    for g in board:
        event, a, h = g["game_id"],g["away"],g["home"]
        game = a+" @ "+h
        assert (DATE,a,h) in history
        line = g["quote_away"]["total_line"]
        prices = [g["quote_"+s]["total_price"] for s in ("away","home")]
        v = src.vector(past,DATE,a,h,prior,line,prices)
        entry, = [r for r in original if r["event_id"] == event and r["game"] == game]
        diff = max(abs(float(entry[k])-x) for k,x in zip(src.FEATURES,v,strict=True))
        mu = src.reconstruct(binary,v)
        over, under, push = src.probabilities(mu,line)
        errors, ev, day = [], [], []
        for label, p, price in zip(("Over","Under"),(over,under),prices,strict=True):
            r, = [r for r in totals if r["event_id"] == event and r["selection"] == label]
            assert r["feature_cutoff_exclusive"] == DATE and r["model_version"] == "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
            assert float(r["market_line"]) == line and int(r["american_odds"]) == price
            errors.extend(abs(float(r[k])-x) for k,x in (("model_expected_goals",mu),("p_win",p),
                          ("p_loss",1-p-push),("p_push",push)))
            ev.append(float(r["ev"]))
            d, = [s for s in saved if s["game_id"] == event and s["selection"] == label and s["model_role"] == "CHAMPION"]
            day.append(float(d["model_ev"]))
        assert max(errors) < 1e-12 and diff < 1e-12
        w, = [s for s in primary if s["event_id"] == event and s["selection"] == "Over"]
        assert float(w["ev"]) > 0
        if line == 6.5:
            shown = displayed(text[1], game)
            assert [int(shown[i]) for i in (1,3)] == prices
            assert [shown[i] for i in (2,4)] == [f"{x:.2%}" for x in day]
            assert displayed(text[4], game) == [f"{x:+.2%}" for x in (day[0],float(w["ev"]),ev[0])]
        results.append(dict(game=a+"-"+h, event_id=event, line=line, feature_error=diff,
                            v15_error=max(errors), day0_over_positive=int(day[0]>0), week8_over_positive=1,
                            v15_over_positive=int(ev[0]>0), v15_under_positive=int(ev[1]>0),
                            v15_status="REPLAY_ONLY", original_v15="UNSCORED", enrollment="BLOCKED"))
    return results


def run(root, downloads, data):
    if not __debug__:
        raise RuntimeError("Assertions required")
    text = json.loads(pin((root/"NHL_NOV19_LINEAGE_20261229T120350Z/messages.json").read_bytes(), TEXT))
    page, model, week, control = archives(data, downloads)
    with page, model, week, control:
        history, _, binary, prior = src.evidence(root, control)
        failures = parity(root, model, history, binary, prior)
        board = json.loads(week.read("NHL_NOV19_API_PASTE_MAIN_QUOTE_BOARD.json"))
        sides, ledger = check_board(page, week, board, text)
        saved, primary = verify_scores(page, week, board, sides)
        features = verify_model(root, model, week, history, binary, prior, board, text, saved, primary)
        for key, rows in (("changes",ledger), ("parity",failures), ("features",features)):
            write_once("nov19_"+key, table(rows))


if __name__ == "__main__":
    run(*map(Path,sys.argv[1:]))
