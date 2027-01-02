"""Synthetic metadata/key controls;score fields are deliberately unread."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import csv,io,zipfile
import nba_extension_identity_lineage as s

def encode(rows,headers):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=headers);w.writeheader();w.writerows(rows);return out.getvalue().encode()

def fixture(day="2026-11-01",away="A",home="H",key=None):
    row={k:"" for k in s.HEADERS};row.update(game_key=key or day+"|"+away+"|"+home,date=day,season="2026/2027",away=away,home=home,source="FROZEN_EXTENSION",away_score="UNREAD",home_score="UNREAD")
    return row

def run_tests():
    count=0;row=fixture();raw=encode([row],s.HEADERS)
    parsed=s.parse(raw,s.sha(raw),s.HEADERS);assert s.inspect(parsed,parsed)["exact_key_matches"]==1;count+=1
    assert s.inspect(parsed,parsed)["score_comparisons"]==0;count+=1
    base=[fixture(day="2026-10-29")];assert s.gap(base,base+parsed)==parsed;count+=1
    alias=fixture(away="Los Angeles Clippers");current=fixture(away="LA Clippers")
    assert s.inspect([current],[alias])["documented_alias_matches"]==1;count+=1
    unknown=fixture(away="New York Knicks");short=fixture(away="NY Knicks")
    assert s.inspect([short],[unknown])["unmatched_rows"]==1;count+=1
    ambiguous=deepcopy(alias);ambiguous["game_key"]="different" # direct parsed-record ambiguity control
    assert s.inspect([current],[alias,ambiguous])["ambiguous_rows"]==1;count+=1
    bad=deepcopy(row);bad["season"]="wrong"
    assert s.inspect([row],[bad])["conflicting_identity_rows"]==1;count+=1
    empty_source=deepcopy(row);empty_source["source"]=""
    assert s.inspect([row],[empty_source])["matching_source_labels"]==0;count+=1
    meta={k:"" for k in s.ARCHIVE_HEADERS};meta.update(row);meta.pop("original_game_id",None);meta.pop("holdout_flag",None);meta.pop("market_model_eligible",None)
    meta.update(observed_utc="2026-11-12T12:00:00Z",receipt_sha256="a"*64,provenance="synthetic")
    r=s.inspect([row],[meta],"2026-11-22T19:00:00Z")
    assert r["receipt_sha256_valid"]==1 and r["recorded_observed_by_associated_run"]==1 and r["receipt_bodies_authenticated"]==0;count+=1
    future=deepcopy(meta);future["observed_utc"]="2026-11-23T00:00:00Z"
    assert s.inspect([row],[future],"2026-11-22T19:00:00Z")["recorded_observed_by_associated_run"]==0;count+=1
    naive=deepcopy(meta);naive["observed_utc"]="2026-11-12T12:00:00"
    assert s.inspect([row],[naive])["observed_utc_invalid"]==1;count+=1
    before=deepcopy((parsed,meta));s.inspect(parsed,[meta]);assert (parsed,meta)==before;count+=1
    for mode in ("hash","schema","width","duplicate","date","key","self_game"):
        rr=[deepcopy(row)];head=s.HEADERS;pin=None
        if mode=="schema":head=list(reversed(head))
        elif mode=="duplicate":rr*=2
        elif mode=="date":rr[0]["date"]="bad"
        elif mode=="key":rr[0]["game_key"]="foreign"
        elif mode=="self_game":rr[0]["away"]="H"
        blob=encode(rr,head)
        if mode=="width":blob+=b"short,row\n"
        pin="b"*64 if mode=="hash" else s.sha(blob)
        try:s.parse(blob,pin,s.HEADERS)
        except ValueError:count+=1
        else:raise AssertionError("invalid metadata accepted")
    with TemporaryDirectory(prefix="nba-extension-") as temp:
        path=Path(temp)/"synthetic.zip";member="platform/live_platform/runs/toy/HISTORY_ASOF.csv"
        with zipfile.ZipFile(path,"w") as z:z.writestr(member,raw)
        expected=s.sha(path.read_bytes())
        assert s.member_bytes(path,expected,member,s.sha(raw))==raw;count+=1
        for ah,name,mh in (("c"*64,member,s.sha(raw)),(expected,member,"c"*64),(expected,"../private",s.sha(raw))):
            try:s.member_bytes(path,ah,name,mh)
            except ValueError:count+=1
            else:raise AssertionError("unpinned member accepted")
    return dict(check_groups_passed=count,synthetic_metadata_rows=1,score_comparisons=0,receipt_bodies_authenticated=0,model_games_evaluated=0,certified_untouched=0)
