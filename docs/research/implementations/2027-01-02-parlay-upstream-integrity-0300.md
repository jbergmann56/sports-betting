# Parlay validation — 2027-01-02 03:00 CT checkpoint
Research night beginning 2027-01-01. Opening plan 6dd0efc12c0b653c92b1cb9a9e98e382090833c4 read back, unchanged. Entry d42e36b40f79c04981168a65190749034a26d671 verified as PR95 head; PR31 closed unmerged, PR95 draft open, 143 commits/144 changed files at entry. Entry CI Research path guard 53269343147 and Verify repository contracts 53269343263 both completed successfully.

## E2/E4/E5
Fresh directory inventories daily scoring 42, Phase7 45; newest located sealed review 2026-12-31 08:05 CT. No later sealed receipt or disjoint frozen cohort located in these roots. 22 strict, 6 provisional, 1 supplemental exception, 5 pending; coverage 29/34, combined diagnostic 28/34. No new outcomes admitted.
Fresh Jan2 public checks: primary generic and dated Jan2 booster show 12 matching visible NFL promotional entries, static generic three Jan1 soccer promotions. Earlier reference timestamps and stale prior-day listings cannot authenticate synchronized standard constituent/combined quotes or executable offers. Zero admitted. Sources https://www.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/saturday-january-2nd-202701021605 ; https://static.bovada.lv/sports/specials/parlay-booster .
Direct git ls-remote failed exit128 DNS. Consolidated regression remains 41/260 core previously executed, 30/30 source fingerprints previously verified, 287 inventory including 27 self-tests. Ordinary CI not equivalent.

## E1 — finish postseason source-integrity subset
Hypothesis: original receipts and uncompressed sources match pinned manifest. Archive inventory 352 objects, validation directory 15. Retrieved five original files privately: research_receipt.json, 2023_post and 2024_post receipts and gzip files. Purposive next unverified sample. Manifest membership 160 keys, seasons 2015–19 and 2021–25, weeks 1–15/post. Excluded all 24 previously verified pairs. Python and system sha256sum/gzip independently agree.
|snapshot|events|compressed bytes|decompressed bytes|days after latest event|
|---|---:|---:|---:|---:|
|2023_post|43|56768|691302|1074.809102|
|2024_post|46|65023|799148|696.809213|
89 unique event IDs in batch, 121791 compressed, 1490450 decompressed bytes. Observation timestamps 2026-12-18T19:55:06.412898+00:00 and 2026-12-18T19:55:16.016097+00:00. Receipt/payload SHA256 exact; gzip, JSON, chronology and uniqueness all passed. 26/160 (16.25%) verified, up from 24/160 (15%) at entry and 16/160 (10%) at opening. All ten eligible postseason pairs now covered (cumulative identities from prior reports, only two reexecuted this run). Remaining 134 regular-season pairs. Tonight +10 pairs and 355 event entries; no cross-batch game deduplication claimed. Retrospective hash integrity is not historical availability; no new independent predictive observations.

### Reproducible executed Python check
```python
import hashlib,gzip,json,datetime as dt,sys,subprocess
from pathlib import Path
p=Path(sys.argv[1]); sha=lambda b:hashlib.sha256(b).hexdigest(); when=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
assert sha(b'abc')=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
assert gzip.decompress(gzip.compress(b'abc',mtime=0))==b'abc'
b=(p/'research_receipt.json').read_bytes();m=json.loads(b)
assert sha(b)=='5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03'
expected={f'{y}_{w}.json.receipt' for y in [*range(2015,2020),*range(2021,2026)] for w in [*range(1,16),'post']}
assert set(m['sources'])==expected
prior={'2015_8','2023_8','2025_post','2015_1','2016_8','2019_post','2021_1','2024_8','2025_15','2015_15','2016_15','2017_15','2018_15','2021_15','2022_15','2023_15','2019_15','2024_15','2015_post','2016_post','2017_post','2018_post','2021_post','2022_post'}
sample={'2023_post','2024_post'}
assert len(prior)==24 and not prior&sample
allids=set()
for s in sorted(sample):
    rp=p/(s+'.json.receipt')
    if not rp.exists(): rp=p/(s+'.json.receipt.bin')
    zp=p/(s+'.json.gz'); b=rp.read_bytes();z=zp.read_bytes();r=json.loads(b);d=gzip.decompress(z);events=json.loads(d)['events'];ids={e['id'] for e in events}
    assert sha(b)==m['sources'][s+'.json.receipt'] and sha(d)==r['sha256']
    assert all(when(e['date'])<when(r['observed']) for e in events)
    assert len(ids)==len(events) and not allids&ids
    allids.update(ids)
    assert subprocess.check_output(['sha256sum',str(rp)]).decode().split()[0]==sha(b)
    subprocess.run(['gzip','-t',str(zp)],check=True)
    assert subprocess.check_output(['gzip','-dc',str(zp)])==d
    assert subprocess.run(['sha256sum'],input=d,capture_output=True,check=True).stdout.decode().split()[0]==sha(d)
    print(s,len(events),len(z),len(d),r['observed'],(when(r['observed'])-max(when(e['date']) for e in events)).total_seconds()/86400,sha(b),sha(d))
print('unique',len(allids),'postseason verified',len([s for s in prior|sample if s.endswith('_post')]))
```
Receipt/payload fingerprints:
2023_post dd4d304f069b07030cb260a65d0906293590a12a859128ef98740c3b46258dd3 / 2655c80d1d4df7d30452c37339ddb4b7b0986ff1652d15188c351ef142a3c4ab
2024_post 7a7a6bf8dd83b38c00b68d1fcd7da6fc272c2b0391aad00640adda088b543dd4 / 2711e7ab773755aeb29cec93925b4972e7684586b103464e4d866841f11dccb7

## E3 and plan status
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1; cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, commitment Dec20 04:48:29Z. Prior 28-game Brier P6/P7 ML .204475404/.202760272, spread .305172952/.307123908, total .233545779/.234327247. No new scores/refits or expanded-population intervals. Prior 26-game nested/ML-total/spread-total Brier improvement P6 +21.82%/-0.09%/-0.60%, P7 +21.71%/-0.11%/-0.63%; diagnostic only.
E2 partial; E5.1 blocked; E5.3 outstanding; E1 advanced 26/160; E3 partial; E4 blocked. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending.
Next: check later sealed reviews/disjoint cohorts and pinned consolidated workspace; otherwise verify remaining Week15 pair 2025_15 is already verified, select 2025_8 and 2025_1 (both absent from verified set) or other unverified regular-season pairs. No production modifications, sizing changes, promotion, wagers, cash P&L inference or private raw records/secrets/locators published.
