"""New controls for digest-bound historical receipt content, not model validation."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json, zipfile
import nba_extension_receipt_content as s
import nba_extension_identity_lineage as i

def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()

def fixture(body_change=None):
    body = dict(events=[dict(id="event1", date="2026-11-02T00:00:00Z",
        season=dict(year=2027), seasonType=dict(type=2),
        competitions=[dict(id="event1", date="2026-11-02T00:00:00Z",
            status=dict(type=dict(id="3", name="STATUS_FINAL", state="post", completed=True, detail="Final")),
            competitors=[
                dict(homeAway="away", team=dict(id="2", displayName="A"), score=dict(value=101, displayValue="101")),
                dict(homeAway="home", team=dict(id="1", displayName="H"), score=dict(value=104, displayValue="104"))])])],
        team=dict(id="1"), requestedSeason=2027, season={}, status={}, timestamp="recorded")
    if body_change:
        body_change(body)
    raw = encoded(body); sha = s.digest(raw)
    name = "ESPN_TEAM_2027_1_2_2026-11-22T194200000000+0000_" + sha[:10] + ".json"
    path = s.PREFIX + name.replace(".json", ".metadata.json")
    meta = dict(url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/1/schedule?season=2027&seasontype=2",
        request_utc="2026-11-22T19:41:00Z", received_utc="2026-11-22T19:42:00Z", status=200,
        sha256=sha, http_date=None, provider_quote_creation_time=None, raw_file=name)
    current = {k:"" for k in i.HEADERS}
    current.update(game_key="2026-11-01|A|H", date="2026-11-01", season="2026/2027", away="A", home="H",
        away_score="101.0", home_score="104", source="FROZEN_EXTENSION")
    original = {k:"" for k in i.ARCHIVE_HEADERS}
    original.update(game_key=current["game_key"], physical_game_id="physical1", date=current["date"],
        season=current["season"], home="H", away="A", home_score="104.0", away_score="101",
        observed_utc=meta["received_utc"], provenance="ESPN_COMPLETED_API", provider_event_id="event1",
        source_url=meta["url"], receipt_sha256=sha, start_utc="2026-11-02T00:00:00Z")
    return dict(current=current, original=original, meta=meta, path=path,
                files={s.PREFIX+name:raw, path:encoded(meta)}, run="2026-11-22T20:00:00Z")

def execute(f):
    f["files"][f["path"]] = encoded(f["meta"])
    reads=[]
    def read(name):
        reads.append(name)
        return f["files"][name]
    result = s.verify([f["current"]], [f["original"]], list(f["files"]), read, f["run"])
    return result, reads

def rejected(f, expected):
    try:
        execute(f)
    except ValueError as error:
        assert expected in str(error), (expected, str(error))
    else:
        raise AssertionError("negative control accepted: "+expected)

def run_tests():
    count=0
    f=fixture();result,reads=execute(f)
    assert result["game_score_pairs_verified"]==1 and result["score_fields_verified"]==2 and result["receipts_byte_bound"]==1
    assert not result["full_history_pass"] and not result["training_membership_verified"] and not result["independent_original_clock_authenticated"]
    assert result["new_admissions"]==result["actual_model_evaluations"]==result["certified_untouched"]==0
    count+=1
    assert len(reads)==2 and result["http_date_present"]==0 and result["provider_quote_creation_time_present"]==0
    count+=1
    for field,value,message in [
        ("status",500,"status/digest"), ("status",True,"status/digest"),
        ("sha256","a"*64,"status/digest"), ("raw_file","../other.json","raw file"),
        ("url","http://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/1/schedule?season=2027&seasontype=2","schedule URL"),
        ("url","https://attacker.example/apis/site/v2/sports/basketball/nba/teams/1/schedule?season=2027&seasontype=2","schedule URL"),
        ("url","https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/1/schedule?season=2027&season=2028&seasontype=2","schedule query"),
        ("url","https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/1/schedule?season=2027&seasontype=3","schedule query"),
        ("request_utc","2026-11-22T19:43:00Z","receipt chronology"),
        ("received_utc","2026-11-22T21:00:00Z","receipt chronology"),
        ("received_utc","2026-11-22T19:42:00","timezone"),
    ]:
        f=fixture();f["meta"][field]=value;rejected(f,message);count+=1
    f=fixture();f["meta"]["extra"]=1;rejected(f,"metadata schema");count+=1
    f=fixture();f["files"][s.PREFIX+f["meta"]["raw_file"]]+=b" ";rejected(f,"body byte binding");count+=1
    f=fixture();f["original"]["source_url"]+="&x=1";rejected(f,"row receipt URL");count+=1
    f=fixture();f["original"]["observed_utc"]="2026-11-22T19:42:01Z";rejected(f,"row receipt clock");count+=1
    f=fixture();f["original"]["receipt_sha256"]="bad";rejected(f,"receipt digest");count+=1
    f=fixture();f["original"]["provider_event_id"]="absent";rejected(f,"unique selected provider event");count+=1
    f=fixture();f["original"]["provenance"]="unsupported";rejected(f,"original provenance");count+=1
    f=fixture();f["current"]["home_score"]="105";rejected(f,"current input score parity");count+=1
    f=fixture();f["original"]["away_score"]="100";rejected(f,"original score parity");count+=1
    f=fixture();f["original"]["start_utc"]="2026-11-02T01:00:00Z";rejected(f,"start and prior-game");count+=1
    f=fixture();f["current"]["season"]="2025/2026";rejected(f,"original season");count+=1
    def comp(body):return body["events"][0]["competitions"][0]
    changes=[
        (lambda b:b["team"].update(id="9"),"schedule team binding"),
        (lambda b:b["events"].append(deepcopy(b["events"][0])),"unique selected provider event"),
        (lambda b:b["events"][0]["season"].update(year=2026),"event season"),
        (lambda b:b["events"][0]["seasonType"].update(type=3),"event season"),
        (lambda b:comp(b).update(id="wrong"),"competition identity"),
        (lambda b:comp(b).update(date="2026-11-02T01:00:00Z"),"competition identity"),
        (lambda b:comp(b)["status"]["type"].update(completed=False),"completed final"),
        (lambda b:comp(b)["status"]["type"].update(completed=1),"completed final"),
        (lambda b:comp(b)["status"]["type"].update(state="in"),"completed final"),
        (lambda b:comp(b)["competitors"][0].update(homeAway="home"),"unique NBA sides"),
        (lambda b:comp(b)["competitors"][0]["team"].update(displayName="Other"),"side/team"),
        (lambda b:comp(b)["competitors"][1]["team"].update(id="9"),"schedule team participates"),
        (lambda b:comp(b)["competitors"][0].update(score=101),"score schema"),
        (lambda b:comp(b)["competitors"][0]["score"].update(displayValue="100"),"numeric/display"),
        (lambda b:comp(b)["competitors"][0]["score"].update(value=True),"score type"),
        (lambda b:comp(b)["competitors"][0]["score"].update(value="NaN"),"nonnegative integer"),
        (lambda b:comp(b)["competitors"][0]["score"].update(value=-1),"nonnegative integer"),
        (lambda b:comp(b)["competitors"][0]["score"].update(value="101.5"),"nonnegative integer"),
    ]
    for change,message in changes:
        rejected(fixture(change),message);count+=1
    f=fixture()
    f["current"]["away"]="LA Clippers";f["current"]["game_key"]="2026-11-01|LA Clippers|H"
    f["original"]["away"]="Los Angeles Clippers";f["original"]["game_key"]="2026-11-01|Los Angeles Clippers|H"
    body=json.loads(f["files"][s.PREFIX+f["meta"]["raw_file"]])
    # Rebuild a byte-bound fixture containing only the documented alias.
    g=fixture(lambda b:comp(b)["competitors"][0]["team"].update(displayName="Los Angeles Clippers"))
    g["current"].update(away=f["current"]["away"],game_key=f["current"]["game_key"])
    g["original"].update(away=f["original"]["away"],game_key=f["original"]["game_key"])
    assert execute(g)[0]["documented_aliases"]==1;count+=1
    f=fixture();f["current"].update(away="Other",game_key="2026-11-01|Other|H");rejected(f,"unique original identity");count+=1
    f=fixture();names=list(f["files"])+[s.PREFIX+"ESPN_TEAM_2027_2_2_2026-11-22T194200000000+0000_"+f["original"]["receipt_sha256"][:10]+".metadata.json"]
    try:s.receipt_map(names,{f["original"]["receipt_sha256"]})
    except ValueError:count+=1
    else:raise AssertionError("ambiguous metadata accepted")
    f=fixture()
    try:s.verify([f["current"],f["current"]],[f["original"]],list(f["files"]),f["files"].__getitem__,f["run"])
    except ValueError:count+=1
    else:raise AssertionError("duplicate requested game accepted")
    f=fixture()
    try:s.verify([f["current"]],[f["original"],f["original"]],list(f["files"]),f["files"].__getitem__,f["run"])
    except ValueError:count+=1
    else:raise AssertionError("duplicate original identity accepted")
    for raw in [b'{"a":1,"a":2}',b'{"a":NaN}']:
        try:s.decode(raw)
        except ValueError:count+=1
        else:raise AssertionError("ambiguous JSON accepted")
    # A recorded clock failure must stop before source body parsing.
    f=fixture();f["meta"]["received_utc"]="2026-11-22T21:00:00Z"
    f["files"][f["path"]]=encoded(f["meta"]);seen=[]
    try:s.verify([f["current"]],[f["original"]],list(f["files"]),lambda path:(seen.append(path),f["files"][path])[1],f["run"])
    except ValueError:assert seen==[f["path"]];count+=1
    else:raise AssertionError("late body read")
    with TemporaryDirectory() as directory:
        path=Path(directory)/"source.zip";f=fixture()
        with zipfile.ZipFile(path,"w") as archive:
            for name,raw in f["files"].items():archive.writestr(name,raw)
        try:s.audit_archive(path,"0"*64,"platform/live_platform/runs/x/HISTORY_ASOF.csv","a"*64,[f["current"]],f["run"])
        except ValueError as e:assert "archive byte" in str(e);count+=1
        else:raise AssertionError("wrong outer archive accepted")
    f=fixture();f["current"]["game_key"]="forged";rejected(f,"canonical requested");count+=1
    f=fixture();f["current"]["extra"]="schema drift";rejected(f,"history schema");count+=1
    def second_event(body):
        event=deepcopy(body["events"][0]);event.update(id="event2",date="2026-11-03T00:00:00Z")
        competition=event["competitions"][0];competition.update(id="event2",date=event["date"])
        competition["competitors"][0]["team"].update(id="3",displayName="B")
        body["events"].append(event)
    f=fixture(second_event);current=deepcopy(f["current"]);original=deepcopy(f["original"])
    current.update(date="2026-11-02",away="B",game_key="2026-11-02|B|H")
    original.update(date=current["date"],away="B",game_key=current["game_key"],provider_event_id="event2",start_utc="2026-11-03T00:00:00Z")
    seen=[]
    result=s.verify([f["current"],current],[f["original"],original],list(f["files"]),lambda path:(seen.append(path),f["files"][path])[1],f["run"])
    assert result["game_score_pairs_verified"]==2 and result["receipts_byte_bound"]==1 and len(seen)==2
    count+=1
    f=fixture()
    try:s.verify([f["current"]],[f["original"]],list(f["files"]),lambda path:(_ for _ in ()).throw(OSError("interrupted")),f["run"])
    except OSError:count+=1
    else:raise AssertionError("runtime interruption hidden")
    f=fixture();f["meta"]["received_utc"]="2026-11-22T19:42:01Z";rejected(f,"filename clock binding");count+=1
    return dict(new_control_groups=count,status="PASS",model_games=0)

if __name__=="__main__":
    print(json.dumps(run_tests(),sort_keys=True))

