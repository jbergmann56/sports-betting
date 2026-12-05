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
