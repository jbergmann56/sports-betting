"""Targeted research-only controls for exact PENDING source compatibility."""
from copy import deepcopy
import hashlib
import nba_prospective_normalization as n
from test_nba_prospective_normalization import fixture,edit,repin

def run_tests():
    c,b=fixture();original=deepcopy((c,b));base=n.normalize(c,b);passed=0
    pending=deepcopy(b)
    for name in ("forecasts_R3","forecasts_R4"):
        for i in range(3):pending=edit(pending,name,"Result","PENDING",i)
    pc=repin(c,pending);before=deepcopy((pc,pending))
    out=n.normalize(pc,pending)
    assert out["predictions"]==base["predictions"] and out["segments"]==base["segments"];passed+=1
    assert (pc,pending)==before and (c,b)==original;passed+=1
    assert out["normalization"]["source_sha256"]!=base["normalization"]["source_sha256"];passed+=1
    for name in ("forecasts_R3","forecasts_R4"):
        mixed=edit(b,name,"Result","PENDING",1)
        assert n.normalize(repin(c,mixed),mixed)["predictions"]==base["predictions"];passed+=1
    rejected=0
    for value in ("W","L","PUSH","WIN","LOSS","VOID","95-108","0","pending"," PENDING","PENDING ","UNKNOWN","FINAL","PENDING\\nW"):
        for name in ("forecasts_R3","forecasts_R4"):
            bb=edit(pending,name,"Result",value,2)
            try:n.normalize(repin(c,bb),bb)
            except ValueError:rejected+=1
            else:raise AssertionError(("unsupported result accepted",value,name))
    assert rejected==28;passed+=rejected
    try:n.normalize(c,pending)
    except ValueError:passed+=1
    else:raise AssertionError("changed source accepted under old pins")
    for label in ("R3","R4"):
        cc=deepcopy(pc);cc["registered_"+label]="2026-12-29T12:00:00Z"
        try:n.normalize(cc,pending)
        except ValueError:passed+=1
        else:raise AssertionError("freeze chronology bypass")
    return dict(check_groups_passed=passed,result_token_rejections=rejected,synthetic_games=1,
        real_games=0,actual_outcomes_read=0,admissions=0,raw_mutations=0,
        old_and_new_prediction_parity=True,original_byte_pins_preserved=True)
