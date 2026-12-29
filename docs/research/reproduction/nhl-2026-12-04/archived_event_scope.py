"""Reconcile five years of archived event URL filters to verified response inventories."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from urllib.parse import parse_qs,urlsplit,unquote

import prior_coupons as p
import summer_coupons as s

PINS = {
    "prior_coupons_indices":"5cf334c330d7e742df1d0b6faccf472d46a2f4bb1c234ff94ba308d55ec06370",
    "prior_coupons_sources":"6accf2a20e947b60f09aad488b1d10b2de2817965926e772fbf74147a468623a",
    "summer_coupons_queries":"13cb6e26c5a52076c55479e38d16e6957fe3c9c0b33518eb68caadd54f2de116",
    "summer_coupons_sources":"eb89c52203f8b5b7c8827b864dd8081224b37d5d4b5650c43907c42a82138783",
}
OTHER_HOCKEY = {"ahl","ncaa-hockey","shl","pro-hockey-league","extraliga"}


def read(name):
    return s.records(s.local(s.HERE/(name+".csv"),PINS[name]))


def classify(url):
    parsed = urlsplit(url)
    path = unquote(parsed.path).lower().rstrip("/")
    query = parse_qs(parsed.query)
    assert parsed.hostname=="www.bovada.lv" and path.startswith("/services/sports/event/")
    if query.get("liveOnly")==["true"]:
        return "live_only",""
    if path.endswith("/player-props-gateway/api/schedule"):
        return "player_props_schedule",""
    if path.endswith("/streamconfig") or "/nav/" in path:
        return "navigation_or_stream",""
    assert "/events/" in path and "/description/" in path
    text = unquote(url).lower()
    assert not any(k in text for k in ("nhl","23142","2100"))
    category = path.split("/description/")[1].strip("/").split("/")[0]
    if category=="hockey":
        league = path.split("/")[-1]
        assert league in OTHER_HOCKEY
        return "other_hockey",league
    assert category and "hockey" not in text
    return "other_category",category


def inventory(root):
    refs = {(r["capture_utc"],r["original_url"],r.get("cdx",r.get("cdx_digest"))):r["response_sha256"]
            for r in read("prior_coupons_sources")+read("summer_coupons_sources")}
    assert len(refs)==64
    groups = []
    known = set()
    for i in read("prior_coupons_indices")+read("summer_coupons_queries"):
        if i.get("role")=="weekend":
            continue
        raw = (root/i.get("folder",p.INDEX)/(i["day"]+".body")).read_bytes()
        assert sha256(raw).hexdigest()==i["sha256"]
        query = parse_qs(urlsplit(i["url"]).query)
        assert query["url"]==["www.bovada.lv/services/sports/event/*"]
        start,end = query["from"][0],query["to"][0]
        entries = s.parse(raw)
        assert len(entries)==int(i["count"]) and not known.intersection(entries)
        known.update(entries)
        buckets = Counter()
        for t,u,status,h in entries:
            assert start<=t[:8]<=end and status=="200"
            digest = refs.pop((t,u,h),None)
            assert s.candidate(u)==bool(digest)
            buckets[("verified_response","") if digest else classify(u)]+=1
        assert buckets["verified_response",""]==int(i["candidates"])
        for (reason,category),n in sorted(buckets.items()):
            groups.append(dict(start=start,end=end,index_sha256=i["sha256"],reason=reason,category=category,count=n))
    assert not refs and len(known)==1285
    return groups


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    result = inventory(Path.home()/"Documents/ChatGPT/Gambling/outputs")
    s.write_once("archived_event_scope",s.csv_report(result))
