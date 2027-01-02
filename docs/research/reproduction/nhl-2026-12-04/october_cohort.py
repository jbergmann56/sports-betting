"""Read only frozen forecast vectors and NHL finals. No pricing or sizing calculations."""
import csv
import hashlib
import io
import json
import math
import zipfile
from collections import defaultdict
from datetime import datetime as dt
from itertools import product
from statistics import mean

ARCHIVE = "NHL_RESEARCH_20261204/NHL_FORWARD_SCORE_AND_FREEZE_2026_10_28.zip"
FORWARD = "5fcfd939ea528a281ab315c03023e6e3db786bf35c96120021b95b05f09c8ddf"
OFFICIAL = "NHL_OCT_KELLY_COHORT_20261229T082757Z"
RECEIPTS = "59286772c069ceda83f1233ceb584b89318b676e8cb364d17882f00090189b63"
COUNT = "88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff"
JOINT_ENGINE = "240db4cd6a868296a223148de7ce0bd4bc1f66b7b00020688267319bb6ca4472"
DAY0 = "NHL-{}-DAY0-V1-2026-10-25"
JOINT = {27: "V15_JOINT_SCORE_RESEARCH", 28: "V15_JOINT_ANCHORED_RESEARCH"}
V15 = "NHL V15 Conditional Count"
REPORTED = {"ML": .0069, "PL": -.0104, "OU": .0232}


def digest(body):
    return hashlib.sha256(body).hexdigest()


def verify_spec(root):
    path = root.parent/"GAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip"
    with zipfile.ZipFile(path) as outer:
        b = outer.read("GAMBLING_RECOVERED_AUTHORITIES_20261117/original_archives/NHL_original_Day0_V13_history.zip")
    assert digest(b) == "956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91"
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        spec = z.read("NHL_OU_DAY0_MODEL_SPEC_V5.json")
    assert digest(spec) == "20748ba922247eb9328e1fc78f78db6f90dc59dfde467a5ada6e0c8580a09bef"
    k = json.loads(spec)["kelly"]
    assert k["adjusted_kelly"] == "posterior-aware joint portfolio Kelly at slate level"
    assert k["no_generic_double_haircut"] is True


def read_csv(b):
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))


def freeze(root):
    raw = (root/ARCHIVE).read_bytes()
    assert digest(raw) == FORWARD
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files = {p.split("/")[-1]: z.read(p) for p in z.namelist()}
        assert len(files) == len(z.namelist())
    settlement = json.loads(files["SETTLEMENT_MANIFEST.json"])
    b = files["NHL_PROSPECTIVE_FREEZE_2026_10_27_DAY0_V15_JOINT.zip"]
    assert digest(b) == settlement["source_freeze_sha256"]
    assert digest(files["OFFICIAL_FINAL_GAME_RESULTS.csv"]) == settlement["official_source_sha256"]
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        info = json.loads(z.read("freeze/FREEZE_MANIFEST.json"))
        inputs = info["original_files_sha256"]
        assert len(inputs) == 7 and all(digest(z.read("sources/"+k)) == v for k, v in inputs.items())
        assert inputs["FROZEN_V15_COUNT_MODEL.joblib"] == COUNT
        prior = json.loads(z.read("freeze/FROZEN_140_MODEL_ONLY_CONTRACTS.json"))
        assert len(prior) == 140 and all(r["outcome"] is None for r in prior)
    att = json.loads(files["FREEZE_ATTESTATION.json"])
    ledger = files["ALL_MARKET_RESEARCH_LEDGER.csv"]
    assert att["frozen_ledger_sha256"] == digest(ledger)
    manifest = files["SCORING_MANIFEST.json"]
    assert att["prediction_source_manifest_sha256"] == digest(manifest)
    inputs = json.loads(manifest)["input_sha256"]
    hashes = {digest(v) for v in files.values()}
    assert inputs["v15_model"] == COUNT and len(inputs) == 10
    assert {k:v for k,v in inputs.items() if v not in hashes} == {"joint_engine": JOINT_ENGINE}
    later = read_csv(ledger)
    assert len(later) == att["n_contracts"] == 72 and all(not r["adjusted_kelly"] for r in later)
    absent = [r for r in later if not r["model_p_win"]]
    assert len(absent) == 8 and all(r["model"] == "NHL PL V1" for r in absent)
    shadow = json.loads(files["OCT28_SEASONAL_SHADOW_FREEZE_MANIFEST.json"])
    assert all(digest(files[k]) == v for k, v in shadow["source_sha256"].items())
    shadow_bytes = files["OCT28_FROZEN_SEASONAL_TOTALS_SHADOWS.csv"]
    assert digest(shadow_bytes) == shadow["shadow_csv_sha256"]
    assert len(read_csv(shadow_bytes)) == shadow["rows"] == 40
    assert not att["book_quote_provenance"]["original_book_quote_time_verified"]
    assert info["original_book_and_quote_time"] == "UNVERIFIED"
    stamps = {27: info["frozen_at_utc"], 28: att["registered_at_utc"]}
    return files, stamps, prior, later


