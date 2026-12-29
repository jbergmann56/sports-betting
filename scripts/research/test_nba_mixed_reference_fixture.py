"""Synthetic raw reference payload factory. No production policy override API."""
from pathlib import Path
import csv,hashlib,io,zipfile
import nba_prospective_admission as a
import nba_extension_receipt_content as x
import nba_extension_identity_lineage as identity
from test_nba_history_availability_report import encode

def references(directory,rows,base_keys,extension_keys,alias=False,body_edit=None):
    base_rows=[row for row in rows if row["game_key"] in base_keys]
    ext_rows=[row for row in rows if row["game_key"] in extension_keys]
    raw_base=encode(base_rows);selection=encode(rows)
    originals=[];files={}
    for n,row in enumerate(ext_rows):
        gid=str(9000+n);team_id=str(n+1);other_id=str(n+101);start=row["date"]+"T23:00:00Z"
        received="2026-12-29T09:"+str(n).zfill(2)+":00Z"
        stamp="2026-12-29T09"+str(n).zfill(2)+"00000000+0000"
        names={side:("Los Angeles Clippers" if alias and row[side]=="LA Clippers" else row[side]) for side in ("away","home")}
        event=dict(id=gid,date=start,season=dict(year=2027),seasonType=dict(type=2),
            competitions=[dict(id=gid,date=start,status=dict(type=dict(id="3",name="STATUS_FINAL",state="post",completed=True,detail="Final")),
                competitors=[dict(homeAway=side,team=dict(id=team_id if side=="home" else other_id,displayName=names[side]),
                    score=dict(value=int(row[side+"_score"]),displayValue=str(int(row[side+"_score"])))) for side in ("away","home")])])
        body=dict(events=[event],team=dict(id=team_id),requestedSeason=2027,season={},status={},timestamp="recorded")
        if body_edit:body_edit(body)
        blob=a.canonical(body).encode();sha=hashlib.sha256(blob).hexdigest()
        name="ESPN_TEAM_2027_"+team_id+"_2_"+stamp+"_"+sha[:10]+".json"
        url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/"+team_id+"/schedule?season=2027&seasontype=2"
        meta=dict(url=url,request_utc="2026-12-29T08:59:00Z",received_utc=received,status=200,
                  sha256=sha,http_date=None,provider_quote_creation_time=None,raw_file=name)
        original={key:"" for key in identity.ARCHIVE_HEADERS}
        original.update(game_key=row["date"]+"|"+names["away"]+"|"+names["home"],
            physical_game_id="synthetic-"+gid,date=row["date"],season=row["season"],
            home=names["home"],away=names["away"],home_score=row["home_score"],away_score=row["away_score"],
            observed_utc=received,provenance="ESPN_COMPLETED_API",provider_event_id=gid,
            source_url=url,receipt_sha256=sha,start_utc=start)
        originals.append(original)
        files[x.PREFIX+name]=blob
        files[x.PREFIX+name.replace(".json",".metadata.json")]=a.canonical(meta).encode()
    stream=io.StringIO();writer=csv.DictWriter(stream,fieldnames=identity.ARCHIVE_HEADERS);writer.writeheader();writer.writerows(originals)
    history=stream.getvalue().encode();member="platform/live_platform/runs/synthetic/HISTORY_ASOF.csv"
    archive=Path(directory)/"synthetic-original.zip"
    with zipfile.ZipFile(archive,"w") as output:
        output.writestr(member,history)
        for path,raw in files.items():output.writestr(path,raw)
    policy=dict(base=dict(repository="jbergmann56/sports-betting",path="synthetic/base.csv",commit="a"*40,
        recorded_commit_utc="2026-12-29T08:00:00Z",blob_sha=hashlib.sha1(b"blob "+str(len(raw_base)).encode()+b"\0"+raw_base).hexdigest(),
        bytes=len(raw_base),sha256=hashlib.sha256(raw_base).hexdigest()),
        selection=dict(sha256=hashlib.sha256(selection).hexdigest(),recorded_available_at="2026-12-29T08:00:00Z",
            recorded_basis="SYNTHETIC_SOURCE_RECORD",recorded_source_run="synthetic"),
        archive=dict(sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),member=member,member_sha256=hashlib.sha256(history).hexdigest(),
            recorded_pin_at="2026-12-29T10:00:00Z",recorded_pin_commit="b"*40,associated_run_at="2026-12-29T10:00:00Z"))
    return dict(base_bytes=raw_base,extension_selection_bytes=selection,archive_path=archive),policy

