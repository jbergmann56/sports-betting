"""Replay only the six pinned historical Day-0 exports. No CLI for new quotes."""
from collections import Counter
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import runpy
import sqlite3
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
LAST = "FIVE_SPORT_20261111_0039CST_V1"
RETRY = "FIVE_SPORT_20261107_LATE_PREVIEW_0600Z"
START = "FIVE_SPORT_20261106_AFTERNOON_V1"
CONTROL = "4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15"
DAY0 = "ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579"
DATABASE = "55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577"
BOARD = "NHL_main_board.csv"
SCORE = "NHL_DAY0_ALL_SCORES.csv"
HEADER = ("sport event_id game away home start_utc start_central captured_utc status live pregame bovada_url "
          "away_ml_odds home_ml_odds away_spread_line away_spread_odds home_spread_line home_spread_odds "
          "total_line over_odds under_odds").split()


def digest(raw):
    return sha256(raw).hexdigest()


def verify(raw,expected):
    if digest(raw)!=expected:
        raise ValueError("Historical identity mismatch")
    return raw


def inputs():
    if not __debug__:
        raise RuntimeError("Assertions required")
    path = REPO/"legacy_models/nhl_day0/day0_production.py"
    verify(path.read_bytes().replace(b"\r\n",b"\n"),DAY0)
    controls = REPO/"tests/golden/fixtures/NHL_DAY0_20261112/inputs/OBSERVED_PRICE_ALL_CONTROLS.csv"
    verify(controls.read_bytes(),CONTROL)
    with ZipFile(REPO/"data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip") as z:
        saved = verify(z.read("GAMBLING_ROLLING_SCORING_HISTORY.sqlite"),DATABASE)
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    try:
        db.deserialize(saved)
        db.execute("PRAGMA query_only=ON")
        def fetch(name):
            return [dict(r) for r in db.execute("SELECT * FROM "+name+" WHERE sport='NHL' ORDER BY rowid")]
        events,scores,quotes = map(fetch,("events","model_scores","market_quotes"))
    finally:
        db.close()
    assert (len(events),len(scores),len(quotes))==(60,558,360)
    return path,controls,events,scores,quotes


def frozen(path,controls,mode):
    # The native check leaves the source and library functions unchanged.
    # Check the platform's summation separately using the same Python code.
    if mode not in ("native","accurate","sequential"):
        raise ValueError(mode)
    def sequential(values):
        result = 0
        for value in values:
            result += value
        return result
    scope = {} if mode=="native" else {"sum":math.fsum if mode=="accurate" else sequential}
    release = runpy.run_path(str(path),init_globals=scope)
    params = release["historical_segments"](controls)
    assert release["K"]==200 and len(params)==22 and sum(r["training_quotes"] for r in params.values())==20470
    return release["score_games"],params


def render(rows,columns):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out,fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def price(raw):
    return 100. if raw=="EVEN" else float(raw)


def game(r):
    def book(side,ou):
        return dict(ml_price=price(r[side+"_ml_odds"]),pl_price=price(r[side+"_spread_odds"]),
                    pl_line=float(r[side+"_spread_line"]),total_price=price(r[ou+"_odds"]),
                    total_line=float(r["total_line"]))
    return dict(game_id=str(r["event_id"]),start_utc=r["start_utc"],away=r["away"],home=r["home"],
                quote_away=book("away","over"),quote_home=book("home","under"))


def replay(boards,scorer,parameters):
    games = [game(row) for row in boards]
    lookup = {str(r["event_id"]):r for r in boards}
    assert len(games)==len(lookup)
    out,audits = scorer(games,parameters)
    assert len(out)==12*len(audits)==12*len(games)
    for a in audits:
        assert a["favorite_margin_constraint"]
        assert max(abs(a[k]) for k in ("ml_complement_residual","pl_complement_residual","total_probability_residual"))<1e-10
    for item in out:
        raw = lookup[item["game_id"]]
        item.update(date=raw["start_central"][:10],quote_captured_utc=raw["captured_utc"],
                    quote_source="BOVADA_PUBLIC_EVENT_API_MAIN_GAME_LINES",source_label="Bovada public event API",
                    scoring_status="RESEARCH_ONLY" if item["model_p_win"] is not None else "UNSCORED_MISSING_VALIDATED_FEATURES",
                    production_authorized=False,adjusted_kelly_status="UNAVAILABLE_POSTERIOR_AWARE_JOINT_VALIDATION",
                    model_health="Day0 odds-anchor transferred to Bovada, calibration not bookmaker-certified; V15 unavailable without exact pregame inputs",
                    bookmaker="Bovada",source_file=BOARD,historical_controls_sha256=CONTROL)
        del item["raw_probability_audit"]
    return out,audits


