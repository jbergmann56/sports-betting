# NFL Phase O — second Bovada Week 12 observation & comparable EV movements

**Observation time:** 2026-11-24 12:05:49 Central (18:05:49 UTC); compare previous public-page observation 08:04:25 Central. The sportsbook's per-market `last_updated` is not available, and the browsing layer may serve cached data. Thus the observations should **not** be advertised as independently verified live or actionable Bovada prices.

**Source:** https://www.bovada.lv/sports/football/nfl (Bovada official NFL public listing).

## Model scope and result

- 16 Week 12 games, 96 distinct full-game contracts; 192 champion/slope challenger research model rows.
- Both models scored **all** spreads, moneylines and totals, including unqualified and unassigned original tiers. Original authoritative model remains frozen. nfelo optional.
- Same Bovada bookmaker, same game/market/side and byte-identical model forecast signatures across observations for each corresponding model/contract.
- **8 changed contract prices/handicaps** versus the morning capture: 4 handicap movements, 4 price-only movements. 88 unchanged.
- Only three matchups changed:
  - NO @ CIN: Bengals spread −10 to −9.5 (both sides repriced); Saints ML +460 to +450, Bengals −625 to −600.
  - NYJ @ MIA: Jets ML −200 to −195; Dolphins +170 to +167.
  - SEA @ SF: total 46 to 45, Over −112 to −115 and Under −108 to −105.
- **Positive research EV: 52 of 192 model valuations (25 champion, 27 challenger)**, previously 54.
- **New positive-EV crossings: 0. Lost positive-EV crossings: 2**, both on SEA @ SF Under. Champion from +2.1269% on Under 46 to −1.9301% on Under 45, slope from +1.9832% to −2.0763%.
- At the new handicap, both models recalculate win/push/loss probabilities; no probability was transplanted from the old line.

## Excel structure

The 15-tab workbook includes a dashboard, all 192 research valuations, positive research EV, changed lines, EV crossings, separate champion/challenger markets, all spreads/moneylines/totals, Week 11 paper settlements, P&L by segment, quote movement audit and prior-score comparison. Every betting tab has **Bet Line, Model Name, Segment, Total Profit/Loss, Profit/Loss per Bet** together in columns C–G. Total and per-bet P&L are historical **Week 11 hypothetical** model/market/EV-sign segment results, not actual wagers. Segment totals repeat across rows and **must not be summed down the bet sheet**. Actual wager P&L remains blank.

EV and full Kelly are formula-driven using exact offered odds and modeled probabilities; model forecast and historical settlement records are preserved. Adjusted Kelly remains blank. All current model entries are **research only and not production-authorized**.

## Next step

Obtain a direct authenticated sportsbook `last_update` timestamp and independent event status where available, run the same snapshot comparison at a later time, and continue settlement/P&L tracking as games conclude. No further EPA feature development is necessary for the operational bet-sheet workflow.
