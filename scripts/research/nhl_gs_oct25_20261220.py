"""P1 October 25 evidence reconciliation only. No grading or scoring."""
import csv
from datetime import datetime
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

PIN = "a1baf23bc3dec68995ae8f83d392dd8840d34ce472bec2e43016f030f64e573b"
TEAMS = "FLA CHI NYI DAL MTL WPG COL NSH MIN VAN".split()
NAMES = ["Florida Panthers", "Chicago Blackhawks", "New York Islanders", "Dallas Stars",
         "Montreal Canadiens", "Winnipeg Jets", "Colorado Avalanche", "Nashville Predators",
         "Minnesota Wild", "Vancouver Canucks"]


def check(ok):
    if not ok:
        raise ValueError("October 25 evidence mismatch")


def reconcile(games, controls, inputs):
    check(len(games) == len(controls) == len(inputs) == 5)
    starts, scheduled, margins = [], [], []
    for i,(g,c,r) in enumerate(zip(games,controls,inputs)):
        check(g["id"] == 2026020180+i and g["status"] == "Final")
        check(g["url"].endswith(f"GS020{180+i}.HTM"))
        check([g["away"].replace("É","E"),g["home"]] ==
              [c["away_team"].upper(),c["home_team"].upper()])
        check([c["away_team"],c["home_team"]] == NAMES[2*i:2*i+2])
        check([r["away"],r["home"]] == TEAMS[2*i:2*i+2])
        check(c["slate_date"] == "2026-10-25" and c["qualifies_for_bovada_slate"] == "UNKNOWN")
        check(all(type(g[k]) is int and g[k]>=0 for k in ("away_goals","home_goals")))
        margins.append(g["away_goals"]-g["home_goals"])
        check(margins[-1]!=0)
        scheduled.append(datetime.strptime(c["scheduled_time_et"],"%Y-%m-%d %H:%M ET")
                         .replace(tzinfo=ZoneInfo("America/New_York")))
        clock,zone = g["start_local"].split()
        city = {"CDT":"Chicago","PDT":"Los_Angeles"}[zone]
        start = datetime.strptime("2026-10-25 "+clock+" PM","%Y-%m-%d %I:%M %p")
        starts.append(start.replace(tzinfo=ZoneInfo("America/"+city)))
        check(0 <= (starts[-1]-scheduled[-1]).total_seconds() < 3600)
    return min(scheduled),min(starts),margins


def analyze(folder, manifest):
    data = Path(manifest).read_bytes()
    check(sha256(data).hexdigest() == PIN)
    doc = json.loads(data)
    blobs, times, pins = [], [], {}
    for m in doc["meta"]:
        b = (Path(folder)/m["name"]).read_bytes()
        check(len(b)==m["size_bytes"] and sha256(b).hexdigest()==m["sha256"])
        check(m["created_at"]==m["modified_at"])
        times.append(datetime.fromisoformat(m["created_at"]))
        blobs.append(b)
        pins[m["name"]] = m["sha256"]
    check(blobs[0]==blobs[1])
    def read(z,key):
        b = z.read(key)
        pins[key] = sha256(b).hexdigest()
        if key.endswith(".csv"):
            return list(csv.DictReader(StringIO(b.decode("utf-8-sig"))))
        return json.loads(b)
    with ZipFile(BytesIO(blobs[2])) as z:
        row, = read(z,"prospective_ledger.csv")
        controls = read(z,"game_settlement_controls.csv")
        snap = read(z,"snapshot_manifest.json")
    with ZipFile(BytesIO(blobs[3])) as z:
        root = "NHL_GS_SPREAD_DAY0_2026_10_25/"
        inputs = read(z,root+"OCT25_GAME_INPUTS.csv")
        result = read(z,root+"RESULTS.json")
    check(row["source_artifact_sha256"]==sha256(blobs[3]).hexdigest()==snap["immutable_source_zip_sha256"])
    check(result==snap["underlying_frozen_results"])
    check(row["model_version"]=="GS_SPREAD_DAY0_V1_RESEARCH" and row["settlement_status"]=="PENDING")
    check(row["slate_date"]==doc["date"] and row["games_expected"]=="5")
    check(row["spread_side"]=="HOME_GOALS_+2.5" and float(row["p_push"])==0)
    check(float(row["p_win_frozen"])==result["today_p_home_plus2_5"])
    check(float(row["p_loss_frozen"])==result["today_p_away_minus2_5"])
    scheduled, actual, margins = reconcile(doc["games"],controls,inputs)
    check(times[3]<times[2]<scheduled<=actual<min(times[:2]))
    away = sum(g["away_goals"] for g in doc["games"])
    home = sum(g["home_goals"] for g in doc["games"])
    check(away-home==sum(margins))
    return dict(input_sha256=PIN,sha256=pins,matched_finals=len(margins),
                away=away,home=home,away_minus_home=sum(margins),game_margins=margins,
                scheduled_ct=scheduled.astimezone(ZoneInfo("America/Chicago")).isoformat(),
                first_start_ct=actual.isoformat(),
                file_leads_seconds={key:[(t-times[i]).total_seconds() for t in (scheduled,actual)]
                                    for key,i in [("source",3),("tracker",2),("earliest_note",1)]},
                model=row["model_version"],frozen_p_home_plus_2_5=float(row["p_win_frozen"]),
                quote_time_verified=False,book_coverage_confirmed=0,settlement="PENDING",
                prospective_added=0,classification="Historical outcome and file chronology only")
