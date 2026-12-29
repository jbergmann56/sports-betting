# October 27 Day-0 and V15 paired records and sizing evidence

December 29, 2026, 1:52-1:58 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base d96e48d1f47b5a15930bea3de32251daf63aff02. Original evidence reviewed alongside the [Gambling project cleanup and model sources](2026-12-29-nhl-original-training-sources.md) and the [paired V13 study](2026-12-29-nhl-gs-bovada-results.md).

**Recovered and verified ten archived totals comparisons. Zero new enrollments.** The October 27 BetUS example contains 20 comparable side records, with both predictions available only in the merged file. The archive labels the underlying page observation as lacking an independent capture timestamp. The original Day-0 snapshot documents no jointly issued V15 forecast. This source must remain separate from the Bovada archive and the current prospective totals study.

## What the files establish

- The October 26 Day-0 rollout contains the original V13 ZIP, SHA-256 956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91. October 8 OU specification V5 SHA-256 20748ba922247eb9328e1fc78f78db6f90dc59dfde467a5ada6e0c8580a09bef. It lists V13_BPLUS_OVER_OFFENSE_ACCEL, V13_B_OVER_RECENT_GA_SHOCK and V13_LEAN_UNDER_GAP_GF10. The away back-to-back conflict guard in this document cannot establish the October 7 v0.1 early puck-line and late Over definitions or dispatch. The [original composite evidence](2026-12-22-nhl-original-chat-rule-evidence.md) remains incomplete.
- The snapshot reports local recording October 26 at 18:37:27 UTC-05 and file creation at 23:41:48.663009 UTC. The first scheduled start was October 27 at 23:00 UTC. Neither file creation nor an internally recorded page time proves independent observation, quote receipt or the V15 merge time. The V15 input label is generic. The Day-0 archive identifies the page as BetUS. The full original bookmaker API response, per-side book identifiers and independent receipt time are unverified. No substitution for Bovada.
- The [12 verified links](../reproduction/nhl-2026-12-04/oct27_authority_links.csv) connect five Day-0 inputs, four V15 inputs and three merge sources to unique members by SHA-256. They include scorer, training controls, frozen parameters, model binary, history, prior, quotes, schedule and source outputs. Day-0 totals V1 used parameters fitted through 2025. V15 Conditional Count V6 used a 184-row history ending October 25, 2026. Scorers were not executed. No protected native outcomes were opened.
- [Eleven scheduled games](../reproduction/nhl-2026-12-04/oct27_contract_status.csv). Ten games had archived records, four with total 5.5, two with 6 and four with 6.5. Los Angeles at Chicago, 2026020190, has no paired quote and twelve unscored placeholders. The original 120 rows cover 60 side contracts across ML, PL and totals. All 20 original V15 totals rows had blank win probabilities pending current-season features. A separate V15 output and the combined 132-row board supply both models. Matched date, ordered teams, game ID, start, side, total, stored price and win, loss and push probabilities to the separate source records. The comparison file stores unconditional win mass. On whole totals a conditional non-push probability has a different denominator. Verified complementary side probabilities within 1e-10. No evaluation against finals or monetary calculation.
- The [V13 sizing specification](2026-12-06-nhl-adjusted-kelly-method-recovery.md) prohibits a second generic discount. The October 26 authority REV1 explicitly defers Adjusted Kelly pending validation of posterior-aware joint inference. The independent V15 output has seven sides explicitly blocked for missing calibrated posterior estimates, with blank sizing, and 13 sides recorded as no normal wager with zero sizing. All original and merged board rows leave Adjusted Kelly null and record zero authorized stake. Blank, blocked and zero have separate meanings. These are historical status fields only. There is no evidence here of a calibrated posterior generator, an approved solver run, live exposure or actual wagers.

A targeted search of 21 distinct ZIP bodies under NHL-named Downloads archives, including nested ZIPs, found 62 distinct text payloads matching sizing or registry terms. The exact V13 source above was among them. No exact composite or SEGMENT_ROUTER marker surfaced in this bounded text scan. The check covered Python, JSON, text, Markdown, YAML, TOML and JS/MJS. It cannot exclude differently named, encoded or unsupported sources. A targeted Drive filename query found no matching V15, Day-0 Champion, NHL joint portfolio or NHL Kelly archive. The previous V15 solver recovery remains governed by the [December 6 report](2026-12-06-nhl-adjusted-kelly-method-recovery.md).

## Reproducibility and limits

For the bounded search, start with NHL*.zip in Downloads, follow nested ZIPs and deduplicate each archive and matching text by SHA-256. Scan the listed text formats as raw bytes with the following case-insensitive pattern. The sorted unique digests, one per line plus final LF, hash to 58688aac6c15bf0ec246710dbcb76c44db35101080a995ddd1816a687460a9be for the archive set and 72e3479a7f65c75784ff18c6bdcb11e24db540b5ddd9af8814a737c8b47728b7 for matching texts.

```text
adjusted[ _]?kelly|posterior[_ -]?(?:aware|joint|draw|predictive|sampl)|kelly[_ -]?(?:solver|joint|adjust|uncertainty)|nhl_joint_portfolio|no_generic_double_haircut|joint[_ -]?portfolio|PL_EARLY_COMPOSITE|OU_LATE_OVER_CONSENSUS|SEGMENT_ROUTER
```

Benchmark archive NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip SHA-256 c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be. Nested rollout NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip SHA-256 c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91. [Read-only verifier](../reproduction/nhl-2026-12-04/oct27_authority.py) and [three tests](../reproduction/nhl-2026-12-04/test_oct27_authority.py) check hash uniqueness, blocked sizing semantics, source identity and push mass. The October file inspection initially attempted to read a closed archive. Reopening the same archive resolved it. Both reports reproduced.

```python
# From docs/research/reproduction/nhl-2026-12-04
from pathlib import Path
from oct27_authority import audit
for name, body in audit(Path.home()/"Downloads").items():
    assert Path(name).read_text(encoding="utf8") == body
```

LF SHA-256 for links and game status respectively.

```text
c204cd72c39a4a147b0ef55202543497551bf1d4c142e97aac31d009fe1f307c
e354f90dd55979f72d2dc0bfa15311948269c079ede8027e6cc0b3dc5a73049f
```

From the checkout, 129 reproduction tests and 34 scoped research tests passed. No failures. Clustering, significance and holdout scoring do not apply to an archive linkage audit.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

Next seek an independently dated October 27 delivery record for each release and an original approved posterior method. Keep the ten historical comparisons outside prospective enrollment even if delivery evidence surfaces. [Live watch](2026-12-29-nhl-prospective-watch.md). Original v0.1 replay and dependent discovery remain blocked. No promotion, authorization, tier, sizing, P&L or daily application changes.