def official(root, day, stamp):
    folder = root/OFFICIAL
    receipts = (folder/"receipts.json").read_bytes()
    assert digest(receipts) == RECEIPTS
    meta = json.loads(receipts)[str(day)]
    body = (folder/f"score{day}.json").read_bytes()
    assert meta["status"] == 200 and digest(body) == meta["sha256"]
    assert meta["url"] == f"https://api-web.nhle.com/v1/score/2026-10-{day}"
    games = {}
    for g in json.loads(body)["games"]:
        assert g["gameState"] in ("FINAL", "OFF") and g["gameDate"] == f"2026-10-{day}"
        assert dt.fromisoformat(stamp) < dt.fromisoformat(g["startTimeUTC"]) < dt.fromisoformat(meta["received"])
        teams = tuple(g[k+"Team"]["abbrev"] for k in ("away", "home"))
        score = tuple(g[k+"Team"]["score"] for k in ("away", "home"))
        assert score[0] != score[1] and teams not in games
        games[teams] = (str(g["id"]), score, g["startTimeUTC"])
    return games


def grade(teams, score, market, selection, line):
    if market == "OU":
        assert selection in ("Over", "Under") and line > 0
        margin = (sum(score)-line)*(1 if selection == "Over" else -1)
    else:
        team, *rest = selection.split()
        assert team in teams
        if market == "PL":
            assert abs(line) == 1.5 and len(rest) == 1 and float(rest[0]) == line
        else:
            assert market == "ML" and not rest and line == 0
        i = teams.index(team)
        margin = score[i]-score[1-i]+line
    return "W" if margin > 0 else "L" if margin < 0 else "P"


def proper(p, state):
    assert len(p) == 3 and min(p) >= 0 and max(p) <= 1 and abs(sum(p)-1) < 1e-8
    y = "WLP".index(state)
    return sum((v-int(i==y))**2 for i, v in enumerate(p)), -math.log(max(1e-12, p[y]))


def normalize(day, rows, games):
    mapped = {}
    for r in rows:
        market = r["market"]
        model = r["preserved_model_id"] if day == 27 else r["model"]
        if model not in (DAY0.format(market), V15 if market == "OU" else JOINT[day]):
            continue
        teams = tuple(r["game"].replace(" ", "").split("@"))
        gid, score, start = games[teams]
        if r["game_id"]:
            assert r["game_id"] == gid
        else:
            assert day == 28 and model == JOINT[28]
        if day == 28 and r["start_utc"]:
            assert dt.fromisoformat(start) == dt.fromisoformat(r["start_utc"])
        assert (r.get("slate") or r["date"]) == f"2026-10-{day}"
        role = "base" if model == DAY0.format(market) else "alternative"
        line = float(r["line"] or 0)
        selection = r["selection"]
        key = (gid, market, selection, line, role)
        assert key not in mapped
        state = grade(teams, score, market, selection, line)
        prefix = "p_" if day == 27 else "model_p_"
        p = tuple(float(r[prefix+k]) for k in ("win", "loss", "push"))
        mapped[key] = state, p, proper(p, state)
    return mapped

def paired(day, mapped):
    grouped = defaultdict(list)
    for (gid, market, side, line, role), (state, p, losses) in mapped.items():
        if role != "base":
            continue
        other, q, alt = mapped[gid, market, side, line, "alternative"]
        assert other == state
        grouped[gid, market].append((line, state, p, q, losses, alt))
    assert len(grouped)*4 == len(mapped)
    out = []
    for (gid, market), sides in sorted(grouped.items()):
        assert len(sides) == 2
        left, right = sides
        assert left[0] == (right[0] if market == "OU" else -right[0])
        assert (left[1], right[1]) in (("W", "L"), ("L", "W"), ("P", "P"))
        for i in (2, 3):
            assert max(abs(left[i][j]-right[i][k]) for j,k in [(0,1),(1,0),(2,2)]) < 1e-7
        b, l = (mean(r[4][i] for r in sides) for i in (0, 1))
        c, m = (mean(r[5][i] for r in sides) for i in (0, 1))
        out.append(dict(date=f"2026-10-{day}", game_id=gid, market=market,
                        baseline=DAY0.format(market), challenger=V15 if market=="OU" else JOINT[day],
                        push=int(left[1]=="P"), baseline_brier=b, challenger_brier=c,
                        brier_gain=b-c, baseline_log=l, challenger_log=m, log_gain=l-m))
    return out