def board_bytes(boards,batch):
    if batch==RETRY:
        # The original had two more live rows which never entered this export.
        return None
    clean = []
    for board in boards:
        row = dict(board)
        if batch==LAST:
            for k in ("live","pregame"):
                row[k] = bool(row[k])
            for k in HEADER:
                if k.endswith("_odds"):
                    row[k] = format(row[k],"+d")
        clean.append(row)
    return render(clean,HEADER)


def checked_batch(boards,batch,events,scores,quotes,fitted):
    assert batch!=START and len(boards)==len(events)
    assert all(e["physical_game"] and e["pregame_quote"] and e["batch_id"]==batch for e in events)
    assert all(r["pregame"] in ("True",1) and r["live"] in ("False",0) for r in boards)
    source, = {q["source_sha256"] for q in quotes}
    book = board_bytes(boards,batch)
    if book is not None:
        verify(book,source)
    expected, = {r["source_sha256"] for r in scores}
    out,audits = replay(boards,*fitted)
    assert len(out)==len(scores)==len(quotes)*2
    assert not any(r["production_authorized"] or r["authorized_stake_usd"] or r["adjusted_kelly"] is not None for r in out)
    raw = verify(render(out,list(out[0])),expected)
    pairs = [(r["game_id"],r["market"],r["selection"],r["model"]) for r in out]
    assert len(set(pairs))==len(out)
    count = Counter()
    for r in out:
        if r["model_role"]=="CHAMPION":
            assert r["model"]=="NHL-"+r["market"]+"-DAY0-V1-2026-10-25"
            assert abs(r["model_p_win"]+r["model_p_loss"]+r["model_p_push"]-1)<1e-12
            count["champion"]+=1
        elif r["market"]=="ML":
            assert r["model"]=="NHL ML V3" and r["model_p_win"]==r["no_vig_p"]
            assert r["research_status"]=="MARKET_ANCHOR_NO_INDEPENDENT_EDGE"
            count["anchor"]+=1
        else:
            assert r["model"]=={"PL":"NHL PL V1","OU":"NHL V15 Conditional Count"}[r["market"]]
            assert r["model_p_win"] is None and r["scoring_status"]=="UNSCORED_MISSING_VALIDATED_FEATURES"
            count["unscored"]+=1
    assert count==Counter(champion=6*len(events),anchor=2*len(events),unscored=4*len(events))
    return raw,book,out,audits,source


def build(mode):
    path,controls,events,scores,quotes = inputs()
    fitted = frozen(path,controls,mode)
    sequential = frozen(path,controls,"sequential")
    summary,measurements,recovered = [],[],{}
    for b in sorted({e["batch_id"] for e in events}-{START}):
        ev,sc,qs = [[r for r in data if r["batch_id"]==b] for data in (events,scores,quotes)]
        boards = [json.loads(e["raw_board_json"]) for e in ev]
        raw,book,out,audits,source = checked_batch(boards,b,ev,sc,qs,fitted)
        naive,_ = replay(boards,*sequential)
        delta = [abs(r["model_p_win"]-n["model_p_win"]) for r,n in zip(out,naive,strict=True) if r["model_role"]=="CHAMPION"]
        summary.append(dict(batch=b,boards=len(ev),rows=len(out),day0=len(delta),ml_anchor=2*len(ev),
                            unscored=4*len(ev),board_sha256=source,board_reproduced=int(book is not None),
                            score_bytes=len(raw),score_sha256=digest(raw),score_reproduced=1,
                            sequential_changed=sum(d>0 for d in delta),max_abs_diff=max(delta),
                            max_ml_normalization=max(a["max_ml_pair_adjustment"] for a in audits),
                            max_pl_normalization=max(a["max_pl_pair_adjustment"] for a in audits),
                            new_issuance=0))
        recovered[b] = raw,book
        for r in out:
            if r["model_role"]!="CHAMPION":
                continue
            p = r["model_p_push"]
            measurements.append((r["game_id"],r["market"],r["line"],r["selection"],p,
                                 abs(r["model_p_win"]/(1-p)-r["no_vig_p"])))
    assert len(summary)==6 and len(measurements)==276 and len(set(r[0] for r in measurements))==34
    return summary,measurements,recovered


if __name__=="__main__":
    summary,_,_ = build(sys.argv[1] if len(sys.argv)>1 else "native")
    print(sys.version)
    for row in summary:
        print(row["batch"],row["score_sha256"],row["sequential_changed"],row["max_abs_diff"])
