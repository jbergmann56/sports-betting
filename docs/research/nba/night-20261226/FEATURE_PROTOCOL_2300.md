# N26-02 • 11 PM independent feature-state protocol

Night 20261226, December 26 Central. Resume 7be4dea3431aba7ba778cae0d94d47af94ac8b57 with both CI checks passing. Opening PLAN.md unchanged.

Hypothesis is that a separately written historical state implementation reproduces every one of the 504 frozen-code-generated feature values on the nine November 6 candidate games. Use the identical pinned processed R3/R4 histories and quote-board identities from opening. R4 is the baseline; each lane's own processed history is retained.

Implement state independently with explicit date/season grouping, pregame Elo updates, season resets, prior-season and partial-current windows, league totals and fatigue/rest snapshots. Do not execute frozen code in the independent calculation. Compare with opening's pinned frozen-prefix feature calculation, then independently link reconstructed features to the 54 archived structural targets using frozen coefficients. Feature tolerance is 1e-10; output tolerances remain 1e-9 points and 1e-12 probability. Keep mismatches rather than tuning parameters or data.

Include all nine exact matchups and all 28 features per lane. Reject future/candidate history, duplicate keys, same-day team collisions and unknown identities. No outcome evaluation, refit, promotion, source mutation or raw/account publication.

Test synthetic boundaries at zero, one, nine and ten prior current-season games, prior/default fallback, season-dependent EWMA/last-date behavior and model-specific fatigue sign. Synthetic exercises do not add real coverage. Distinguish processed-reference feature consistency from original as-of certification. Deliver function, safe aggregate, tests and checkpoint, preserving all provenance limitations.
