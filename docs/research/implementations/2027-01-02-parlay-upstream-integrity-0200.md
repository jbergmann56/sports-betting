# Parlay validation — 2027-01-02 02:00 CT checkpoint
Research night beginning 2027-01-01. Opening plan 6dd0efc12c0b653c92b1cb9a9e98e382090833c4 unchanged. Entry 8827141713a634a34a8ee4b9e5826bb3d352c7a8 read back. PR31 closed unmerged; PR95 open draft, 142 commits and 143 changed files at entry. Entry CI: Research path guard and Verify repository contracts both completed successfully.

## E2/E4 availability
Fresh directory checks: daily scoring root 42 objects, Phase7 root 45 objects; no newer sealed review or disjoint frozen cohort located in these roots. Latest located review Dec31 08:05 CT. Strict 22, provisional 6, supplemental exception 1, pending 5; coverage 29/34, combined diagnostic 28/34. No new admissions.
Jan2 public checks: primary generic and dated Jan2 booster show 12 matching visible NFL promotions, static generic shows three Jan1 soccer promotions. Earlier reference timestamps and stale Jan1 event listings do not establish contemporaneous standard offer availability or synchronized constituent quotes. Zero admitted. Sources: https://www.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/saturday-january-2nd-202701021605 ; https://static.bovada.lv/sports/specials/parlay-booster .

## E1 — additional postseason integrity
Hypothesis: recovered receipts and uncompressed source data match original pinned manifest. Archive inventory 352 objects, validation folder 15. Five original files retrieved privately: research_receipt.json plus 2021_post and 2022_post receipt and gzip pairs. Purposive next unverified postseason sample. Exact manifest membership 160 keys, seasons 2015–19 and 2021–25, weeks 1–15/post. Excluded all 22 previously verified pairs. SHA-256, gzip integrity, JSON, event uniqueness within/across this batch and chronology all pass. Python and independent system sha256sum/gzip agree.
|snapshot|events|compressed bytes|decompressed bytes|days after latest event|
|---|---:|---:|---:|---:|
|2021_post|43|54122|636893|1802.788056|
|2022_post|42|54343|676725|1438.808995|
85 unique IDs within this batch, 108465 compressed and 1313618 decompressed bytes. Observed 2026-12-18T19:54:48.037963+00:00 and 2026-12-18T19:54:57.184222+00:00 respectively. 24/160 verified (15%), up from 22/160 (13.75%) at entry and 16/160 (10%) at opening; 136 remain. Tonight +8 pairs and 266 event entries, not independently frozen predictions, no cross-batch event deduplication claim. Retrospective hash integrity is not historical as-of availability. No new independent joint observations.

### Executed reproducible check (stdlib)
```python
import hashlib,gzip,json,datetime as dt,sys
from pathlib import Path
p=Path(sys.argv[1]); sha=lambda b:hashlib.sha256(b).hexdigest(); when=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
assert sha(b'abc')=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
assert gzip.decompress(gzip.compress(b'abc',mtime=0))==b'abc'
b=(p/'research_receipt.json').read_bytes();m=json.loads(b)
assert sha(b)=='5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03'
expected={f'{y}_{w}.json.receipt' for y in [*range(2015,2020),*range(2021,2026)] for w in [*range(1,16),'post']}
assert set(m['sources'])==expected
prior={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15','2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15','2019_15','2024_15','2015_post','2016_post','2017_post','2018_post'}
sample={'2021_post','2022_post'}
assert len(prior)==22 and not prior&sample
allids=set()
for s in sorted(sample):
    rp=p/(s+'.json.receipt')
    if not rp.exists(): rp=p/(s+'.json.receipt.bin')
    b=rp.read_bytes();z=(p/(s+'.json.gz')).read_bytes();r=json.loads(b);d=gzip.decompress(z);events=json.loads(d)['events'];ids={e['id'] for e in events}
    assert sha(b)==m['sources'][s+'.json.receipt'] and sha(d)==r['sha256']
    assert all(when(e['date'])<when(r['observed']) for e in events)
    assert len(ids)==len(events) and not allids&ids
    allids.update(ids)
    print(s,len(events),len(z),len(d),r['observed'],(when(r['observed'])-max(when(e['date']) for e in events)).total_seconds()/86400,sha(b),sha(d))
print('unique',len(allids))
```
Independent receipt/payload hashes:
2021_post 2e6837b75f6f0de278e2ac0711dcb5eecd6eaffb5d37089c8e6538ff16e2306b / ef6feb567fb7fdbd0ffc36316ad90dfca86499d1f956c6f2ae15b2f8fb662b2b
2022_post e3fb31811fab247768976ad3fd5fdb94bc49d94dd27910ad90dbeb3f8c9f6880 / e621bfe60cf878950da4779e1f073c34ee74037cd90b015c42b6f24816cd5ac2

## E3/E5 and plan
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1; cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, commitment Dec20 04:48:29Z. Prior 28-game Brier P6/P7 ML .204475404/.202760272, spread .305172952/.307123908, total .233545779/.234327247. No new scores, refits or expanded uncertainty intervals. Previous 26-game nested/ML-total/spread-total Brier improvement P6 +21.82%/-0.09%/-0.60%, P7 +21.71%/-0.11%/-0.63%; diagnostic only. Direct git ls-remote retry failed exit128 DNS; pinned consolidated execution remains 41/260, fingerprints 30/30, 287 inventory including 27 self-tests. New checks supplemental.
E2 partial; E5.1 blocked; E5.3 outstanding; E1 advanced 24/160; E3 partial; E4 blocked. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending.
Next: check later sealed reviews/disjoint cohorts; otherwise 2023_post and 2024_post if unverified, or pinned consolidated workspace. No production modifications, sizing changes, promotion, wagers, cash P&L inference or private raw data/secrets/locators published.
