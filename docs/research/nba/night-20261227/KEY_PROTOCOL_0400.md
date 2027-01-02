# Exact key integrity — December 28, 2026, 4 AM Central

Night 20261227. N27-03 remaining source-integrity gate; N27-04 conditional next. Resume b4c7a9b35a2fdf2cd798e802e44e5a4a89a71cb1 with both workflows passed. Opening plan unchanged.

Hypothesis: 8,909 source records have unique nonempty exact identities and no identity overlaps between the raw source-declared training/holdout partitions. Baseline 7,588 training-eligible / 1,321 holdout-marked records, dates nonoverlapping; keys uninspected.

Pin original CSV f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485 and header 7c8dd930f10c3c91c273afb58ef18fcf010c9d1e744d4d16b72dba86623550cb. Semantic fields only exact Season, Date, Away, Home, Game_Key, Physical_Game_ID, Holdout_2024_25, Training_Eligible, Holdout_Flag. Verify exact header positions. CSV framing traverses other fields but discards values. No outcome, score, market, model feature, account or wagering analysis.

All records included, no exclusion or repair. Max20,000 rows/1MiB logical record/61 fields; key components max512 characters and reject control characters. Preserve exact raw strings, do not casefold, strip, alias-map, reorder sides or assume key serialization. Count empty/whitespace-bearing components separately. Count exact Game_Key, Physical_Game_ID, Date/Away/Home and Season/Date/Away/Home uniqueness, duplicate groups and duplicate excess. Count identity-to-other-key conflicts and one-to-one relation counts. No split leakage claim from only date separation.

Validate raw flag combinations against prior observed development (False,True,False) and holdout (True,False,True) in Holdout_2024_25/Training_Eligible/Holdout_Flag order. Report cross-partition intersections for each key representation, no raw keys or row examples. Invalid/nonempty failures remain in counts and block an all-unique conclusion. Publish only aggregate counts.

Decision: exact nonempty uniqueness and zero observed overlaps support source-internal identity separation, not provider authentication, actual fitting membership or untouched OOS. Report inconsistencies without normalization. Tests include duplicates, cross-partition overlap, mapping conflicts, empty identities and raw-whitespace distinction; deterministic repeat and source unchanged. Deliver reusable function, manifest, checkpoint and exact next task. Frozen R3/R4/V3 and Plan A preserved; no fitting/scoring/promotion.
