# Default in-chat betsheet for all sports

The owner's final Create NHL Betsheet decision on December 19, 2026 supersedes prior chat layouts across sports. Use this for every new board, pasted slate, refresh and restatement in this project, unless the user specifies a different view. Give each sport its own table. Keep sport-specific scoring, market eligibility, evidence gates, exports and authorization unchanged.

## Eight visible columns

1. **Matchup · CT** freezes at the left. Show Away @ Home with Central date and time underneath.
2. **Bet** combines selection, line, market and signed American odds.
3. **Model / Tier** combines the model and original tier. Preserve the exact release ID and tier in details.
4. **Model EV** uses the verified model value and preserves its basis.
5. **External EV** uses the named sport benchmark (NFL nfelo, NHL PuckCast, NBA Forecast Card for pregame moneylines (Dunks & Threes retained separately for retrospective analysis), NCAABB T-Rank, NCAAFB approved comparison when available). Only use comparable sourced values.
6. **Full Kelly** includes Adjusted Kelly beneath it with any diagnostic label.
7. **4W Bets/P&L** combines verified ticket count and net dollars for the latest four available reconciled weeks, advancing with each new reconciled week.
8. **YTD Bets/P&L** combines verified ticket count and net dollars from the [tracked start](tracked-cash.md) through the same evidence cutoff. For 2026 label tracked YTD and state the verified start. September 19 is the earliest allowed Central date. Verified coverage currently begins September 20. Later years begin January 1.

Use one row per original signal, positive model EV and all eligible model roles by default. Sort by UTC start and present Central time. Keep modest horizontal scrolling. Include Role and Status as filters along with model, tier, market and applicable signal, movement and bet status filters. Allow all rows, reset and sorting by start, EV, Kelly and cash. Expand the matchup for prior line, odds, EV, movement, scoring notes, model ID, basis and permissions. Keep weekly columns and P&L per bet out of the eight visible columns. NFL places the verified original segment count and P&L per bet in expanded details. Set showRole to true for an additional role and status line in the model cell.

Use settled, reconciled original pre-bet links by release, market and segment. Deduplicate tickets within a cohort. Never sum overlapping cohorts or substitute account-wide, retrospective or simulated returns. Show — for unsupported periods or unavailable data. State coverage and preserve raw sources and original ledgers.

## Delivery and checks

Populate a private copy of [the shared template](all-sports-inline.html) from verified exports. Use a stable, unique root ID and matching selectors per table. Save filters and sort order under `privateContent.inlineBoards[root.id]`. Preserve other widget data. Ignore legacy unscoped filters and updates with missing or unchanged settings for this board so expanded rows stay open. Reset only the selected board. Replace __PAYLOAD__ with compact JSON, escaping less-than characters. Include title, subtitle, benchmark, note and rows. Supply utc, time, game, contract, bet, market, odds, model, tier, ev, external, full, adjusted, diagnostic, role, status, signal, movement, betStatus, four, year and details. Use fractional rates, numeric American odds, a list of text lines for details and either null or a bets and pnl object for each cash window. Keep private boards outside Git.

Check chronological order, eight headers, values, distinct contracts, role and status filters, row expansion, cash coverage and reset against the ledger. Deliver directly in chat with full exports available separately. Where interactive display is unavailable, disclose the limitation and show the same eight columns in chat.

Optional NFL fields are edge (a short model EV annotation) and history (summary strings, optional closing text in close, and chronological ticks with trailing source identifiers). Build the detail panel on first expansion. Other sports can omit both fields.

For combined NCAAFB boards, the optional `consensusLabel` adds the three-model
moneyline consensus choice to View. Only rows marked `consensus: true` by
the verified export and having positive model EV qualify. Keep Positive EV
as the default. A dedicated consensus board already contains the subset.
