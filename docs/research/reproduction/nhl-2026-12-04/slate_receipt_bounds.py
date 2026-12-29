"""Maximum same-response matches are descriptive upper bounds, never selection rules."""
from collections import defaultdict
from slate_receipt_limits import maximum_lead
from slate_receipt import HERE,local,records,csv_report,write_once,WINDOWS
import sys


def counts(group):
    if not group:
        return 0,0,0
    if len({r["capture_utc"] for r in group})!=len(group):
        raise ValueError("Tied capture times")
    members = [set(r["OU"].split()) for r in group]
    union = set().union(*members)
    best = max(map(len,members))
    latest = max(group,key=lambda r:r["capture_utc"])
    return len(union),best,len(set(latest["OU"].split()))


def bounds(rows):
    for h in WINDOWS:
        for all_inputs in (0,1):
            by_day = defaultdict(list)
            for r in rows:
                assert r["issuance"]=="UNVERIFIED" and not r["ML"] and not r["PL"]
                if all_inputs and not int(r["all_inputs"]):
                    continue
                if maximum_lead([int(r["first"]),int(r["last_reported"])],h):
                    by_day[r["date"]].append(r)
            values = [counts(g) for g in by_day.values()]
            yield dict(hours=h or "any",all_inputs_required=all_inputs,dates=len(by_day),
                       covered_games=sum(int(g[0]["n"]) for g in by_day.values()),
                       ou_union=sum(v[0] for v in values),ou_one_per_date_bound=sum(v[1] for v in values),
                       ou_latest=sum(v[2] for v in values),verified_issue_time=0)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    rows = records(local(HERE/"slate_receipt_clocks.csv",
                         "fc78e64a85b8cca367d688bbf186a65153be74fe6877e90fd6735f88d23483be"))
    output = list(bounds(rows))
    print(csv_report(output))
    if "--save" in sys.argv:
        write_once("slate_receipt_bounds",csv_report(output))
