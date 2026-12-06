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
