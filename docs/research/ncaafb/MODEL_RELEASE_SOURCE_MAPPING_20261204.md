# NCAAFB model release and source mapping audit — 2026-12-04

## Decision

The checked-in artifacts support one authoritative Champion release, one **provisional** Challenger 1 mapping, no identifiable Challenger 2 release, and one identifiable but incompletely imported Shadow V3 recovery release. This resolves the current identity question enough to prevent relabeling or accidental promotion, but it does not complete artifact recovery or validation.

No production model, tier, eligibility rule, sizing rule, daily betsheet, or operational authority changed.

## Scope and method

This was a read-only repository audit across:

- `research/ncaafb-plan-b-20261129` (Plan B authority and current scoring references).
- `ncaafb-r6-recovery` (recovered Shadow V3 source and manifest).
- `legacy_models/ncaafb/authority.json`.
- `legacy_models/ncaafb/score_both.py`.
- `legacy_models/ncaafb/tools/score_all.py`.
- `legacy_models/ncaafb/tools/score_shadow.py`.
- The Shadow V3 freeze manifest and its referenced artifact hashes.

The audit checked model labels, release IDs, scorer references, role/authority statements, artifact hashes, freeze timing, coverage counts, and production flags.

## Release mapping

| Research label | Recovered identity | Evidence | Status |
|---|---|---|---|
| Champion | `NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028` | `authority.json` ModelVersion; `score_both.py` uses the authority version | **Authoritative frozen Champion** |
| Challenger 1 | `FROZEN-CONTINUOUS-v1-20261023` | Explicit `CH` constant in recovery `score_all.py`; explicit ChallengerModel in `score_both.py`; authority describes “former continuous slope posterior” | **Provisional alias; canonical numbered mapping still undocumented** |
| Challenger 2 | No distinct release ID found | Not present as a distinct entry in authority, `score_both.py`, recovery `score_all.py`, or checked-in Plan B authority | **Blocked / unsupported** |
| Shadow V3 | `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119` | Recovery freeze manifest; `FrozenShadow` loads manifest model_id; read-only scorer marks production `NO` | **Research-only identified release; artifact recovery incomplete** |

## Detailed evidence

### Champion

The authority record identifies:

- Release: `NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028`.
- Scope: FBS-v-FBS regular season, Weeks 8+, spread markets.
- Gate: higher-slope team is an underdog and `abs(Z) >= 1.243`.
- Calibration: 45 decisive contracts, 25 wins and 20 losses.
- Moderate group: 31 contracts, probability 0.498788.
- Strong group: 14 contracts, probability 0.584404.
- Status: active user-approved provisional scoring calibration, not independently validated promotion evidence.

This is the only clearly authoritative Champion identity in the checked-in NCAAFB authority record.

### Challenger 1

The numeric mapping is recoverable but not yet canonical:

- `score_both.py` writes `ChallengerModel='FROZEN-CONTINUOUS-v1-20261023'`.
- Recovery `score_all.py` defines `CH='FROZEN-CONTINUOUS-v1-20261023'`.
- `authority.json` calls this the “former continuous slope posterior” but does not state “Challenger 1.”
- The formula is conditional on decisive settlement and is emitted only for the original higher-slope-underdog/`|Z| >= 1.243` domain.

Therefore, the safe current interpretation is:

> Challenger 1 = `FROZEN-CONTINUOUS-v1-20261023` **provisionally**, pending a canonical release alias or authority update.

The formula must not be treated as a comprehensive spread model merely because it can return a numeric value outside its trained/authorized domain.

### Challenger 2

No independent Challenger 2 release is present in the checked-in authority or scorer sources. Champion V2 must not be relabeled as Challenger 2. No Challenger 2 probability comparison or full-population extension is supportable until a release ID, source artifact, role, and chronology are recovered.

### Shadow V3

The recovery branch provides a real model identity:

