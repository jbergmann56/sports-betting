# S20 — Frozen replay and full-suite verification

## Verification

The verified worktree passed the targeted NCAAFB renderer, interactive display,
workbook, and SP+ suite:

```
python -m unittest tests.test_ncaafb_daily tests.test_chat_display tests.test_ncaafb_workbook tests.test_ncaafb_r13_spplus_descriptive -q
Ran 42 tests
OK
```

The archived NCAAFB `NCAAFB_20261102` golden replay also passed with
`--require-execution`. All eight expected outputs matched their archived
rows and columns. Maximum absolute numeric differences ranged from 0 to
2.08e-14; no columns differed. Runtime was Python 3.12.14 with NumPy 2.5.5,
pandas 3.1.1, and SciPy 1.18.1.

Full test discovery ran 215 tests with zero failures and zero errors. One
unrelated skip remains: `test_replay_NCAABB_V4_20261101`, whose external
historical inputs are unavailable in this environment. The strict zero-skip
command therefore exits nonzero. This is not an NCAAFB skip. The compatibility
runtime is Python 3.12.14, not the separately pinned Python 3.13.18 model
environment.

## Scorecard status

This verification reruns the archived fixture; it does not score the Dec. 5
manual board. No model values, tiers, authorization, or historical results
were changed. Formal progress is now reconciled to the original 52-task A–F list: 22/52 (42.3%). The additional completed tasks are C6 (supported retrospective SP+ moneyline EV comparisons), D9 (reconcile the current NCAAFB cash cohort to the accounts export), F5 (NHL-style interactive table), and F7 (Excel/CSV/JSON parity). Counts: A 3/11, B 3/7, C 6/10, D 3/9, E 1/6, F 6/9. These are previously implemented and verified tasks; no model or score values changed in this roll-up.

The current Dec. 5 projection retains its previously documented boundaries:
10/50 existing internal EV and Full Kelly values; 10/50 retrospective SP+ ML
EV values, explicitly unverified for quote timing; 0/50 certified SP+ EV,
Adjusted Kelly, and verified cash attribution by score row. No adjusted
calibration or historical score-row join was inferred.

The Dec. 5 fresh runner remains blocked by the missing nominal Week 14
schedule. The draft PR remains unmerged and no model was promoted.
