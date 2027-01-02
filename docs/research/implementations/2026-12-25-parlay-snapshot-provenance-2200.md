# Parlay research — 2026-12-25 22:00 CT
Night starting Dec 25. Plan committed before analysis at 4058524aa7c1a1132a3e253439cb92b76218bab3. Incoming #95 HEAD cd004ef8cd48c81040d6d9a01db8627e04772f40; both previous closing workflows now verified successful, 59 commits/61 research paths at entry. #31 closed unmerged, #56 merged research import. No later verified #95 checkpoint; prior usage-limit runs did not advance evidence.

## E1: snapshot replay is not an independent pregame anchor
Hypothesis: new exchange architecture improves source-byte custody, not proof of original pregame availability. Read main docs/model-data/exchange.md (blob 520dc0858311a9b7d7dc6a9555734bd668c1a6dc), gambling/sync/replay_evidence.py (blob e62c8b74049a9eba742a790c6166e34eddfeb8e9), #117, #132, and research scope rules. #132 merged Dec 23 UTC, is documentation only; per-sport implementation explicitly planned after NFL certification Dec 30, with parlay last. No evidence of a later implementation in targeted PR search. Do not change platform code or accelerate its timeline.

Documented S3 combined snapshot published Dec 22 05:02:51 UTC: manifest SHA256 038f42988e2dfb9b609658d0367c2f0609559591ffe6dc3ba93a47aa2192885c, 53 versions, 84 runs (66 LIVE, 13 RESEARCH, 5 GOLDEN_FIXTURE), 541 sources, 612 pins withheld for privacy. These are reported inventory counts, not newly downloaded or verified records or independent cohorts. Earlier snapshot withdrawn; never use it. Corrected snapshot retains some model-only NBA files but cannot reproduce complete NBA LIVE runs because necessary context is withheld. Documented NBA_R4_20261112 replay is 12x34, max absolute difference 7.77e-16 on Windows; tolerance 1e-9, not universal exact-byte parity. This is previously reported replay evidence, not new pregame predictions.

| Gate | Current snapshot/replay support | Additional research evidence required |
|---|---|---|
| Source custody | verified snapshot DB/catalog, each pinned input rehashed | independently recover exact original prediction and feature bytes; preserve manifest hash, sport and run/release identifiers |
| Replay numerical parity | raw and normalized output hashes, fixture tolerance | distinguish regenerated files from original source bytes |
| Chronology | executed_utc records replay time; normalization explicitly drops Frozen_UTC for NBA golden run | exact original manifest independently timestamped before earliest actual start; pregame feature availability and quote receipts |
| Cross-sport pinning | planned per-sport manifests and same-sport pin check | not implemented/verified; future manifest SHA binding and per-sport acceptance; never confuse snapshot publication time with source creation |
| Economics | no combined offer in documented replay | independently verified standard combined offer, terms, exact leg contract identities and settled outcomes |
| Privacy | corrected snapshot excludes many pins and account data | private custody and review; no private source rows, account data or paths in research repo |

The source replay evidence object reports DB and catalog hashes, not the raw outbox manifest SHA as an evidence field. This is not a platform defect claim: compute and retain the exact manifest digest separately for future research references, per #132. Do not substitute normalized replay output hashes for pregame source fingerprints.

## New executed synthetic counterexample
One invented game, arbitrary start 2020-01-01 20:00 UTC, two identical 0.60 probabilities with timestamps at 19:00 and 21:00, a missing-time variant and 0.61 perturbation. No real game, model fit, bookmaker prices or outcomes. Used exact normalization algorithm copied from the above main source, not a full repo checkout. Python stdlib; eight checks passed locally. Raw early SHA 0ca2b42e3c6c5a345847b493128fce6008023f8ef29d2faed177ac3df373bc44; late 95f6e2af9fb1966833f63e60c7b54c747d9f233ac4d4ddab7cd34168d12f737c. Early, late and missing-time normalized hashes identical: cc78bf6b7e11f0d2b490abbfb2a13e0ac506fa04e7ccd0424a48e43a63b0fe3b. Changed probability produces af07bbf0000bf69e1c6df0ff15526bd327fc944c6ca658c65e48f16c5985423c. Normalization also masks LF/CRLF changes, while raw hash detects them. This is intentional normalization behavior, not SHA collision or model failure; a reproducibility hash cannot serve as a chronological seal. Exact original bytes and trusted time remain required even if parity passes.

Reproduce (standalone research snippet, no platform edits):
```python
import csv, hashlib, io
from datetime import datetime
def sha(b): return hashlib.sha256(b).hexdigest()
def normalized_csv_sha256(data, drop):
    rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))
    if not rows: return sha(b"")
    keep = [i for i,c in enumerate(rows[0]) if c not in drop]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for r in rows: w.writerow([r[i] for i in keep])
    return sha(buf.getvalue().encode("utf-8"))
start = datetime.fromisoformat('2020-01-01T20:00:00+00:00')
base = b'game,Frozen_UTC,probability\nsynthetic-A,2020-01-01T19:00:00+00:00,0.60\n'
late = base.replace(b'T19:00:00', b'T21:00:00')
changed = late.replace(b'0.60', b'0.61')
missing = b'game,probability\nsynthetic-A,0.60\n'
parse = lambda b: datetime.fromisoformat(next(csv.DictReader(io.StringIO(b.decode())))['Frozen_UTC'])
norm = lambda b: normalized_csv_sha256(b, ('Frozen_UTC',))
checks = [
    parse(base) < start < parse(late),
    sha(base) != sha(late),
    norm(base) == norm(late),
    norm(base) == norm(missing),
    norm(base) != norm(changed),
    normalized_csv_sha256(base, ()) != normalized_csv_sha256(late, ()),
    norm(base) == norm(base.replace(b'\n', b'\r\n')),
    sha(base) != sha(base.replace(b'\n', b'\r\n')),
]
assert all(checks)
print(sum(checks), [norm(x) for x in (base,late,missing,changed)])
```

## E2 public source check
Dec 25 public Bovada standard rules https://www.bovada.lv/help/sports-faq/parlay-betting confirm reduced active legs for push/no action, full refund if all removed, distinct SGP rules. Public https://www.bovada.lv/sports/specials/parlay-booster surfaced promotional and same-game combinations; exclude entirely under standard-distinct-game/nonpromotion scope. No independently verified standard combined quote receipt recovered. Generic payout tables are not observed combination prices. No private account access, placement, data disclosure, or new empirical fit.

## Checkpoint and next priority
E1 partial: specific exchange integration gap documented, eight new synthetic checks passed; external independent timestamp/feature receipts still missing. E2 partial/offer blocked; E3 partial empirical fit blocked; E4 partial economic analysis blocked, bonus blocked; E5 pending nightly close. Formal completion remains 7/16 (43.75%): V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. No change to prior candidate counts (941/939/498, separate 122 paired NCAAFB rows/61 games). Zero additional independently authenticated predictions, offers, outcomes or cash P&L. Prior 81 and 158+9 assertions not recounted; new 8 only. Full repo suite not run. Next: inspect private available corrected/newer snapshot catalog and qualifying original sealed manifest/receipt evidence without modifying the live DB or publishing private bytes; if no access or pregame receipts, document blocker and advance independent provenance work. No repeat of same synthetic test unless regression necessary. Report commit CI pending at writing. No champion, production, tier, sizing, wagering or model promotion changes.
