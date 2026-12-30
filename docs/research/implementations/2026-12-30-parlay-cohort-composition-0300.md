# Parlay research — 2026-12-30 03:00 CT
Night beginning Dec29; opening plan 0c801e3d048c63e1b9d66de408eb12ade5bf6f5c unchanged. Entry PR95 open draft, head 4760ca14036fc8ad306e9a51aaedbebbbb37d4d7, 112 commits/114 files; PR31 closed unmerged. Both entry workflows completed successfully; not consolidated certification. Read 0200 checkpoint, plan, scope, Dec27 0400, Dec28 2300, Dec30 0100 reports. Direct git ls-remote failed DNS resolution; local checkout unavailable. GitHub search "parlay certification" returned zero. No new consolidated receipt. Phase7 private parent directory and later Dec27 review inspected; latter still lists zero visible files.

## E1 — exact row-level reconstruction and composition diagnostic
Hypothesis: differences in forecast confidence and calibration changes across strict versus provisional samples may help explain opposite score deltas; exploratory only, not causal. Recovered seven original private files (lock.json, forward.csv, review.json, grades.csv, games.csv, phase7_supplement.csv, manifest.csv). Verified raw-byte hash chain: forward matches lock, lock matches review, games and grades match review hashes, supplement matches adjudication manifest. No private locators, account data, prices or quote IDs published. Baseline NCAAFB_JOINT_ANALOG_P6_20261219_V1 (raw), challenger NCAAFB_P7_JOINT_TILT_20261219_V1 (cal). Declared cutoff Dec15 22:18:26Z, quote Dec20 03:41:49Z, seal Dec20 04:48:29Z; stored chronology verified; independent feature availability and quote executability remain unverified.

Strict 10 games (Dec21–24 CT), provisional 10 games (Dec26,28,29 CT); 60 sides per population, 20 per market, 10 independent physical events per market at most. Exclude supplemental-only one, 13 unresolved including quarantine. Provisional fixture reuses previously committed public scores only, no new admissions. Match exact frozen matchup, verify pending state and disjointness from supplement, settle on frozen lines. No refit. Eight grouped assertions passed in Python: hash chain, unique frozen inventory (204/34), strict/supplement archived rows equal frozen, strict subset of supplement, provisional 60/10 and disjoint, prior pending, chronological order, probability domains. Not permanent regression cases.

Exact equal-side half-scaled categorical Brier and natural log loss:
| cohort | market | P6 BS | P7 BS | P6 LL | P7 LL |
|---|---|---:|---:|---:|---:|
| strict | ML | .240552098 | .241448566 | .675028246 | .677629184 |
| strict | Spread | .335505252 | .340201096 | .918730474 | .932687299 |
| strict | Total | .225230585 | .231581047 | .650987662 | .664337190 |
| provisional | ML | .184814916 | .181428773 | .550108398 | .541621559 |
| provisional | Spread | .252916836 | .252418706 | .715088425 | .714557599 |
| provisional | Total | .261255305 | .259116294 | .729970031 | .724437745 |

Reproduces prior rounded aggregate means to within 0.000001; exact strict results also reproduce previous reported deltas. This is row-level re-scoring, not new outcomes. One representative side (Away or Over) per game/market used for composition; confidence = max of three P6 W/P/L probabilities (not necessarily win), shift = half L1 distance between P6/P7 vectors. Count improvement via strictly negative per-representative Brier delta.
| cohort | market | mean confidence | mean shift | improved games | confidence >= .65 n |
|---|---|---:|---:|---:|---:|
| strict | ML | .580787 | .006942 | 7/10 | 3 |
| strict | Spread | .596567 | .006124 | 5/10 | 3 |
| strict | Total | .556616 | .023754 | 4/10 | 0 |
| provisional | ML | .604454 | .007272 | 7/10 | 1 |
| provisional | Spread | .575117 | .006365 | 7/10 | 1 |
| provisional | Total | .585220 | .023938 | 5/10 | 2 |

Post-hoc confidence cutoff .65 for diagnosis only, not a validated segment:
| cohort | market | below .65 n / mean delta | >= .65 n / mean delta |
|---|---|---|---|
| strict | ML | 7 / -.000282782 | 3 / +.003648052 |
| strict | Spread | 7 / -.000581225 | 3 / +.017009006 |
| strict | Total | 10 / +.006350462 | 0 / NA |
| provisional | ML | 9 / -.003427955 | 1 / -.003009832 |
| provisional | Spread | 9 / +.000418214 | 1 / -.008745230 |
| provisional | Total | 8 / +.005636190 | 2 / -.033239817 |

Strict ML improves 7/10 games despite worse mean; large losses dominate. Provisional spread improvement depends on one higher-confidence event; provisional total improvement depends on two. No claim that confidence explains causal difference: dates and evidence class confounded, small cells, cutoff exploratory, no interval or model changes. Average probability shift is similar across classes within each market; totals shifts roughly 2.4 percentage points in both classes. No joint calibration, economic risk or cash P&L.

Reproduction: read raw CSV using utf-8-sig DictReader; hash chain as described above; require 204 unique quote_id and 34 espn_id, 60 strict and 66 inclusive supplement rows with all frozen columns identical to corresponding quote, strict set subset of supplement. For provisional fixture use public scores in Dec27 0400, Dec28 2300, Dec30 0100 reports, exact matchup names from sealed CSV. Settle ML by signed away-home difference; spread add frozen signed line; totals signed combined score minus frozen line. W/P/L target by sign. For each class and market average half squared error over all 20 sides and negative log realized probability; then select side Away or Over (10 rows) and compute max(raw W/P/L), half sum absolute raw-cal differences, and per-row Brier difference. Partition at .65, report counts and unweighted means (NA if empty). All calculations executed with assertions enabled, exit zero. No new permanent test inventory.

## E2 — public source refresh
Primary/static booster pages and dated Dec29 page checked. Four Dec29 soccer selections match; dated 18:00 ET Monday versus static 01:00 ET Tuesday; one original-price mismatch and four boosted-price mismatches persist. Primary now includes Dec30 soccer promotions and older Dec29 groups. Four visible late-NBA selection identities common to primary/static pages agree in advertised prices, but reference times differ (12:15 ET vs 04:00 ET). All are promotional; listings and help articles are not independently executable combined receipts. https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports/specials/parlay-booster/tuesday-december-29th-202612292300 ; https://www.bovada.lv/help/sports-faq/parlay-betting . No new qualifying standard offers, no hypothetical prices treated as observed.

## Carry-forward
95 candidate games, 204 frozen sides, 34 Phase7 games: 10 strict/1 supplemental/10 provisional/13 unresolved (one quarantined). Zero qualified parlay observations/standard combined offers. 30/30 previously verified regression source fingerprints, 41/260 last consolidated core execution, 287 permanent historical inventory unchanged. Formal 7/16 complete: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. E1 advanced exact row-level reconciliation and composition; E2 partial; E3 pending; E4 blocked; E5.1 blocked; E5.3 pending. Next priority seek independently sealed outcome/feature receipts, and independent full regression receipt; do not repeat this diagnostic or use post-hoc confidence splits for operational decisions. No production, roles, scoring, workflows, sizing, wagers or private data changed/published.
