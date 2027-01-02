# Parlay validation — 2027-01-02 01:00 CT checkpoint
Research night starting 2027-01-01. Opening plan 6dd0efc12c0b653c92b1cb9a9e98e382090833c4 unchanged. Entry 857299264507a157b4a7450a793cc1f4f8e445d8 read back; PR31 closed, PR95 open draft (141 commits, 142 changed files at entry). Both entry CI workflows completed successfully.

## E2/E4 availability
Fresh inspection: daily scoring root 42 objects, Phase7 root 45 objects; no newer sealed review or disjoint frozen cohort identified in these locations. Latest known review Dec31 08:05 CT. No new settlement admission; Rose Bowl remains pending. Strict 22, provisional 6, exception 1, pending 5; evidence 29/34, combined diagnostic 28/34.
Public checks Jan2: primary generic and dated Jan2 booster show same 12 visible NFL promotions; static generic and static specials show same 3 Jan1 soccer promotions. Primary generic also lists completed Jan1 events. Reference prices are earlier observations, not synchronized constituent quotes, and promotional availability is not established by indexed pages. Zero new authenticated standard combined offers. Sources: https://www.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/saturday-january-2nd-202701021605 ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials .

## E1 — previously unverified historical postseason inputs
Hypothesis: original historical receipts and decompressed source payloads match pinned manifest. Two purposively selected previously unverified snapshots, 2017 and 2018 postseason. Five original files recovered privately. Archive 352 objects, validation directory 15 objects. Manifest SHA256 5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03; expected 160 keys across 2015–19 and 2021–25, weeks 1–15/post. Excluded all 20 previously verified pairs.
|snapshot|event entries|compressed bytes|decompressed bytes|days after latest event|
|---|---:|---:|---:|---:|
|2017_post|40|60835|768037|3265.787683|
|2018_post|40|59340|742763|2901.787832|
Total 80 unique event identities across these two snapshots, 120175 compressed and 1510800 decompressed bytes. Receipt and payload SHA256 checks 2/2 each; gzip CRC, JSON parsing, event chronology and within/across-batch uniqueness pass. Both observed Dec18 2026. Python and system sha256sum/gzip implementations agree. Cumulative 22/160 (13.75%) versus entry 20/160 (12.5%), opening 16/160 (10%). 138 remaining. Tonight 6 additional pairs, 181 historical event entries (not independent forecasts; no cross-batch deduplication claim). Retrospective integrity does not certify historical as-of availability. Zero new prospective observations.

### Executed reproducible check (stdlib)
```python
import hashlib,gzip,json,datetime as dt,sys
from pathlib import Path
p=Path(sys.argv[1])
sha=lambda b:hashlib.sha256(b).hexdigest()
when=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
assert sha(b'abc')=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
assert gzip.decompress(gzip.compress(b'abc',mtime=0))==b'abc'
b=(p/'research_receipt.json').read_bytes();m=json.loads(b)
assert sha(b)=='5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03'
expected={f'{y}_{w}.json.receipt' for y in [*range(2015,2020),*range(2021,2026)] for w in [*range(1,16),'post']}
assert set(m['sources'])==expected
prior={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15','2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15','2019_15','2024_15','2015_post','2016_post'}
sample={'2017_post','2018_post'}
assert len(prior)==20 and not prior&sample
allids=set()
for s in sorted(sample):
    rp=p/(s+'.json.receipt')
    if not rp.exists(): rp=p/(s+'.json.receipt.bin')
    b=rp.read_bytes();z=(p/(s+'.json.gz')).read_bytes()
    r=json.loads(b);d=gzip.decompress(z);events=json.loads(d)['events'];ids={e['id'] for e in events}
    assert sha(b)==m['sources'][s+'.json.receipt'] and sha(d)==r['sha256']
    assert all(when(e['date'])<when(r['observed']) for e in events)
    assert len(ids)==len(events) and not allids&ids
    allids.update(ids)
    print(s,len(events),len(z),len(d),r['observed'],(when(r['observed'])-max(when(e['date']) for e in events)).total_seconds()/86400,sha(b),sha(d))
print('unique',len(allids))
```
Independent system receipt/payload SHA256: 2017_post fde23f8c07467a03c9717576cf9dd3826af438109d6ed2eff8bb41c1ed3e5dc6 / db64c87b534e56de2f3c5e3ef87f7fd35a52c8c6ff304dab06ccd7719b456859; 2018_post cc1a60a7809d832f96ca99522facf410fc9d6c9e2477b09e20506878ee28c145 / 24e0822b6c70dcf60602d125f3f15caffc377918aef911b4886fc93e8438a63e.

## E3/E5 and status
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1; cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, commitment Dec20 04:48:29Z. Prior 28-game Brier P6/P7 ML .204475404/.202760272, spread .305172952/.307123908, total .233545779/.234327247. No new scores or updated uncertainty intervals, refits or joint observations. Prior 26-game nested/ML-total/spread-total Brier improvement P6 +21.82%/-0.09%/-0.60%, P7 +21.71%/-0.11%/-0.63%, diagnostic only. Direct git ls-remote retried exit128 DNS; pinned consolidated 41/260 unchanged, fingerprints 30/30, 287 inventory including 27 self-tests. Supplemental checks do not count as permanent regression.
E2 partial, E5.1 blocked, E5.3 outstanding, E1 advanced 22/160, E3 partial, E4 blocked. Formal 7/16 unchanged (V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending).
Next: check later sealed receipts/disjoint cohorts; otherwise 2021 and 2022 postseason source pairs if not already verified, or pinned regression workspace. No production modifications, model promotion, sizing changes, wagers or actual cash P&L. No raw private files, personal data, secrets or private locators included.
