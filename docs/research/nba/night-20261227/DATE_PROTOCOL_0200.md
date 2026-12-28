# Exact-name date reconciliation — December 28, 2026, 2 AM Central

Night 20261227, N27-03. Resume e37d8efdbf7b8467e4348f670c44ee550368dcf4; both prior workflows pass. Opening plan unchanged. Implementation adjustment from 1 AM: preserve exact raw names and leading underscores; do not silently normalize or coalesce.

Hypothesis: Date (position 2) and _date (position 59) are equivalent date representations for every row of the exact original CSV. Baseline: 61-field header, exact names unique, Date/_date normalization collision, no row values inspected.

Pin source SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485 and first-record hash 7c8dd930f10c3c91c273afb58ef18fcf010c9d1e744d4d16b72dba86623550cb. No repairs, overrides or imputation. Header must be 61 exact unique names; require exact positions Date index1, _date index58. Maximum 20,000 records, 1 MiB per logical record and fixed 61-field width; fail with safe counts on exceeded/malformed input.

Read only the two allowed date-column values semantically. CSV framing necessarily traverses other fields, but exclude their values from interpretation, retention and output. No scores, outcomes, prices, wager/account fields, features, season values or other column values analyzed. Publish only aggregate counts, recognized format counts, date minima/maxima and paired disagreement counts. Raw row examples/IDs remain private and are not published.

Allow strict ISO YYYY-MM-DD and YYYY-MM-DD[T or space]HH:MM:SS with optional fractional seconds and explicit Z/+00:00 only. Permit outer whitespace but count it; no locale/dateutil guessing or timezone conversions. A timestamp with nonzero time or non-UTC offset is counted separately and not treated as a valid calendar-date equivalence. Record missing/unrecognized/invalid-calendar/non-midnight counts without examples.

Decision: 100% valid paired date agreement supports a recorded exact Date mapping for later chronology aggregates; preserve _date as checked alias. Any mismatch leaves role selection blocked and records a targeted next diagnostic. No untouched-OOS claim or fitting evidence from dates. Later season/eligibility/key work needs a separate protocol.

Tests: ISO equivalence, format rejection, invalid calendar, nonmidnight, mismatched-date and empty values; source unchanged and deterministic repeated aggregate. No model fitting/evaluation, operational changes or promotion. Deliver safe manifest, script, tests and checkpoint.
