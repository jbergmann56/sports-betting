# R58 additional archived scoring replay

The sanitized runtime archive SHA-256 was verified locally:
01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247.

## Week 11
Executed tests/replay_week11.py from that archive. 67 games, 201 market records.
Champion and Challenger probability, EV and Full Kelly maximum absolute differences all zero; tiers exact.
This is historical scorer parity, not independent authentication of quote capture.

## Week 13
Executed tools/daily.py from the same archive using the saved November 28 board, archived retrospective schedule and alias mapping, cutoff 2026-11-24T00:00:00Z, observed 2026-11-27T03:50:00Z, retrospective mode.
Compared with the previously saved R25 all.csv: both 420 rows and 36 columns, same row order and missing positions. 43 feature matches and 2 positive contracts in fresh run.
Only numeric discrepancies:
- p_win: 54 cells, max 4.996003610813204e-16
- p_push: 20 cells, max 1.1102230246251565e-16
- ev: 58 cells, max 1.0998146837692957e-15
- full_kelly: 1 cell, max 3.0010716134398763e-16
All other columns identical under pandas CSV parsing.
Original ledger SHA-256: 26d06ab6525b52f99b0ad494d21bf18a7f216861e58eaebe80308aa58f760073.
Reproduced ledger SHA-256: 358a000d82718e03293ebc294521aa63a9f012be684795c41ebf310d743e5e60.

These locally executed replays do not add GitHub golden fixtures, establish production authority, or authenticate historical pregame timestamps. No model changes. Week 12 and Week 14 independent scoring parity remains outstanding.
