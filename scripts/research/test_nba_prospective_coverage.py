"""Independent calendar/coverage controls; synthetic observations carry no model-validation credit."""
from copy import deepcopy
import nba_prospective_coverage as c

def fixture(day="2026-12-29"):
    return dict(run_id="synthetic-a",slate_date=day,input_cutoff="2026-12-28T15:00:00Z",manifest_sha256="a"*64)

def run_tests():
    passed=0
    base=c.coverage([],"2026-12-28T16:06:46Z","2026-12-29T06:20:00Z")
    assert base["window_days"]==28 and base["wall_calendar_counts"]=={"CURRENT":1,"FUTURE":27}
    assert base["source_coverage_counts"]=={"BEYOND_SNAPSHOT_DATE":28};passed+=1
    before=c.coverage([],"2026-12-28T05:59:59Z","2026-12-29T05:59:59Z")
    at=c.coverage([],"2026-12-28T05:59:59Z","2026-12-29T06:00:00Z")
    assert before["wall_calendar_counts"]=={"FUTURE":28}
    assert at["wall_calendar_counts"]=={"CURRENT":1,"FUTURE":27};passed+=1
    for day in (c.FIRST+c.timedelta(days=i) for i in range(28)):
        out=c.coverage([],"2026-12-28T16:00:00Z",str(day)+"T12:00:00-06:00")
        assert sum(out["wall_calendar_counts"].values())==28
        assert out["wall_calendar_counts"].get("PAST",0)==(day-c.FIRST).days
        assert out["wall_calendar_counts"]["CURRENT"]==1
    passed+=1
    end=c.coverage([],"2026-12-28T16:00:00Z","2027-01-26T06:00:00Z")
    assert end["wall_calendar_counts"]=={"PAST":28};passed+=1
    newyear=c.coverage([],"2026-12-31T18:00:00Z","2027-01-01T05:59:59Z")
    assert newyear["report_central_date"]=="2026-12-31"
    assert newyear["wall_calendar_counts"]=={"CURRENT":1,"FUTURE":25,"PAST":2};passed+=1
    equiv=c.coverage([],"2026-12-28T10:00:00-06:00","2026-12-29T00:20:00-06:00")
    utc=c.coverage([],"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")
    for key in ("days","snapshot_age_hours","wall_calendar_counts","source_coverage_counts"):
        assert equiv[key]==utc[key]
    passed+=1
    r=fixture()
    early=c.coverage([r],"2026-12-28T16:00:00Z","2026-12-28T17:00:00Z")
    assert early["target_dates_with_manifests"]==1
    assert early["days"][0]["wall_calendar"]=="FUTURE"
    assert early["days"][0]["source_coverage"]=="MANIFEST_PRESENT_UNAUDITED";passed+=1
    same=c.coverage([r,r],"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")
    assert same["target_manifest_runs"]==1 and same["exact_duplicate_records"]==1;passed+=1
    other=fixture("2027-01-25");other["run_id"]="synthetic-b"
    left=c.coverage([r,other],"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")
    right=c.coverage([other,r],"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")
    assert left==right;passed+=1
    outside=fixture("2027-01-26")
    out=c.coverage([outside],"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")
    assert out["outside_window_runs"]==1 and out["target_manifest_runs"]==0;passed+=1
    now=c.coverage([],"2027-01-01T18:00:00Z","2027-01-01T19:00:00Z")
    assert now["source_coverage_counts"]=={"BEYOND_SNAPSHOT_DATE":24,"PAST_SNAPSHOT_DAY_UNSEEN":3,"SNAPSHOT_DAY_UNSEEN":1}
    passed+=1
    saved=deepcopy(r);c.coverage([r],"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")
    assert r==saved;passed+=1
    for field,value in (("run_id",""),("slate_date","20261229"),("slate_date","2027-02-30"),
        ("input_cutoff","2026-12-28T15:00:00"),("input_cutoff","2026-12-29T15:00:00Z"),
        ("manifest_sha256","no-digest"),("outcome","WIN"),("accounts",{})):
        bad=deepcopy(r);bad[field]=value
        try:
            c.coverage([bad],"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")
        except ValueError:
            passed+=1
        else:
            raise AssertionError(field)
    conflict=deepcopy(r);conflict["manifest_sha256"]="b"*64
    try:
        c.coverage([r,conflict],"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")
    except ValueError:
        passed+=1
    else:
        raise AssertionError("changed run accepted")
    for args in (([],"2026-12-29T07:00:00Z","2026-12-29T06:20:00Z"),
                 ([],"2026-12-28T16:00:00","2026-12-29T06:20:00Z"),
                 ([],"2026-12-28T16:00:00Z","2026-12-29T06:20:00"),
                 ({},"2026-12-28T16:00:00Z","2026-12-29T06:20:00Z")):
        try:
            c.coverage(*args)
        except ValueError:
            passed+=1
        else:
            raise AssertionError("invalid clock/list accepted")
    return dict(check_groups_passed=passed,calendar_dates_exercised=28,
                new_model_validation_games=0,new_admissions=0,outcomes_read=0)
