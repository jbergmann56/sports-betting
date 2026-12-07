# NBA outside-forecast source audit — December 3/4, 2026

This is a source-availability audit for the existing NBA Plan A integration. It does not create forecast values, alter model probabilities, or authorize wagers.

## Dunks & Threes

The official public games page was checked at the December 3, 2026 Central-time cutoff (December 4, 2026 UTC):

- [Dunks & Threes NBA games and predictions](https://dunksandthrees.com/games?date=2026-12-04)
- [Philadelphia 76ers at Atlanta Hawks game page](https://dunksandthrees.com/games/22601202)

The page listed the December 4 Philadelphia–Atlanta and San Antonio–Dallas games, but their public `Win Prob.` and `pScore` cells were blank. The game page likewise showed no pregame win probability or projected score and stated that boxscore predictions require a premium subscription. The page did not provide a machine-readable public probability artifact that could be pinned to the manual Bovada quote time.

The page did show probabilities for completed games and a live December 3 game. Those are postgame/live observations and cannot be substituted into the original pregame board. No Dunks & Threes JSON, response body, probability rows, or EV was written to the scorer inputs.

## Hoops

The repository contains only a generic adapter for a user-supplied, provenance-bearing `Hoops` probability file. It does not identify a provider, URL, account, or frozen forecast release. Local project files contain no such capture. A web search returned multiple unrelated products (for example, HoopMetrics, HoopModel, and HoopsMatrix), but none is documented as the project's designated Hoops source. Selecting one would be a new source decision and would risk relabeling an unrelated model as `Hoops`.

Therefore the daily workbook continues to report `Hoops EV` as unavailable. The Forecast Card research note remains a separately named comparison and is not relabeled as Dunks & Threes or Hoops.

## Operational consequence

The outside-forecast milestones remain incomplete. The existing scorer already accepts a future documented JSON capture through `--dunks-probabilities` or `--hoops-probabilities`, checks capture-before-tip timing, validates probabilities, records the source/method, and hashes the input. A real same-time source artifact is the only missing input; no model or coefficient change is needed.

## December 6 source-access follow-up

The official [Dunks & Threes EPM and methodology page](https://dunksandthrees.com/about/epm) confirms that its Game Predictions include predicted score, margin, and home win probability. It says the predictions update more frequently within 30 minutes of tip-off. Its [API page](https://dunksandthrees.com/whats-new) describes these predictions as available through a paid API subscription; the [site terms](https://dunksandthrees.com/terms) describe annual, recurring subscription tiers and limit API access to an active subscriber. The terms allow personal/internal analysis but restrict redistribution and commercial betting decision support without separate written authorization. This repo's current blank public capture therefore is not evidence that D&T has no forecast; it only establishes that the checked public page did not expose values at that capture time.

Practical route: use a D&T-authorized account to capture the displayed game prediction or API response before tip, retaining the original bytes, URL/endpoint, retrieval time, model/date, and a file hash, then pass the documented probability JSON to the existing scorer. The forecast timestamp must remain visible alongside the manually captured Bovada quote time; a later forecast must not be relabeled as contemporaneous with an earlier board. No subscription was purchased, no credentials were present, and no D&T data was scraped or copied into the project. Any API use in a betting-analysis workflow should first be confirmed as permitted for the user's intended use under the current terms.

“Hoops” is still not an identifiable provider. Search results for unrelated products are not a valid source substitution. The existing Forecast Card may be shown under its own source name as a research-only comparator if that existing artifact is supplied, but it cannot close either D&T or Hoops milestone.

### Live recheck, December 6

At `2026-12-06T17:19Z`, the official [Dunks & Threes Dec. 6 games page](https://dunksandthrees.com/games?date=2026-12-06) still showed blank `Win Prob.` and `pScore` cells for all seven games. A direct raw-page request at `17:22Z` returned HTTP 403; the accessible page view does not provide a raw response file/hash, so no forecast artifact was created. This remains an access/timing issue, not evidence that a forecast is absent from an authorized API.

An external search identified [HoopModel](https://www.hoopmodel.com/) as a possible name match, not as the project's confirmed `Hoops` provider. Its [About](https://www.hoopmodel.com/about/) and [Track record](https://www.hoopmodel.com/accuracy/) pages say it runs three game models and logs forecasts before tip, then grades and publishes them. However, a direct page capture at `2026-12-06T17:22:04Z` (HTTP `Last-Modified: 2026-12-06T04:15:15Z`, 21,275 bytes, SHA-256 `e5a8f1450842ac2ddd026285ac1f9d88596823c51a13b142e4922cb78604bd9b`) contained forecasts through Dec. 5 only, with no Dec. 6 rows and no exact per-forecast timestamp. The page capture is retained locally under ignored `outputs/`, not committed as a model or forecast artifact. It cannot supply today's point-in-time `Hoops` probabilities or an exact `forecast_as_of_utc`, and it is not relabeled as `Hoops` without confirmation.

For a future live comparison, HoopModel would need an explicit source designation plus a pre-tip capture that preserves the actual visible probabilities and retrieval time. Until then it is only a candidate to investigate, not a closed Plan A source milestone.


## Public alternative captured before the December 6 board

To find a usable route without pretending another publisher is Dunks & Threes or “Hoops,” the public [Forecast Card NBA page for December 6](https://theforecastcard.com/nba/2026-12-06) was fetched directly. The raw HTML and response headers are retained locally under ignored `outputs/nba-source-audit-20261206/`:

- Request/response time: `2026-12-06T17:39:14Z` (the HTTP `Date` header also reports `17:39:14 GMT`).
- HTTP status: `200`; page size: 472.4 KiB; SHA-256: `237e58e19159ee5b66528cf71fe5077f8d10513ac0c7d905b7758cfb299080f2`.
- The page contains per-game update time `2026-12-06T15:07:38.862380Z`, before the manual board's `2026-12-06T16:56:52Z` quote cutoff.
- It publishes a win probability for each team, plus projected scores and totals, for all seven games. Its [NBA methodology](https://theforecastcard.com/about) describes team-rating forecasts adjusted for player availability and back-to-backs and says the NBA model runs three times daily. The site labels these as statistical predictions, not betting advice.

This creates a genuine, time-stamped **separate-source research path** for moneyline probability comparisons on the December 6 board. It does not certify the source's calibration for Bovada prices, and projected point totals are not distributions: spread-cover and total-over probabilities remain unavailable. The Forecast Card stays under its own name; it does not fill the Dunks & Threes or Hoops fields and does not close either source-specific milestone. No forecast probabilities or EV were added to the certified workbook from this capture. A separate 14-row moneyline-only research CSV was generated from the source probabilities and the user-entered Dec. 6 quote board (`outputs/nba-source-audit-20261206/forecastcard-dec06-ml-comparison.csv`, SHA-256 `ecc5fd12cec68a4b3ab9dcf59ad589516ce9842f11f09dc3aca70ac2ef89cec9`). Five rows are positive under the shared EV formula; these are not certified workbook signals because the user-entered prices have no raw bookmaker response/quote IDs and the outside model is not calibration-certified.

The Forecast Card's December 6 page and exact model update time provide an example artifact for a future documented input to the existing probability comparison interface. The user can choose to use this named public alternative for research comparisons while D&T/Hoops source acquisition remains open. No code, model authority, or Plan A scope was changed in this source audit.

### Expanded source search and next-day Dunks & Threes check — December 6

At `2026-12-06T22:33:52Z`, the official [Dunks & Threes December 7 games page](https://dunksandthrees.com/games?date=2026-12-07) was opened again. It listed four upcoming games, but every upcoming `Win Prob.`, `pScore`, and `Updated` field was blank. A web-search snippet associated with a long-window version of this page included a 77%/119/125 Miami line; the directly opened page shows that same line belongs to the completed December 3 Washington–Miami game, so it was discarded as a stale/mixed-date snippet. No forecast row, input file, or EV was created from it.

The current [Dunks & Threes terms](https://dunksandthrees.com/terms) restrict copying and redistribution of site content and prohibit automated reproduction of subscriber-only content. The workable D&T route remains a user-authorized pre-tip capture through the account/API access available to the user, preserving the actual capture time and source response. The public page checked here does not provide a usable forecast artifact. No credentials or subscription were available to this runtime.

The connected-source search was expanded beyond the repository: accessible ChatGPT Gambling project history (including the older NBA model and bet-sheet conversations), the ChatGPT Sports-Betting project's `Gambling P&L` attachment, and the Google Drive `Gambling`/`Data` folders were checked. The older NBA conversations discuss Dunks & Threes but do not identify a `Hoops` provider. The latest P&L attachment remains `bovada_transactions_2026-11-24_to_2026-12-01.json`, already hash-matched and imported; the Drive transaction-history pages are older. No newer account export, named Hoops source, or Hoops forecast capture was found.

The public [HoopModel page](https://www.hoopmodel.com/) remains only a candidate: its accessible page showed December 4 predictions, with no December 7 forecast or exact per-forecast timestamp. It is not relabeled as `Hoops`. The previously captured Forecast Card December 6 artifact remains a separate, time-stamped, moneyline-only research option; it does not close either D&T/Hoops source milestone. Plan A remains 24/33, with no source values or milestone completion inferred from search results.

### Dunks & Threes API access route verified — December 6

The official [subscription page](https://dunksandthrees.com/subscribe), checked December 6, lists **Basic at $24.95/year** and includes Game Win Probabilities, Boxscore Predictions, and REST API Access. The official [What's New page](https://dunksandthrees.com/whats-new) says the public API v2 has a game-predictions endpoint; the [methodology](https://dunksandthrees.com/about/epm) describes its output as predicted score, margin, and home win probability, with more frequent updates within 30 minutes of tip-off. This corrects the earlier working assumption that Premium was required for game predictions/API access: the published Basic tier appears sufficient for this data route.

The [API terms](https://dunksandthrees.com/terms) require an active subscription, restrict API use to personal/internal use, prohibit redistribution, limit bulk extraction to reasonable use and rate limits, and require a separate written agreement for commercial use beyond internal research; they specifically restrict commercial betting decision systems absent that agreement. This project is described as historical research and recordkeeping, not an automated wagering system, but any use must stay within the account's applicable terms. No purchase or API request was made. No D&T credential was found in repository files or this runtime's environment, so a time-stamped forecast could not yet be captured. When authorized access is available, the existing `--dunks-probabilities` input is the route; archive the actual API response and its source URL, retrieval time, game identity, forecast update/as-of time, and hash, and retain only the source fields the scorer supports.

This is a concrete, lower-cost access route, not completion of the D&T milestone: no forecast values were retrieved, and the public upcoming-game page remains blank. The Hoops provider remains unidentified. Plan A stays at 24/33; no score, EV, or source label changed.

### Existing-browser access check — December 6

At `2026-12-06T23:53:41Z`, the official [Dunks & Threes December 7 games page](https://dunksandthrees.com/games?date=2026-12-07) was opened in a new Chrome tab. The page header offered `LOGIN`, so this browser had no active D&T session. Its four listed games (Miami–Indiana, Charlotte–Toronto, Golden State–New Orleans, Brooklyn–Chicago) showed blank public `Win Prob.`, `pScore`, and `Score` cells for both teams; each row displayed `Updated: Dec 6, 2026 5:37 PM`. No login was attempted, no credentials were used, and no forecast values were copied into the scorer. The browser's accessible page text is not a raw HTTP/API capture, so no response hash is claimed. This independently confirms that the existing browser profile does not remove the access gate. The Basic/API route remains the concrete option if the user has authorized access; without an active account/key, the D&T forecast gate remains open.


### Expanded source search and capture — December 6 (retrieved Dec. 7 UTC)

The local Gambling project contains the dedicated NBA-Plan-A-Dec01 artifacts and the settings export GAMBLING_PROJECT_SETTINGS_EXPORT_20261128.zip. The latter (SHA-256 9ced52e82c115d172e2542118c77a08167e84ac3a9850249cd9f7621f55b5138) names NBA's external baseline as Dunks & Threes EPM and has no Hoops provider entry. Its project setting says to mark the D&T comparison unavailable when the forecast or required market probability is missing; score projections alone do not establish betting EV. Searches of project text, local files, connected Drive, and Gmail found no named Hoops forecast source or newer Bovada export than the existing November 24–December 1 account file.

A public alternative candidate, [The Hoop Ledger](https://thehoopledger.com/forecasts/), explicitly preserves forecasts made before tip and grades the last saved pre-tip forecast. Its [About page](https://thehoopledger.com/about/) identifies its outputs as projected score and home-team win probability. A raw Dec. 5 Memphis–Portland detail capture records 57% Memphis and a forecast time of 9:47 p.m. ET before tip. The Dec. 6 Milwaukee–Utah detail page says no forecast is stored. The source does not supply spread or total probabilities, and the Gambling settings do not identify it as D&T or Hoops. Captures, retrieval times and hashes are in ignored outputs/nba-source-audit-20261207/ and summarized in docs/reconciliation/2026-12-06-extended-source-audit.md. Nothing from this candidate was imported or relabeled.

The public Dunks & Threes Dec. 7 page was directly captured at 2026-12-07T01:06:58.870387Z (HTTP 200, 102,617 bytes, SHA-256 ee68bf60fd262736008c1aeb2bb5d1127c0292ddbd423cf6d21b98e114ff661b). It showed LOGIN and locked public forecast cells for upcoming games. The existing results collector captured the Dec. 6 ESPN scoreboard at 2026-12-07T01:00:20.820172Z (seven events, two finals already recorded, zero new finals, zero conflicts; response SHA-256 1200abc9fd6c537e66eb49cb1f188c0ef3ddc00f9e14c5d3a55c422a4b050406). Five Dec. 6 games were still in progress or scheduled, so no partial history/modeldata version was published. Plan A remains 24/33; no frozen score, model authorization, EV, tier, or actual cash P&L changed.
\n