- Release: `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`.
- Freeze created: 2026-11-19 14:49:08 UTC.
- Training rows: 762.
- Frozen rows: 61.
- All game kickoffs after freeze: true.
- Positive Shadow spread sides: 10.
- Original Challenger qualifiers: 2.
- Champion qualifiers: 0.
- Quote refresh after freeze: false.
- Production model changed: false.
- Real wagers assigned: false.

The read-only `score_shadow.py` adapter:

- Validates the freeze manifest and referenced hashes.
- Emits win/push/loss probabilities when paired quotes and slope features exist.
- Marks every output `production='NO'`.
- Labels output `RESEARCH_ONLY`.
- Does not refresh features or alter production scoring.

The recovery manifest itself is committed, but its referenced frozen parameter file, feature file, and prediction output are not present in Git. Thus the release identity is known, while independent byte-for-byte replay remains blocked.

## Coverage and comparison implications

```mermaid
flowchart TD
    A["Champion V2<br/>authoritative"] --> D["Comparable only when<br/>release + inputs + quote time exist"]
    B["Challenger 1<br/>provisional alias"] --> D
    C["Shadow V3<br/>identified, artifacts incomplete"] --> D
    E["Challenger 2<br/>no release ID"] --> F["Blocked"]
    D --> G["No promotion decision yet"]
```

| Question | Finding | Consequence |
|---|---|---|
| Can Champion V2 be identified? | Yes | Use its exact release ID; preserve frozen authority |
| Can Challenger 1 be identified? | Yes, provisionally | Use the explicit continuous release ID, but do not claim canonical numbered provenance |
| Can Challenger 2 be scored? | No | Do not fabricate or relabel a release |
| Can Shadow V3 be independently replayed from Git alone? | No | Recover the three manifest-referenced artifacts before validation |
| Can the models be compared on identical OOS cohorts now? | Not yet | Quote timing, missing artifacts, and limited overlap remain blockers |
| Can any model be promoted from this audit? | No | This is identity/provenance work, not validation evidence |

## Next actions

1. Recover and hash the missing Shadow V3 parameter, historical-feature, and output files against the freeze manifest.
2. Locate the authoritative document or release alias that maps the user-facing “Challenger 1” label to `FROZEN-CONTINUOUS-v1-20261023`.
3. Search the source archives for any distinct Challenger 2 release ID; if none exists, record Challenger 2 as unavailable rather than inventing one.
4. Build a research-only adapter that emits the probability contract for Champion V2, Challenger 1, and Shadow V3 on the same chronological quote cohort.
5. Score identical events with separate probability and eligibility fields, then report sample size, Brier/log loss, calibration, uncertainty, and segment stability.
6. Keep all outputs exploratory until independent validation and explicit approval are complete.

## Provenance references

- Champion authority blob: `legacy_models/ncaafb/authority.json`, SHA-256 `f64f7b1a71eeeb5f17ce9236b56ad7385996a164`.
- Champion/Challenger scorer blob: `legacy_models/ncaafb/score_both.py`, SHA-256 `03962cb2944505bc5043122d050a9e7909c1529e`.
- Recovery all-market scorer blob: `legacy_models/ncaafb/tools/score_all.py`, SHA-256 `bc1745ff2cdcf643f68b018d50c9ac6e7a128326`.
- Shadow adapter blob: `legacy_models/ncaafb/src/sports_platform/models/ncaafb_shadow.py`, SHA-256 `a7c0b8a06841dc4465c8689e8b071280e434bea5`.
- Shadow freeze manifest blob: `legacy_models/ncaafb/sports/ncaafb/recovered/20261126/NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json`, SHA-256 `4366f88c460aef03e788ddad0f1fd9d42b65d878`.
- Recovery inventory manifest: `legacy_models/ncaafb/r6_recovery_manifest.json`, SHA-256 `6d2793f2e6fcd94d7afb573b63c4eacb6cc9685d`.

**Research state:** exploratory / provenance audit. **Operational state:** unchanged.
