# December 31 03:00 CT — E1 source-revision audit

Night Dec 30–31; opening plan d7b153cf783e181b9ca93dde99f6d57885460e84 unchanged. Entry PR95 open draft head 5b0c74d9ad2bf069270bd2c364cee18d99cf242f, 122 commits / 124 files; PR31 closed unmerged. Entry checkpoint and opening plan read back; Research path guard and Verify repository contracts both completed success. No new wager or production change.

## Objective and results
Hypothesis: original upstream source archive may establish actual point-in-time availability beyond the prior numerical reproduction. Acceptance requires independently timestamped source version at or before each relevant cutoff, not just a retrospective receipt. Baseline P6 Joint Analog and challenger P7 Joint Tilt; no new model scores/refit.

Located original sibling sources directory via validation folder parent. Complete listing: 352 entries, 176 compressed JSON payloads and 176 receipts. Eligible 2015–19, 2021–25: 160 raw/receipt pairs, 16 per year (weeks 1–15 plus postseason); 2014 excluded. Historical research receipt enumerates exactly those 160 receipt names and explicitly states OUTCOME_ONLY_RETROSPECTIVE_NO_HISTORICAL_BOVADA_PRICES. All eligible archive objects have Drive creation dates between 2026-12-18 19:53:47.968Z and 19:55:25.867Z. This is archive metadata, not original provider publication history.

Drive revision list: each of 12 derived historical inputs (10 schedules, training, holdout) has exactly one visible revision dated Dec18 20:04:32.544–20:04:39.007Z. Each of seven R13 objects (four ESPN source snapshots, model_input, sources manifest, run receipt) likewise has one visible revision, Dec20 03:43:02.585–03:43:15.967Z. No previous revision returned for any of 19, and none retained forever. This does not prove no prior version ever existed.

Selected three source pairs, one early training regular week, one calibration regular week, one recent postseason. Independently verified receipt byte SHA-256 against historical research receipt and decompressed raw bytes SHA-256 against each source receipt, 3/3 each; JSON parsed, latest scheduled event date precedes capture, 3/3. No claim of verification of remaining 157 pairs.

| Snapshot | Events | Observation UTC | Days after latest scheduled event |
|---|---:|---|---:|
|2015 week 8|56|2026-12-18 19:53:52|4072.72|
|2023 week 8|54|2026-12-18 19:55:01|1153.72|
|2025 postseason|46|2026-12-18 19:55:25|332.81|

156 event entries, not new independent evaluation games. Historical archive is explicitly retrospective. Four R13 source receipt timestamps 2026-12-20 03:43:02–03Z fall 101.41016–101.41041 hours after declared 2026-12-15 16:18:26 CT cutoff and 65.42527–65.44032 minutes before P7 seal. P7 lock SHA256 independently reproduced (c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b). A pre-seal capture is not a pre-feature-cutoff capture. No independent original historical provider revision timestamps recovered; availability assumption remains unverified, not proof of actual leakage. Prior 12/12 derived file and training/fit replay still stand.

## Reproduction (executed local checks, private inputs supplied by authorized user)
```python
import json,hashlib,gzip,datetime as d
from pathlib import Path
p=Path("PRIVATE_ARCHIVE")
sha=lambda b: hashlib.sha256(b).hexdigest()
r=json.loads((p/"research_receipt.json").read_bytes())
assert set(r["sources"])=={f"{y}_{w}.json.receipt" for y in [*range(2015,2020),*range(2021,2026)] for w in [*range(1,16),"post"]}
for s in ("2015_8","2023_8","2025_post"):
    b=(p/(s+".json.receipt")).read_bytes()
    raw=gzip.decompress((p/(s+".json.gz")).read_bytes())
    rec=json.loads(b)
    assert sha(b)==r["sources"][s+".json.receipt"]
    assert sha(raw)==rec["sha256"]
    ev=json.loads(raw)["events"]
    dt=lambda x:d.datetime.fromisoformat(x.replace("Z","+00:00"))
    assert dt(rec["observed"])>max(dt(e["date"]) for e in ev)
```
Local downloaded receipt filenames had .bin suffix; equivalent code shown with original names. No private file bytes, source folder identifiers, personal data or account records published.

## E2/E5 and carry-forward
Public Dec31 refresh: primary generic and dated booster plus static generic list 12 matched football promotional identities with same displayed prices, but timestamp difference ten hours (Jan1 04:05 versus Dec31 18:05), primary additionally shows one soccer promo. Sources https://www.bovada.lv/sports/specials/parlay-booster and https://static.bovada.lv/sports/specials/parlay-booster and https://www.bovada.lv/sports/specials/parlay-booster/thursday-december-31st-202612312305 . Zero newly qualified executable standard combined offers, no hypothetical prices admitted. Direct git ls-remote failed exit128 DNS. Prior consolidated core 41/260, 287 permanent inventory (incl27 self-tests), unchanged; no new permanent cases. No newly admitted games; 34 frozen games: 10 strict,1 supplemental,12 provisional,11 pending; outcome coverage 67.65%, 0 qualified joint observations. Strict P7-P6 Brier delta +.000896468,+.004695844,+.006350462; provisional -.002456359,+.000533948,+.000265132 unchanged. Formal 7/16 unchanged. E1 advanced upstream archive custody, historical point-in-time gate remains blocked; E2 partial, E3 pending, E4 blocked, E5.1 blocked, E5.3 outstanding. Next: prioritize independently frozen prospective cohort and source-time receipt with explicit cutoff, or audit remaining 157 upstream hashes if necessary for source integrity (not prospective certification). Recover exact execution bytes when available. No new cash P&L, no model promotion.