def audit(root):
    if not __debug__:
        raise RuntimeError("assertions required")
    verify_spec(root)
    evidence = (root/"NHL_OCT27_DELIVERY_20261229T0801Z/messages.json").read_bytes()
    assert digest(evidence) == "976a229553309bc1046d5efc7d3f144ac0127c8e92425d4dc77e0da1a90b9512"
    messages = {r["id"][:8]:r["s"] for r in json.loads(evidence)}
    assert "must not double-count calibration uncertainty" in messages["4a8457f3"]
    assert "2,500" in messages["83e018ea"] and "14 October 27" in messages["83e018ea"]
    assert all(f"{abs(gain):.4f}" in messages["46a1c943"] for gain in REPORTED.values())
    files, stamps, prior, later = freeze(root)
    games = {d: official(root,d,stamps[d]) for d in stamps}
    assert len(games[27]) == 11 and len(games[28]) == 4
    assert games[27].pop(("BUF", "SJS"))[0] == "2026020198"
    original = read_csv(files["OFFICIAL_FINAL_GAME_RESULTS.csv"])
    assert len(original) == len({r["game_id"] for r in original}) == 10
    for r in original:
        gid, score, _ = games[27][r["away_abbr"], r["home_abbr"]]
        assert gid == r["game_id"] and score == (int(r["away_goals"]), int(r["home_goals"]))
    schedule = json.loads(files["OFFICIAL_NHL_SCHEDULE.json"])["gameWeek"][0]["games"]
    assert len(schedule) == len({g["id"] for g in schedule}) == 4
    for g in schedule:
        gid, _, start = games[28][g["awayTeam"]["abbrev"], g["homeTeam"]["abbrev"]]
        assert str(g["id"]) == gid and g["startTimeUTC"] == start and g["gameState"] == "FUT"
    rows = paired(27, normalize(27, prior, games[27])) + paired(28, normalize(28, later, games[28]))
    assert len(rows) == 42
    for old in json.loads(files["PAIRED_DAY0_V15_GAME_BOOTSTRAP.json"]):
        if old["market"] == "OU" and old["challenger"] == JOINT[27]:
            continue
        data = [r for r in rows if r["date"].endswith("27") and r["market"] == old["market"]]
        for name in ("brier", "log"):
            field = "brier" if name == "brier" else "logloss"
            assert abs(mean(r[name+"_gain"] for r in data)-old[f"mean_{field}_gain_positive_favors_challenger"]) < 1e-10
    return rows


def summaries(rows):
    output = []
    for market, target in REPORTED.items():
        subset = [r for r in rows if r["market"] == market]
        assert len({r["game_id"] for r in subset}) == len(subset) == 14
        for metric in ("brier", "log"):
            groups = [[r[metric+"_gain"] for r in subset if r["date"].endswith(day)]
                      for day in ("27", "28")]
            assert list(map(len, groups)) == [10, 4]
            a, b = groups
            gains = a+b
            if metric == "brier":
                assert round(mean(gains), 4) == target
            # One sign per date. At two dates these are sensitivity checks only.
            null = [abs(i*sum(a)+j*sum(b)) for i, j in product((-1, 1), repeat=2)]
            p = sum(v >= abs(sum(a)+sum(b))-1e-12 for v in null)/len(null)
            output.append(dict(market=market, metric=metric, games=len(gains),
                               day0=mean(r["baseline_"+metric] for r in subset),
                               alternative=mean(r["challenger_"+metric] for r in subset),
                               gain=mean(gains), reported=target if metric=="brier" else "",
                               oct27_gain=mean(a), oct28_gain=mean(b),
                               date_balanced_gain=(mean(a)+mean(b))/2, sign_p=p,
                               bonferroni_six=min(1.,6*p)))
    return output


def render(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def reports(root):
    rows = audit(root)
    return {"october_cohort_games.csv": render(rows), "october_cohort_scores.csv": render(summaries(rows))}
