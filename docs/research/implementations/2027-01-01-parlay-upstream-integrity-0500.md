# Parlay research — 2027-01-01 05:00 CT
Night starting 2026-12-31. Opening plan 36078e4f667c9afb0ee641be6b1ee0b4646fbd4e unchanged. Entry 5151b843862c5c3a1711a6d05673920c11a2d979 read back from PR95; open draft, 134 commits/136 changed files. PR31 closed. Entry workflows Verify repository contracts and Research path guard both successful.

## E2 and E4 gate refresh
Direct complete listings of daily archive (41 items) and Phase7 root (43 items) show no later sealed Dec31 outcome review or disjoint pregame cohort in those locations. Four provisional outcomes remain unupgraded; 22 strict, four provisional, one exception, seven pending (27/34 overall). No new independent games. Public primary and static Bovada booster pages checked Jan1: six visible NFL combinations agree in identity and displayed promotional price; primary also shows three Jan1 soccer promotions, whereas static generic excerpt is still Dec31 and has different visible categories. Static specials overview checked; dated Jan1 page retrieval returned an error. No synchronized standard combined/leg quotes or proof of executability; zero qualifying offers. Public sources https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials . No promotional prices admitted as standard quotes.

## E1 — next independent historical integrity batch
Hypothesis: seven additional original source receipt/payload pairs exactly reproduce the historical research manifest. Selected previously unverified week-15 snapshots with small compressed payloads across support and calibration years (purposive, not random). Archive list 352 objects; manifest contains precisely the 160 eligible receipt keys (2015–19,2021–25; weeks 1–15 and postseason). Exclude 2014,2020 and nine prior verified pairs. Fifteen files retrieved (one manifest plus seven pairs). Two independent executions: JavaScript SHA-256/DEFLATE with gzip CRC and size verification, and Python stdlib replay. Exact receipt and decompressed SHA-256 match in all seven cases; JSON parsing and observation-after-event checks pass. Both implementations agree.

| snapshot | event entries | compressed bytes | raw bytes | delay days |
|---|---:|---:|---:|---:|
|2015_15|1|2778|12512|4023.99578|
|2016_15|1|2810|12870|3659.99590|
|2017_15|1|2816|12728|3295.99601|
|2018_15|1|2806|12762|2931.99616|
|2021_15|1|2733|12758|1832.99638|
|2022_15|1|2895|13293|1468.99649|
|2023_15|1|3899|21220|1104.99660|
|Total|7|20737|98143|—|

All source observations Dec18 2026 UTC. Each response contains just one event entry; these are not seven independent prospective forecasts. Byte-integrity coverage 9/160 -> 16/160 (5.625% -> 10%); tonight 3 -> 16, 13 new pairs, 144 remaining. This demonstrates retrospective file integrity, not historical point-in-time availability. No new model fit or scores. P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 baseline, P7 NCAAFB_P7_JOINT_TILT_20261219_V1 challenger. Original cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, seal Dec20 04:48:29Z. Prior 26-game diagnostic unchanged: P7 minus P6 marginal Brier ML -.001362135, spread +.001512810, total +.000696148; all intervals include zero. Prior non-nested reconstructed joint comparison favors independence descriptively in 8/8 population/model/pair comparisons; no independent empirical joint certification.

### Executed Python reproduction
Private inputs are required locally; no raw provider data, account records or private source locators are committed.
```python
import datetime as dt, gzip, hashlib, json, sys
from pathlib import Path
SAMPLE=('2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15')
PRIOR={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15'}
sha=lambda b: hashlib.sha256(b).hexdigest()
when=lambda t:dt.datetime.fromisoformat(t.replace('Z','+00:00'))
def audit(p):
    assert sha(b'abc')=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
    assert gzip.decompress(gzip.compress(b'abc',mtime=0))==b'abc'
    m=json.loads((p/'research_receipt.json').read_bytes())
    expected={f'{y}_{w}.json.receipt' for y in [*range(2015,2020),*range(2021,2026)] for w in [*range(1,16),'post']}
    assert set(m['sources'])==expected and not set(SAMPLE)&PRIOR
    results=[]
    for s in SAMPLE:
        rp=p/(s+'.json.receipt'); rp=rp if rp.exists() else p/(s+'.json.receipt.bin')
        b=rp.read_bytes(); c=(p/(s+'.json.gz')).read_bytes(); raw=gzip.decompress(c)
        r=json.loads(b); events=json.loads(raw)['events']
        assert sha(b)==m['sources'][s+'.json.receipt'] and sha(raw)==r['sha256']
        delay=(when(r['observed'])-max(when(e['date']) for e in events)).total_seconds()/86400
        assert delay>0
        results.append(dict(snapshot=s,events=len(events),compressed=len(c),raw=len(raw),delay=round(delay,5)))
    return results
if __name__=='__main__':
    rows=audit(Path(sys.argv[1]));print(json.dumps(rows,indent=2));print({k:sum(r[k] for r in rows) for k in ('events','compressed','raw')})
```
Python exit0, JS independently passed. Direct git ls-remote retried, exit128 hostname resolution. Connected GitHub works. E5 unchanged: 30 regression source fingerprints, 41/260 last consolidated core execution, 287 permanent inventory incl 27 self-tests. No permanent tests added.

## Checkpoint
E2 partial, E5.1 blocked, E5.3 outstanding, E1 advanced seven pairs (16/160), E3 reconstructed diagnostic only, E4 blocked zero standard offers. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending. Next: recheck later sealed receipts/disjoint pregame cohorts, then verify more upstream pairs or consolidated regression; reconcile opening plan at closing. No wagers, production changes, model promotion, sizing changes or cash P&L.
