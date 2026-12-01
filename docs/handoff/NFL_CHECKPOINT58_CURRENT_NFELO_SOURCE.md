# Checkpoint 58 — genuine current nfelo source evidence (2026-11-30)

Verified upstream repository: https://github.com/greerreNFL/nfelo
Upstream source commit: becddadfd09cfc0368b6a2b29fcb97e2bd5d8995
Commit author/committer time: 2026-11-30T02:42:55Z
Commit message: Automated Update
Source file: output_data/historic_projected_spreads.csv
Source raw URL: https://raw.githubusercontent.com/greerreNFL/nfelo/becddadfd09cfc0368b6a2b29fcb97e2bd5d8995/output_data/historic_projected_spreads.csv
Source version: nfelo 4.4.0

Exact current 2026 Week 12 row:
2026_12_CAR_TB,4.4.0,2026,12,CAR,TB,-3.0,-1.5,0.5652,-1.5,0.3803,0.0,0.6197,0.1832,0.6197,0.0,0.3803,-0.2741,0.1832

Columns:
game_id,nfelo_version,season,week,away_team,home_team,home_line_open,home_closing_line_rounded_nfelo,home_probability_nfelo,home_line_pre_regression,away_loss_prob,away_push_prob,away_cover_prob,away_ev,home_loss_prob,home_push_prob,home_cover_prob,home_ev,sort

This is a genuine upstream current forecast record and the source commit is pinned. The commit timestamp is the observable repository publication time, not independently authenticated internal model-generation time. The CSV does not provide game kickoff timestamp or explicit quote-receipt timestamp. Do not claim the quote was observed or authenticated. The existing provisional comparison pathway requires kickoff and quote fields; therefore this forecast is verified as an upstream row, but not yet admitted to a quote-level EV comparison. Do not infer the start_utc from the page's displayed time placeholder.

The upstream row indicates projected home line -1.5, home win probability 0.5652, and spread probabilities at that model line: away cover 0.6197 / push 0 / loss 0.3803; home cover 0.3803 / push 0 / loss 0.6197. These are upstream model values, not bets against current Bovada lines.

Current forecast source coverage is confirmed for at least CAR-TB, 2026 Week 12. No all-slate completeness claim. Current user-pasted Bovada odds not supplied in this turn. The provisional importer mapping, kickoff join and fresh-quote comparison remain pending. No model calibration or promotion.

## December 1 native ingestion recheck

Ran `python -m gambling.betsheets.nfl.nfelo_ingest` with the complete pinned upstream CSV (SHA-256 `2c34724b535ca2346203567bc7ad8582f53cff549204abd05b97b703677438ed`), actual retrieval at 2026-12-01T16:03:17.6159487Z, and a CAR-TB-only reference verified against the [official Week 12 schedule change](https://www.nfl.com/news/week-12-schedule-change). The command completed and returned `NO_ADMISSIBLE_FORECASTS`. CAR-TB was rejected as `NOT_OBSERVED_PREGAME`. The other 178 rows were outside the supplied one-game schedule reference. No quote-level comparison was admitted. The upstream publication time remains distinct from actual retrieval.

Reopened the Dec 6–7 audit workbook and verified the source paste hash, 84 manual contracts, 168 blocked model records, refund treatment, missing numeric fields and XLSX integrity. No model release, tier, P&L or previously recorded score changed.
