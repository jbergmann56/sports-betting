"""Deterministic research tests for first-capture selection and evidence-gate failures."""
from copy import deepcopy
from itertools import permutations
import nba_prospective_admission as a


def fixture():
    t=lambda h:f"2026-12-29T{h:02d}:00:00+00:00"
    return dict(slate_date="2026-12-29",away="Away Club",home="Home Club",physical_id="game-one",
        run_id="run-a",input_cutoff=t(10),received=t(11),started=t(12),freeze_R3=t(13),
        freeze_R4=t(14),registered_R3=t(15),registered_R4=t(15),inserted=t(16),
        tip="2026-12-30T02:00:00+00:00",history_last="2026-12-28",physical=True,live=False,
        releases=deepcopy(a.RELEASES),fingerprints=deepcopy(a.FINGERPRINTS),
        evidence={k:"a"*64 for k in a.DIGESTS},
        audits={k:dict(status="PASS",report_sha256="b"*64) for k in a.AUDITS})


def run_tests():
    passed=0
    r=fixture()
    def admitted(x):
        return a.assemble([x])["summary"]["admitted"]==1
    assert admitted(r);passed+=1
    changes=[("live",True),("physical",False),("physical_id",""),
        ("releases",{"R3":"different","R4":a.RELEASES["R4"]}),
        ("fingerprints",{}),("evidence",{}),("audits",{}),
        ("input_cutoff","2026-12-29T11:30:00Z"),
        ("received","2026-12-29T13:00:00Z"),
        ("started","2026-12-29T15:00:00Z"),
        ("freeze_R3","2026-12-29T16:30:00Z"),
        ("registered_R3","2026-12-29T12:00:00Z"),
        ("registered_R4","2026-12-29T12:00:00Z"),
        ("inserted","2026-12-30T02:00:00Z"),
        ("tip","2026-12-30T14:00:00Z"),
        ("history_last","2026-12-29"),("history_last","2026-12-20"),
        ("freeze_R3",None),("registered_R3","2026-12-29T15:00:00"),
        ("evidence",None),("audits",None),("physical_id",[]),
        ("outcome","win"),("metadata",{"accounts":{"balance":100}})]
    for k,v in changes:
        x=deepcopy(r);x[k]=v
        assert not admitted(x),(k,v)
        passed+=1
    for label in a.AUDITS:
        x=deepcopy(r);x["audits"][label]["status"]="MISSING"
        assert not admitted(x)
        passed+=1
    earlier=deepcopy(r);earlier["evidence"]={}
    later=deepcopy(r);later["run_id"]="run-b";later["input_cutoff"]="2026-12-29T10:30:00Z"
    out=a.assemble([later,earlier])
    assert out["summary"]["rejected"]==1 and out["private_decisions"][0]["source_run"]=="run-a"
    passed+=1
    assert a.assemble([r,r])["summary"]["exact_duplicates"]==1;passed+=1
    conflict=deepcopy(r);conflict["history_last"]="2026-12-27"
    assert a.assemble([r,conflict])["private_decisions"][0]["reasons"]==["AMBIGUOUS_FIRST_CAPTURE"];passed+=1
    bad_clock=deepcopy(later);bad_clock["input_cutoff"]=None
    assert a.assemble([r,bad_clock])["summary"]["admitted"]==0;passed+=1
    collision=deepcopy(r);collision["home"]="Other Home"
    assert a.assemble([r,collision])["summary"]["admitted"]==0;passed+=1
    for day in ("2026-12-28","2027-01-26"):
        x=deepcopy(r);x["slate_date"]=day
        assert a.assemble([x])["summary"]["outside_window"]==1;passed+=1
    bad=deepcopy(r);bad["away"]=bad["home"]
    assert a.assemble([bad])["summary"]["invalid_identity_records"]==1;passed+=1
    corrupt=deepcopy(r);corrupt["audits"]["source_bytes"]=None
    assert not admitted(corrupt);passed+=1
    baseline=a.assemble([r,later,deepcopy(r)])
    for order in permutations([r,later,deepcopy(r)]):
        assert a.assemble(order)==baseline
    passed+=1
    before=deepcopy(r);a.assemble([r])
    assert r==before;passed+=1
    last=deepcopy(r)
    for k in a.CLOCKS:
        last[k]=last[k].replace("2026-12-29","2027-01-25").replace("2026-12-30","2027-01-26")
    last["slate_date"]="2027-01-25";last["history_last"]="2027-01-24"
    assert admitted(last);passed+=1
    locked=a.assemble([earlier])
    changed=a.assemble([later])
    merge=a.extend_locked(locked,changed)
    assert merge["private_decisions"]==locked["private_decisions"] and merge["summary"]["locked_source_conflicts"]==1
    passed+=1
    assert a.extend_locked(merge,changed)==merge;passed+=1
    assert a.extend_locked(locked,a.assemble([last]))["summary"]["candidate_games"]==2;passed+=1
    wrong=deepcopy(changed);wrong["summary"]["window_last"]="2027-02-01"
    try:
        a.extend_locked(locked,wrong)
    except ValueError:
        passed+=1
    else:
        raise AssertionError("changed window accepted")
    return dict(check_groups_passed=passed,permutation_orders=6,real_validation_credit=0)
