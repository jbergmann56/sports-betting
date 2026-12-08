# All-sports betsheet attribution and $1 exploratory cohort — research decision

**Status:** RESEARCH / INCOMPLETE ATTRIBUTION. **No production authorization or model release change.**
**Source account cutoff:** December 1, 2026 authoritative Bovada settlement review (private, not committed).
**Models:** Preserve original champion/challenger/research releases and frozen price scores.
**Implementation owner:** account reconciliation / performance pipeline; development needs separately reviewed PR and tests.

## User-approved performance rules

1. Current-season **actual settled net cash P&L** is the primary performance authority, segmented by sport, model release, tier, market, and direction (Home/Away or Over/Under). An eligible segment has at least 30 distinct decisive settled actual tickets and positive season-to-date net cash P&L. Voids/pushes do not count as decisive; model release attribution cannot be inferred from profit. Do not double-count multiple scores or tickets for the same wager.
2. Source attribution ranks **exact timestamped original pre-bet contract/price/score**, original model-family evidence, archived-before-placement exact contract/price with quote-time limitation, selection-and-line-only matches, explicit retrospective current-model fallback, unresolved. Current-model fallback is never labeled an original pre-bet forecast.
3. A $1 stake indicates an **exploratory candidate**; it does not by itself prove the selection was copied from a betsheet. Preserve a nullable `betsheet_origin_verified` flag.
4. Preserve positive-EV `Pass`, `Lean`, and unsupported/unauthorized records. A displayed positive EV is not an authorized recommendation; never silently promote a research model.
5. Evaluate actual P&L, flat-$1 returns, model-implied expected P&L, and external baselines on identical contracts, then separate the user's recent $150 / 1/10 Kelly period from the subsequent $500 / adjusted-or-half Kelly period.

## Recovered private sources (references only; DO NOT commit account data)

- `BOVADA_WEEKLY_PNL_REVIEW_2026-12-01.xlsx`: authoritative reconciliation, 1,234 resolved/void records, including new-period `New Wagers` sheet.
- `bovada_transactions_2026-11-24_to_2026-12-01.json`: transaction IDs and timestamped placement source.
- NHL dated sheets `NHL_BETSHEET_2026-11-25_PM_V11.xlsx`, `NHL_BETSHEET_2026-11-28_BOVADA_PASTED_WITH_GRAND_SALAMI.xlsx`, `NHL_BETSHEET_2026-11-29.xlsx`, `NHL_BETSHEET_2026-11-30.xlsx`, `NHL_BETSHEET_2026-11-30_REFRESH.xlsx`.
- NCAA basketball dated sheets `NCAABB_BETSHEET_20261128.xlsx`, `NCAABB_BETSHEET_20261128_FINAL_RESEARCH.xlsx`, `NCAABB_BETSHEET_20261129_FINAL_RESEARCH.xlsx`, `NCAABB_BETSHEET_20261129_UPDATED_LINES.xlsx`.
- NBA dated `NBA_BETSHEET_2026-11-28_1236CT_PROVISIONAL.xlsx` and `NBA_BETSHEET_2026-11-28_USER_LINES_PROVISIONAL.xlsx`.

## Verified research findings (redacted from public Git)

- The new-period ledger contains **37 exactly-$1 settled ticket candidates**. Their actual net cash total is negative in the private workbook. NCAA basketball home spread and home moneyline exploration are noteworthy loss centers.
- **Two NBA Over $1 winners on November 28** match exact side, line, American odds and a betsheet saved before placement. Both show positive internal EV but have **tier Pass** and provisional scores; they are exploratory positive-EV display observations, NOT production-approved wins. External Dunks & Threes values were unavailable in those snapshots.
- The **November 28 NCAA basketball positive-EV display** supplies 10 selection-level Home spread matches among 11 tickets. Only one received an independently corroborated exact-price score. Original quote-time uncertainty applies.
- November 29 NCAA basketball archived research: two $1 spread contracts matched exact line and odds, originally V4 Lean with marginal positive EV, V5 Pass. Research-only, quote timestamps not independently certified.
- For NHL Week 8 positive Over: **27** rigorously matched exact contract/price tickets across Nov 25/28/29/30, with negative actual stake-weighted ROI. Prior broader 28-ticket tally incorrectly included a quote-price mismatch; the narrower cohort supersedes it. Same-game multiple tickets are correlated; model scores do not alone prove the user's reason for placing them.
- The NHL November 27 dedicated archived scoring sheet was not found during this evidence pass. **Do not impute** later model scores to earlier wagers.

## Required implementation fixture & acceptance gates

1. One row per distinct settled sportsbook wager with unique wager_id, placement_at_utc, sportsbook account source, settlement, stake, cash P&L, sport, physical game id, exact market/side/line/price, outcome, and exploratory-stake candidate.
2. One-to-many read-only `wager_signal_matches` table with **model release ID, betsheet snapshot id, quote timestamp (nullable), score timestamp, first archived timestamp, EV, tier, status, role, provenance quality, and match type**. The actual ticket P&L is reported once even when multiple models score it.
3. For model-attributed performance, split exact-original, family-only, archived-before-bet with quote timing unverified, retrospective current model, and unresolved. Never equate `matches archived score` to `production authorized`.
4. Include 30-bet directional authority with **current-season settled cash P&L first**; trend windows, actual/flat P&L, baseline EV and historical calibration separately. Push refunds must use Bovada's ties-refund rule.
5. Save exception reports: unmatched tickets, score after placement, price mismatch, line mismatch, model disagreement, no bookmaker quote time, old/paper-only baseline, duplicate/void/push, same-game correlated stakes.
6. Golden regression fixtures must include: two NBA $1 positive-EV **Pass** totals, NCAA basketball V4 Lean vs V5 Pass with small EV, post-placement-only scored selection, and NHL Week 8 score quoted at a different price.
7. Preserve private bankroll and account exports outside public Git. Do not commit private wager IDs, account balances, transaction JSON, or wager-level P&L.
8. Run applicable unit tests and point-in-time replay on developer machine before any merge; **this research-only decision has not run code tests**.

**Decision:** Continue original attribution and current-model fallback classification. No model promotion/revocation, eligibility change, or Kelly policy modification from this incomplete research reconciliation alone.
