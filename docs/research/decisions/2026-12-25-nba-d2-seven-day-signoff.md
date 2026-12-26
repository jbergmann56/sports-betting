# NBA D2 · Seven-day operational sign-off

December 25, 2026 CT · **Signed off by Berg** (chat, 22:51 CT) · Operational certification, not a model decision.

## Decision

The NBA scheduled betsheet is certified operational. The certification check
(`data\logs\nba-certification.log`, report `data\reports\nba-certification\20261225T070911530603.html`) recorded
seven consecutive clean daily runs, each with capture OK, exit 0, archive `INTACT` and replay `REPRODUCED`:

| Date | Run | Rows | Runtime |
|---|---|---|---|
| 12/19 | `20261219T130321Z` | 48 | `af996cc` |
| 12/20 | `20261220T130321Z` | 120 | `af996cc` |
| 12/21 | `20261221T130322Z` | 120 | `af996cc` |
| 12/22 | `20261222T130317Z` | 36 | `af996cc` |
| 12/23 | `20261223T130355Z` | 240 | `af996cc` |
| 12/24 | `20261224T130350Z` | 60 | `main` `3423ac2` |
| 12/25 | `20261225T130444Z` | 60 | `main` `438ce49` |

No frozen model, coefficient, tier, threshold, registry role, release permission or sizing rule changed. R4 remains
champion, R3 challenger (not wager-authorized), V3 research.

## Changes during the window

Runtime moved to `main` (#149, D1). Cash attribution and display fixes, each verified on real data:
#141 (linker /6 and slate sweep), #146 (YTD from 9/19), #147 (D&T reasons), #156 and #169 (morning relink),
#178 (one research row per contract; on the PC with the next deploy). On 12/25, link run 8 reproduced every verified
12/22 cohort figure (for example R4 ML B+ 4W 2 / +$36.00, R4 Spread B 7 / −$3.36).

## Known limits accepted at sign-off

- D&T EV is unavailable without a subscription.
- Line-moved bets (10 tickets, about −$15, 12/8–12/22) are not attributed.
- ChatGPT's own NBA audit text has not been received.
- The timetable ends Apr 11; postseason scoring is undecided.

## Next

The NBA per-sport exchange snapshot (`docs/model-data/exchange.md`, "Planned: independent per-sport snapshots") follows
NFL's, after NFL certification.
