# N28-04 — Hash-pinned receipt-origin extraction protocol

Manual continuation December29,2026 after1AM Central, night20261228. Resume054c1ed56c2184adda2a00b623e8fa133b5c12e7 and PROVIDER_REPORT_REVIEW.md. Read live Page; no Agent Instructions. Same nightly plan and manual/scheduled distinction.

Objective: replace a merely supplied receipt-row projection with a read-only extraction from the exact expected model snapshot before generating a provider report. This is the bounded receipt-origin part of the next source-byte/sealed-index task, not a full source-authentication certificate or a redo of the93-game audit.

Implementation contract:
- Stream-verify the snapshot SHA256 before any row query and after reading it; reject changes,missing/invalid fingerprints and invalid attempt IDs.
- Connect with SQLite URI mode=ro&immutable=1 and query_only. Query only the ten constant RECEIPT_FIELDS in fetch_attempts,parameterized by exact attempt_id andsport NBA. Require one row and preserve values exactly. No schemas,migrations,SQLite creation/writes,account/game-result/forecast queries.
- Produce the existing projection shape with the verified snapshot digest. Add a provider-wrapper path that uses this extraction before the existing content producer and binds extraction provenance into the private proof/report digest. Keep original archival existence,independent clock authenticity and other audit categories external.
- Tests use temporary opaque byte fixtures plus mocked read-only connections; never create/write a SQLite fixture. Exercise wrong/missing/changed snapshots,duplicate/missing/wrong-sport/incorrect receipt identity/row width,parameterization,read-only query order,connection closure,preserved error/NULL values and provider integration.
- A bounded real interoperability check may read one NBA fetch receipt's ten metadata fields from the already pinned Dec28 snapshot,with before/after identity verification. This is metadata-only regression of the new extractor; no provider contracts,game cohort,predictions or results are re-audited. Publish only counts/digests,not the private receipt values.
- Do not re-run completed81/60/57/61/reference/source suites; helper fixtures may construct synthetic inputs. Repeat new code/tests from GitHub and distinguish simulated SQL-contract tests from the one actual SQLite metadata check.

Preserve2,632 historical pairs,154 graded captures,four pending finals andzero certified untouched pairs. No real provider report or target admission is created in this iteration. All code stays in research paths, no scoring/refit/promotion/PlanA or runtime/registry/capture/tier/sizing changes. Update same Page and active handoff,keeping1AM,previous night,manual follow-ups andall39 tasks.
