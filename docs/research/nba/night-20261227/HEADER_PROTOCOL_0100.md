# Original dataset header protocol — December 28, 2026, 1 AM Central

Night 20261227, N27-03. Resume c604710393d547af1e159dc4b8fb12ee69104cba; opening plan unchanged. Both prior workflows pass.

Hypothesis: the exact original V27 dataset has unambiguous date/season/home/away/game-ID columns supporting later bounded chronology counts. Baseline: original CSV byte identity verified, no CSV header/rows decoded.

Source NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, 5,794,202 bytes, SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485. Preserve source. Hash full bytes without decoding. Decode only the first logical CSV record, strict UTF-8 with optional BOM, comma dialect, at most 65,536 raw header bytes and 512 fields. Handle quoted multiline headers using CSV parsing; stop at the first complete record. No second record or row values decoded. Fail on missing newline, malformed quote, duplicates/empty normalized column names or bounds exceeded. Never extend limits silently.

Inventory names and candidate role mappings only. Prefer exact normalized date/season/home/away/game-ID aliases; preserve ambiguity. No dtype inference from rows, no date coverage/population/season encoding claim. Scores, margins, probabilities, prices, wagers, account and model feature columns excluded from candidate roles and no values accessed. Public artifact contains safe schema names only, role mapping, source/header hashes and aggregate checks.

Decision: a unique candidate map enables a separately preregistered date/season/key-only aggregation. No training membership or fit chronology certification from schema. Deliver reusable parser with positive standard/quoted header fixtures, negative oversize/duplicate/unterminated cases, deterministic replay and unchanged-source check, safe manifest and checkpoint. No scoring, fitting, promotion or Plan A change.
