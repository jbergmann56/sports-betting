# Parlay validation — 2027-01-02 midnight CT checkpoint
Night starting 2027-01-01; opening plan 6dd0efc12c0b653c92b1cb9a9e98e382090833c4 unchanged. Entry b66c78b3771ca353a08c2b86fc919f4a6425e5b9 independently read back; PR31 closed unmerged; PR95 open draft, 140 commits/141 files at entry; both entry CI workflows success. Source inspection began shortly before midnight CT.

## E2 and E4 — availability gates
Daily scoring archive 42 items and Phase7 root 45 items, unchanged; newest review Dec31 08:05 CT; no later sealed outcome receipts or new disjoint frozen cohort identified in these roots. No new settlement admitted. Keep postponed Rose Bowl pending, original six rows unchanged. Strict 22, provisional 6, supplemental exception 1, pending 5; evidence 29/34, combined diagnostic 28/34 (168 sides).
Fresh public Bovada generic and dated Jan2 booster pages show twelve matching visible promotional entries for two NFL games; static generic and static specials overview show three matching Jan1 soccer promotions. Main and alternate sportsbook snapshots disagree on Oklahoma–Wisconsin spread and Texas–Wake Forest moneyline, and the primary generic booster still lists completed Jan1 games. Public pages are not synchronized executable combined/constituent quotes. Sources: https://www.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/saturday-january-2nd-202701021605 ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials ; https://www.bovada.lv/sports?overlay=join ; https://www.bovada.lv/sports?pk_vid=dc3d526b7426dd6a . Zero new authenticated standard offers; no hypothetical prices classified as observed, no economic P&L.

## E1 — independent next batch: historical postseason source integrity
Hypothesis: previously unverified original source receipts and decompressed payloads match the pinned historical manifest. Selected two unverified postseason snapshots (2015, 2016) after the Week15 batch; purposive sample, not representative. Five original files materialized privately; manifest SHA256 5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03, 160 expected source keys (2015–19, 2021–25, weeks 1–15/post). No duplicates among 18 prior pairs.
|snapshot|events|compressed bytes|decompressed bytes|days after latest event|
|---|---:|---:|---:|---:|
|2015_post|41|33260|385217|3993.766624|
|2016_post|41|49340|587676|3629.787568|
Total 82 within-snapshot distinct event entries, 82600 compressed and 972893 decompressed bytes. Both receipt and payload SHA256 checks, gzip integrity, JSON parsing, within-snapshot event identity and chronology passed. Both source observation timestamps Dec18 2026. Python executed exit 0; independent system sha256sum and gzip -t/-dc executed exit 0 and produced same verified digests. Cumulative 20/160 (12.5%) vs 18/160 (11.25%) entry, 16/160 (10%) night opening; 140 remain. This establishes retrospective byte integrity, not historical point-in-time availability; no new prospective games or model calibration.

### Executed reproduction (Python stdlib)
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
prior={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15','2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15','2019_15','2024_15'}
sample={'2015_post','2016_post'}
assert len(prior)==18 and not prior&sample
for s in sorted(sample):
    rp=p/(s+'.json.receipt')
    if not rp.exists(): rp=p/(s+'.json.receipt.bin')
    b=rp.read_bytes();z=(p/(s+'.json.gz')).read_bytes()
    r=json.loads(b);d=gzip.decompress(z);events=json.loads(d)['events']
    assert sha(b)==m['sources'][s+'.json.receipt'] and sha(d)==r['sha256']
    assert all(when(e['date'])<when(r['observed']) for e in events)
    assert len({e['id'] for e in events})==len(events)
    print(s,len(events),len(z),len(d),r['observed'],(when(r['observed'])-max(when(e['date']) for e in events)).total_seconds()/86400)
```
Independent system output: receipt/payload SHA256 2015_post bb0235ef5c1c50550062d349fbb0107699316046b300bc3976d6196f4dd1c636 / a14ab190b04cef96cc22266544c7ca7e8c594ec1b18b53fad673afc74b55042b; 2016_post 6b446b8627632133bb2dfe66df77997e2ca093d271b83695a807ccaca00911d2 / 31366ecf89b74c7aee5c3007c4ad25425533a7d6cc480b689d63bd9a0a27f5bd.

## E3/E5 and status
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1; original cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, commitment Dec20 04:48:29Z. Prior 28-game Brier P6/P7 ML .204475404/.202760272, spread .305172952/.307123908, total .233545779/.234327247. No new predictions, uncertainty intervals, refit, or joint observations this run. Prior 26-game nested/ML-total/spread-total Brier improvement P6 +21.82%/-0.09%/-0.60%, P7 +21.71%/-0.11%/-0.63%, diagnostic only. Direct git ls-remote retried exit128 DNS; consolidated 41/260 unchanged; prior fingerprints 30/30 and inventory 287 incl 27 self-tests unchanged. Supplemental checks not counted as permanent regression. E2 partial, E5.1 blocked, E5.3 outstanding, E1 advanced 20/160, E3 partial, E4 blocked. Formal 7/16 unchanged (V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending).
Next: seek later sealed receipts/disjoint cohorts, otherwise verify new postseason pairs (2017, 2018, 2021 etc excluding prior verified) or pinned regression workspace. No production files, promotion, wagers, sizing changes, private account records or secrets. No private raw files or private locators committed.
