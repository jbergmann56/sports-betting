# ESPN BPI fixtures (2026-12-26 slate)

Trimmed from real responses read in the built-in browser at 2026-12-26T05:47:49Z (all eight games `pre`):

- `scoreboard_20261226.json`: `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261226`, keeping only `events[].id/date/name/status.type.state/competitions[0].competitors`.
- `summary_<event>.json`: `.../nba/summary?event=<event>`, keeping only `header` (id, date, state, competitors) and `predictor` (the Matchup Predictor).

Values are as published; nothing is invented. The full responses are about 160 KB and 135 KB; the live pipeline keeps the full bytes.
