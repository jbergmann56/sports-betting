# Selected workbook receipt protocol — December 27, 2026, 11 PM Central

Night 20261227. N27-02, plan unchanged. Resume 85ad5ba78bec053a66e4e583462576dbf075aa2e. Both opening checks pass.

Hypothesis: AUTHORITATIVE_STATUS or VALIDATION contains explicit training/final-fit/selection/split metadata tied to frozen fingerprints. Baseline is exact workbook identity only; final-fit gate missing.

Pinned source NBA_MODEL_AUTHORITY_V2_V27.xlsx, 66,411 bytes, SHA256 3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588. Inspect only sheet1.xml AUTHORITATIVE_STATUS and sheet3.xml VALIDATION. Preliminary metadata access found dimension elements absent; first dimension-assuming probe stopped before value decoding. Use cell coordinates to bound selection, not missing dimensions. Structural limits at most 200 rows/11 columns and no formulas; fail if exceeded.

Stage A: examine labels only in A1:A40 of each selected sheet plus first-row headers A1:K1. Return only relevant authority/chronology key labels, not operational policy values or performance aggregates. Supported direct str/inlineStr/n types only; refuse shared-string lookup or formulas. After labels, record exact allowed rows/columns before Stage B.
Stage B: read at most B1:B40 values associated with exact allowlisted model version/effective date/dataset name/hash/development/OOS/holdout counts, or fourteen explicit fit/split provenance fields from prior audits. No broad row/table output. If layout differs, stop content step and record a further bounded protocol instead of expanding silently.

No operational policies, market/performance aggregates, wagers, account fields, dataset row outcomes, workbook formulas or refits. Effective/catalog dates and textual counts do not substitute for execution receipts or split membership. Capture examined range coverage so a negative result is not generalized to the whole workbook.

Deliver reproducible selective parser, safe aggregate, tests and checkpoint. Validate bounds/type rejection, positive field recognition, negative policy exclusion, deterministic repeat and source immutability. Missing explicit records leaves OOS gate unresolved; advance independent dataset identity under N27-03 on a later run.
