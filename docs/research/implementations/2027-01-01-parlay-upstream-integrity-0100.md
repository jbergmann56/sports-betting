# Parlay research — 2027-01-01 01:00 CT
Night starting 2026-12-31; opening plan 36078e4f667c9afb0ee641be6b1ee0b4646fbd4e unchanged. Entry 23e9b6b53cc0310779fd4cb1b1926469e84f6f4a, PR95 open draft (130 commits, 132 files), PR31 closed unmerged. Entry checkpoint read back and both entry workflows (Research path guard; Verify repository contracts) completed success.

## E2 — receipt availability and offer refresh
Rechecked complete dated daily archive root, Dec30 run directory and Phase7 review root. No Dec31 sealed scoring directory or later settlement review visible; latest sealed run remains Dec30 23:14 CT and settlement review Dec30 19:09 CT. Four Dec31 provisional outcomes cannot be upgraded. Seven pending games, 22 strict, four provisional, one supplemental, 27/34 overall evidence; no new independent physical games. P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 baseline; P7 NCAAFB_P7_JOINT_TILT_20261219_V1 challenger. Original feature cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, seal Dec20 04:48:29Z. No refit or score changes.
Public Jan1 checks of primary and static booster, static specials overview, dated Dec31 and Jan1 booster pages. Six NFL promotional identities/prices match across primary/static. Five CFB identities/prices match static booster and static overview, with one different visible combination in each. Four NBA late-games promotional identities match primary/static, three prices agree and one advertised price differs (assists combination). Three Jan1 soccer promotional identities agree between primary generic and dated Jan1 page. No authenticated standard combined offer, no admission. Pages: https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials ; https://www.bovada.lv/sports/specials/parlay-booster/thursday-december-31st-202612312305 ; https://www.bovada.lv/sports/specials/parlay-booster/friday-january-1st-202701012300 . Primary and static public board snapshots also show different single-market totals for one upcoming football event; no synchronized raw offer/leg receipt. Public displayed page dates are not proof of executability.

## E1 — independent upstream byte integrity (fallback in opening plan)
Hypothesis: additional original source/receipt pairs reproduce the historical research manifest and each receipt's decompressed provider SHA256. Six purposively selected distinct snapshots across training and calibration seasons, excluding the three already verified (2015_8,2023_8,2025_post) and excluded 2014/2020. Recovered original research_receipt.json, six receipt files and six gzip payloads; verified manifest membership equals all 160 expected eligible weeks/postseason pairs (2015–19 and 2021–25; weeks 1–15 and postseason). Two implementations executed: independent JS SHA256/DEFLATE replay and local Python stdlib replay with gzip integrity checks. Both known-answer tests passed and results agreed. Each receipt SHA256 matched manifest, each decompressed payload SHA256 matched receipt; all JSON parsed and observed timestamps follow latest scheduled event. This is not a random sample or evidence of provider availability at original cutoff.

| snapshot | provider event entries | days after latest scheduled event | compressed bytes | decompressed bytes |
|---|---:|---:|---:|---:|
|2015_1|88|4119.82903|65381|788616|
|2016_8|57|3708.72501|70751|901407|
|2019_post|40|2530.78795|58847|742979|
|2021_1|89|1928.82962|96095|1196278|
|2024_8|59|789.72583|74562|930239|
|2025_15|9|376.78849|13139|141830|

New 6/6 receipt hashes and 6/6 decompressed hashes pass; 342 provider event entries (not independent evaluation observations), 378775 compressed bytes, 4701349 decompressed bytes. All observations Dec18 2026 UTC. Cumulative archive pairs independently byte-verified 9/160 (5.625%) from 3/160 (1.875%); 151 remain. Historical point-in-time source availability still zero independently established. No historical bookmaker prices inferred.

### Executed reproduction (Python stdlib; authorized private inputs only)
```python
import datetime as dt
import gzip
import hashlib
import json
import sys
from pathlib import Path

SAMPLE = ('2015_1', '2016_8', '2019_post', '2021_1', '2024_8', '2025_15')
PRIOR = {'2015_8', '2023_8', '2025_post'}
sha = lambda b: hashlib.sha256(b).hexdigest()
when = lambda t: dt.datetime.fromisoformat(t.replace('Z', '+00:00'))

def audit(p):
    assert sha(b'abc') == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
    assert gzip.decompress(gzip.compress(b'abc', mtime=0)) == b'abc'
    m = json.loads((p/'research_receipt.json').read_bytes())
    expected = {f'{y}_{w}.json.receipt' for y in [*range(2015,2020),*range(2021,2026)] for w in [*range(1,16),'post']}
    assert set(m['sources']) == expected
    assert not set(SAMPLE) & PRIOR
    results=[]
    for s in SAMPLE:
        rp=p/(s+'.json.receipt')
        if not rp.exists(): rp=p/(s+'.json.receipt.bin')
        b=rp.read_bytes(); c=(p/(s+'.json.gz')).read_bytes(); raw=gzip.decompress(c)
        r=json.loads(b); events=json.loads(raw)['events']
        assert sha(b)==m['sources'][s+'.json.receipt']
        assert sha(raw)==r['sha256']
        latest=max(when(e['date']) for e in events)
        delay=(when(r['observed'])-latest).total_seconds()/86400
        assert delay>0
        results.append(dict(snapshot=s,events=len(events),delay_days=round(delay,5),compressed_bytes=len(c),raw_bytes=len(raw)))
    return results

if __name__=='__main__':
    rows=audit(Path(sys.argv[1]))
    print(json.dumps(rows, indent=2))
    print('totals:',{k:sum(r[k] for r in rows) for k in ('events','compressed_bytes','raw_bytes')})
```
Python exit 0; direct git ls-remote retried and failed DNS exit128. Consolidated 41/260 core, 30 fingerprints, 287 permanent inventory incl27 self-tests unchanged. No permanent test added; source audit is supplemental.

## Checkpoint
Strict 22-game Brier deltas (P7-P6) -.000932346,+.002425719,+.003031191 (ML/spread/total); combined 26-game diagnostic -.001362135,+.001512810,+.000696148, prior paired bootstrap all crosses zero; no new scores, empirical joint observations, cash P&L or economic comparison. E2 remains partial; E5.1 blocked and E5.3 outstanding; E1 advanced 6 new pairs but availability unresolved; E3 pending qualifying evidence, E4 blocked. Formal 7/16 unchanged (V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8 partial; V4.4,V4.9 blocked; V4.10 pending). Next: recheck later sealed receipts and disjoint prospective cohorts; if unavailable verify further untested upstream pairs or independent regression evidence. No production, model roles, scoring, sizing, promotion, wagers or personal account data changes; private files and source locators not committed.
