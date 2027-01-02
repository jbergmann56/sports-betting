"""Offline November response chronology and paired snapshot sensitivity."""
import hashlib
import json
from pathlib import Path
import zipfile

import pandas as pd

from scripts.research.ncaabb.november_chronology import audit, check


def inspect(folder, repo=Path(".")):
    batches, markets = audit(folder, repo)
    batches = batches[batches.manifest].sort_values("capture")
    check(len(batches) == 12, "nonmanual coverage")
    rows, comparisons = [], []
    for b in batches.itertuples():
        with zipfile.ZipFile(folder / b.source) as z:
            def read(filename):
                key, = [n for n in z.namelist() if n.split("/")[-1] == filename]
                return z.read(key)

            meta = json.loads(read("quote_capture.json"))
            manifest = json.loads(read("manifest.json"))
            data = read("bovada_raw.json")
            check(meta["bytes"] == len(data) and meta["captured_utc"] == b.capture and
                  meta["endpoint"].split("?", 1)[0] == manifest["endpoint"], "capture metadata")
            check(meta.get("sha256", b.raw_sha256) == hashlib.sha256(data).hexdigest(), "digest")
            alternate = [k for k in z.namelist() if "bovada_alternate" in k]
            check(all(z.read(k) == data for k in alternate), "new alternate")
            if b.week == 4:
                check(json.loads(read("book_access_audit.json")) == [meta], "access audit")
            events_espn = json.loads(read("espn_"+b.date.replace("-", "")+".json"))["events"]
            schedule = {str(e["id"]): e["date"] for e in events_espn}
            status = {str(e["id"]): e["status"]["type"]["state"] for e in events_espn}
            last = max(pd.Timestamp(x["retrieved_utc"]) for x in
                       json.loads(read("scoreboard_fetch_manifest.json")))
        cap = pd.Timestamp(b.capture)
        score = pd.Timestamp(b.scored)
        g = markets[markets.quote_captured_utc.eq(b.capture)]
        check(pd.to_datetime(g.games_count_observed_utc, utc=True).eq(last).all() and
              last < cap < score and g.ordered.all(), "local chronology")
        unique = g.drop_duplicates("espn_game_id")
        espn = pd.to_datetime(unique.espn_game_id.map(schedule), utc=True)
        book = pd.to_datetime(unique.start_time_utc, utc=True)
        check(espn.notna().all() and len(unique) == b.games, "schedule IDs")
        check(unique.espn_game_id.map(status).eq("pre").all(), "ESPN state")
        strict = g.linked & (pd.to_datetime(g.scored_timestamp_utc, utc=True) <
                             pd.to_datetime(g.espn_game_id.map(schedule), utc=True))
        margins = (espn - pd.to_datetime(unique.scored_timestamp_utc, utc=True)).dt.total_seconds()
        events = [e for block in json.loads(data) for e in block["events"]]
        seen = {str(e["id"]): e for e in events}
        check(len(seen) == len(events), "duplicate event")
        ids = g.bovada_event_id.unique()
        ages = [(cap-pd.Timestamp(seen[k]["lastModified"], unit="ms", tz="UTC")).total_seconds()
                for k in ids]
        response = pd.Timestamp(meta["response_date"]) if meta.get("response_date") else None
        if response is not None:
            check(last < response <= cap and meta["response_age"] == "0", "response order")
        rows.append(dict(date=b.date, capture=b.capture, endpoint_sha256=hashlib.sha256(meta["endpoint"].encode()).hexdigest(), raw_events=len(events), scored_events=len(ids),
                         markets=len(g), linked=int(g.linked.sum()), last_counts=last.isoformat(),
                         response=response.isoformat() if response is not None else None,
                         response_age=meta.get("response_age"), first_score=b.scored,
                         strict_links=int(strict.sum()), tip_difference=espn.ne(book).sum(), earliest_espn_margin_s=margins.min(),
                         late_espn=margins.le(0).sum(),
                         modified_after=sum(t < 0 for t in ages), min_age_s=min(ages), max_age_s=max(ages),
                         duplicate_files=len(alternate), sha256=b.raw_sha256))

    for date, pair in batches.groupby("date"):
        if len(pair) == 1:
            continue
        first, second = [markets[markets.quote_captured_utc.eq(t)] for t in pair.capture]
        keys = ["espn_game_id", "bovada_event_id", "market"]
        x = first.merge(second, on=keys, suffixes=("", "_new"), validate="one_to_one")
        check(len(x) == len(second), "refresh coverage")
        x["shift"] = (pd.to_datetime(x.start_time_utc_new, utc=True) -
                      pd.to_datetime(x.start_time_utc, utc=True)).dt.total_seconds()/60
        for market, block in x.groupby("market"):
            g = block[block.linked & block.linked_new & block["shift"].eq(0)]
            line = g.market_line.ne(g.market_line_new) & ~(
                g.market_line.isna() & g.market_line_new.isna())
            odds = (g.away_or_over_odds.ne(g.away_or_over_odds_new) |
                    g.home_or_under_odds.ne(g.home_or_under_odds_new))
            comparisons.append(dict(date=date, market=market, repeated=len(block), stable_linked=len(g),
                                    changed_tip=block["shift"].ne(0).sum(), max_shift_min=block["shift"].abs().max(),
                                    first_only=int((block.linked & ~block.linked_new).sum()),
                                    second_only=int((~block.linked & block.linked_new).sum()),
                                    neither=int((~block.linked & ~block.linked_new).sum()),
                                    line_change=int(line.sum()), odds_only=int((odds & ~line).sum()),
                                    unchanged=int((~line & ~odds).sum())))
    return pd.DataFrame(rows), pd.DataFrame(comparisons)
