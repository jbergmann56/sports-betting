# NHL Plan A authoritative research package index

**Package date:** December 4, 2026  
**Branch/PR:** `codex/nhl-research-plan-a` / PR #30  
**Latest verified commit:** `fb52c1520df13b0f2acc298062e9570b9fa318fa`
**Verification:** 117 repository tests passed; GitHub Actions run 345 succeeded.

This index is the handoff for the current research package. It separates
verified evidence, research-only diagnostics and blocked gates. It does not
change any frozen model release, original pre-bet authorization, probability,
tier, Kelly output, P&L, wager record or daily-betsheet behavior.

## Gate disposition

| Plan A requirement | Evidence and current disposition |
|---|---|
| Frozen v0.1 registry replay | **BLOCKED.** The recovered prospective registry activates after 2024–25. The historical v0.1 definitions, linked evidence and qualifying historical quotes remain open. See the Dec. 5 recovery below. |
| Historical 2022–23 through 2024–25 ML cohort | **PARTIAL/BLOCKED.** Later ML V3 directly selects 4,195 of 4,198 target games: 1,399/1,400, 1,398/1,400 and 1,398/1,398 by season. Missing IDs are `2022020485`, `2023020691`, and `2023021164`; raw page snapshots are absent. The frozen SQLite contains 354 current NHL pregame quote rows (118 each ML/PL/OU) from Nov. 6–11, 2026, but its schema lacks source URL, explicit bookmaker, full raw response and market-side quote-ID fields; it cannot substitute for the target historical cohort. |
| Historical PL/OU cohort | **BLOCKED.** PL/OU exports have no rows for the first two target seasons. 2024–25 PL has 1,398 outcome/model rows but no price fields; OU has 1,398 rows with 59 timing-unverified prices and zero quote-eligible rows. |
| Frozen current segment/role boundary | **VERIFIED READ-ONLY.** `data/history.sqlite` integrity is OK with zero foreign-key errors. The current operational audit remains 558 NHL scores, 494 quote-linked rows, 96 `UNSCORED`, and zero NHL production-authorized rows; the Nov 11 replay completed without changing the database or betsheet. |
| Champion-independent ML discovery | **COMPLETED RESEARCH PASS.** 175 predeclared hypotheses, calendar-week clustering, Holm/BH correction, 2022–23 discovery and 2024–25 holdout reservation. Minimum raw p=`0.015842`; minimum Holm=`1.0`; minimum BH q=`0.997939`; no holdout selections and no promotion. |
| Chronological ML calibration | **COMPLETED RESEARCH PASS.** MarketAnchor leads the 2023 selection slice. MarketPlatt’s 2024 edge and OffsetLinear’s 2025 edge have bootstrap intervals crossing zero; GradientResidual is worse in 2024. Current/prior-season SRS splits are descriptive only. |
| PL/OU calibration | **COMPLETED RESEARCH PASS.** PL Offset difference `-0.000400`, CI `[-0.002860,+0.002019]`; OU AdaptiveShadow `-0.000162`, CI `[-0.001741,+0.001842]`; PoissonShadow `-0.000345`, CI `[-0.002385,+0.001917]`. No valid 2024 price holdout. |
| V15 individual-game challenger | **RECOVERED PROSPECTIVE EVIDENCE; NO PROMOTION.** October 27 package has 10 official final games, 140 model-only contracts, zero authorized stake, and exploratory intervals crossing zero. V15 remains research-only. |
| PuckCast/MomentumNHL comparison | **RESEARCH-ONLY OUTCOME AUDIT; NO PROMOTION.** The full root PuckCast capture has 12 exact ML forecasts and joins all 12 final official games: PuckCast accuracy `0.6667`, Brier `0.246616`, log loss `0.692922`; frozen Day-0 is accuracy `0.7500`, Brier `0.238307`, log loss `0.675342`. PuckCast minus Day-0 Brier is `+0.008309`. A six-row refresh subset is separately pinned. The native receipt hash matches the full capture, but row-level source hash `60d3…` differs, so source variants remain explicitly unauthenticated/research-only; the reusable detector is `external_baseline_provenance_audit.py`. MomentumNHL has zero verified probability rows; no quote/production comparison or promotion is authorized. |
| Grand Salami V13/V14 | **PARTIAL/BLOCKED.** V14 historical distribution inputs and five bucket-stat rows reproduce exactly across 850 regular-season slates. The executable scorer, legal half-line parity and matched book-native GS quote cohort remain unrecovered. Current GS rows are user-pasted, timestamp-unknown research only. |
| Adjusted Kelly certification | **BLOCKED.** Later packages lack the complete combination of calibrated probability uncertainty, available prices, open exposure, dependence and chronological growth/drawdown evidence. ML/PL/OU sizing remains research-only and blocked. |
| Research tiers | **No production tier changes.** ML/PL/OU challenger diagnostics are `Pass`; GS SRS aggregate is `Lean` for quote acquisition only; integer-lattice/residual proxies are `Pass for promotion`; quote-ineligible segments are `BLOCKED/Unrated`. |

## Reproduction entry points

The package’s deterministic, offline verifiers are in
`docs/research/reproduction/nhl-2026-12-04/`:

- `registry_recovery_audit.py`, `historical_html_snapshot_audit.py`, `frozen_registry_audit.py`, `authority_package_audit.py`, `ml_population_audit.py`, `ml_manifest_audit.py`
- `ml_champion_independent_discovery.py`, `ml_calibration_audit.py`, `pl_ou_calibration_audit.py`
- `v15_prospective_audit.py`, `v15_market_coverage_audit.py`, `segment_pnl_boundary_audit.py`, `external_baseline_audit.py`, `gs_quote_authority_audit.py`, `sizing_governance_audit.py`

The detailed evidence record, source hashes and remaining gaps are in
`2026-12-03-nhl-authority-overlay-audit.md`. Inputs from the user research
Library remain outside Git; only hashes, schemas, statuses and reproducible
audit logic are committed.

## Next evidence required

1. Identify the original historical v0.1 router and recover its exact quote-linked rows. The October 6 prospective workbook has a post-2025 activation cutoff.
2. Obtain raw, book-identified, pregame ML/PL/OU snapshots for the missing historical games and timing-complete PL/OU cohorts.
3. Recover executable V14 source/parameters and matched Grand Salami lines, prices, settlement convention and dependence inputs.
4. Accumulate a genuinely prospective, final-result external-baseline cohort and a multi-season chronological challenger holdout.
5. Only after those gates, reassess research tiers and certify any sizing method; no automatic promotion is implied by positive EV or small-sample results.

## Overnight continuation checkpoint

The continuation performed a fresh exact-name recovery pass. No file named
`NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx` or
`PROSPECTIVE_CHALLENGER_REGISTRY` exists in the repository or local research
workspace. Four local text/overlay files mention the historical workbook only
as a data-dictionary reference; none contains the registry payload or its
quote-linked rows. Connected Drive exact-name searches returned no matching
file. The blocker therefore remains an evidence-recovery gap, not a parser
failure or permission to substitute a later registry.

The committed `registry_recovery_audit.py` makes this local check repeatable:
exact payload filenames are searched across all supplied roots, while only
reference text below 25 MiB is content-scanned so large archival overlays
cannot stall an overnight run. A skipped-large-file count is emitted
explicitly; it never turns a filename absence into a recovered registry.

The read-only operational checks also remained stable: `python -m gambling
audit` returned integrity `ok`, zero foreign-key errors, 28 capture batches,
39 quote cohorts, 1,156 events, 6,936 market quotes, 10,173 model scores and
148 settlements. The frozen Nov. 11 replay exited 0; NHL retained no
production-authorized rows and only the previously recorded research-positive
rows. `data/history.sqlite` remained SHA-256
`55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`.

No new quote cohort, registry payload or model release was found. The active
heartbeat remains the next recovery mechanism; until new evidence arrives,
the historical registry and provenance-complete ML/PL/OU quote gates stay
`BLOCKED` and the production boundary stays unchanged.

## Historical rendered HTML evidence

A connected Drive Bovada NHL HTML snapshot (`Bet on NHL Odds, Lines and Props
_ Bovada 3.11.23.html`, Drive file ID
`1Ngzj9pik24hOz6NBsiJP9JbQqctDT9j2`) was inspected with the committed
`historical_html_snapshot_audit.py`. It exposes four unique event IDs, 24
rendered price spans, and `Spread`, `Win`, and `Total` market sections. The
HTML contains bookmaker event IDs in event URLs but no market-side quote IDs
and no machine-readable retrieval timestamp. Drive file metadata timestamps
are not substituted for quote time. This is therefore partial historical
market evidence, classified `RESEARCH_ONLY_BLOCKED`; it is not added to the
ML/PL/OU quote cohort and cannot support EV, tier or P&L claims.

The focused Drive title inventory (`Bovada 2023 NHL` / `NHL Odds` searches)
returned 91 rendered HTML results representing 46 unique snapshot dates from
2022-10-10 through 2023-04-08; most dates have two duplicate copies. This is
useful partial 2022-23 market-slate evidence, but it is not a daily full-slate
capture and the same focused searches returned no 2023-24 or 2024-25 Bovada
HTML title matches. The inventory therefore narrows the missing-data statement
without changing the provenance gate: every recovered HTML file still needs
its own content hash, source URL, retrieval time, event ID and market-side
quote ID before any ML/PL/OU row can become quote-eligible.

Two duplicate pairs were fetched and compared directly: the 2023-03-11 pair
(Drive IDs `1Ngzj9pik24hOz6NBsiJP9JbQqctDT9j2` and
`1_zUHgqsMWkH3nO710gBqhImPkxBFf1ne`) and the 2023-04-08 pair (IDs
`1QhZMKBDlCha1J0kGZNJiqHmCjH1aenQf` and
`1J7bqTTuWW7ZGIhY1m3b28jcemXKeL6wV`) have identical rendered content and
identical source-modification times. Their different Drive-created times are
storage-copy metadata, not quote retrieval times. The committed comparison
helper therefore collapses identical copies to one snapshot and never treats
different content as independent without separate retrieval provenance.

A later inventory pass also found a three-copy 2023-05-10 snapshot:
`1zFcNp9sghfOcKtvcXdHLF-bSI4SiPxJj`,
`116cxivOXzOvG-JZMqiQTC45cx0kjIMH1`, and
`1tRngnXtsB0wmaRMuSCp-CzStnSMATA_O`. All three have 190,401 characters,
identical rendered content, and the same source URL
`https://www.bovada.lv/sports/hockey/nhl`; the Drive source-modification time
is 2023-05-10T14:42:46Z (the third copy is one second earlier). The snapshot
contains five event IDs and 32 rendered price spans across Spread/Win/Total,
but no machine-readable retrieval timestamp or market-side quote ID. It is
therefore one additional `RESEARCH_ONLY_BLOCKED` snapshot, not three samples
and not a provenance-complete 2022–25 quote row.

A fresh connected-Drive metadata pass also issued exact, non-content queries for
`NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx`,
`NHL_PROSPECTIVE_CHALLENGER_REGISTRY.csv`, `NHL_SEGMENT_REGISTRY.xlsx`, and
names containing both `NHL` and `registry` (all with `trashed = false`). Each
query returned zero files. This is an additional recovery check, not evidence
that a missing registry exists; the frozen v0.1 gate remains `BLOCKED` and no
later registry or broad text-search false positive is substituted.

The separately archived Day-0 parameter artifact was independently inspected
without treating it as the missing v0.1 registry: `DAY0_2026_27_FROZEN_SEGMENT_PARAMETERS.json`
has SHA-256 `32461fb1adf0e3dfa8ede4e2109522f6b00465bd7f2c94b8bc2a181c28e42437`,
22 ML/PL/OU coefficient keys, model id
`NHL_DAY0_THREE_MARKET_K200_PRIOR_THROUGH_2025`, and `max_training_season_end`
2025. Every coefficient has `training_resolved <= training_quotes`; its
`conditional_pair_projection` is explicitly research-unvalidated. This
confirms a frozen current-season parameter artifact while preserving the
separate v0.1 registry recovery gate.

The archived V15 joint manifest provides a separate historical coverage audit:
2022 has 1,262 observed-archived and 50 retrospective Day-0 proxy rows; 2023
has 301 and 1,011; 2024 has 13 and 1,299; and 2025 has 59 and 1,253. The
manifest itself calls the proxy totals synthetic and not genuine market tests.
The committed `v15_market_coverage_audit.py` therefore reports the observed
and proxy populations separately and assigns zero proxy rows to the
quote-eligible cohort. This preserves the market-slate reconstruction while
keeping retrospective proxies `RESEARCH_ONLY_PROXY_COVERAGE_BLOCKED`.

The external Dec. 3–4 delivery also contains a separate cash ledger and paper
ledger. The committed `segment_pnl_boundary_audit.py` reconciles the sampled
cash receipt to 233 ledger rows, $7,626.90 staked and -$61.05 P&L, while
finding 90 rows with proxy/unverified model evidence and only 58 settlement
transaction IDs. It therefore blocks model-level P&L attribution even when
the cash ledger totals reconcile. Paper rows remain
`HYPOTHETICAL_RESEARCH_ONLY`; neither artifact changes production authority.

The three missing ML target IDs were checked separately. Each appears in the
official-results and target-slate ledgers, but each row is explicitly
`BLOCKED` with `NO_VERIFIED_PAIRED_PREGAME_BOOKMAKER_QUOTE`; no ML score or
quote row was recovered. Exact connected-Drive and GitHub searches for
`2022020485`, `2023020691`, and `2023021164` each returned zero matches. The
current external ledger hashes are `official_results.csv`
`04f7d83be925db5b733153bd8c6ce96f135fa8b03dbe7998662b5e89c08aac91` and
`target_market_slate.csv`
`6641f642fc1efacd5aae1fe0420d4ebcf6a6fd04979c69f5e939ef76235f30f4`.
This narrows the remaining gap to quote/model evidence rather than an unknown
game outcome; no substitute row is created.

Date-targeted connected-Drive searches for the missing-game dates
`2022-12-17`, `2024-01-18`, and `2024-03-29` (using NHL/Bovada and date-form
title variants) also returned zero files. The absence of a dated HTML snapshot
does not change the ledger result or authorize a historical quote substitution.

Public-source discovery identified [The Odds API historical archive](https://the-odds-api.com/historical-odds-data/)
and [PuckAPI historical NHL odds documentation](https://puckapi.com/docs/get-odds)
as acquisition leads for a future reproducible
backfill. No project credential, raw bookmaker response, retrieval timestamp,
bookmaker event ID, or market-side quote ID was recovered from either lead, so
zero rows were ingested and the provenance-complete quote gate remains blocked.

The official Odds API V4 documentation makes this lead technically viable but
not yet project evidence: historical odds snapshots are available from 2020-06-06
(10-minute cadence, moving to 5-minute cadence from September 2022) on paid
plans; the historical events endpoint returns event IDs, teams and commence
times; and the odds response carries the snapshot timestamp, bookmaker key,
market key, per-market `last_update`, outcome price and point. The vendor's
official Apps Script example also emits `timestamp`, event `id`, bookmaker,
market, `last_update`, label, price and point columns. These fields could meet
the project provenance contract for a separately authorized provider/bookmaker
cohort, but they do not prove Bovada coverage and must not be silently
substituted for the frozen Bovada quote authority. No API key or raw response
was available, so no NHL rows were requested or ingested.

A third lead, the public [sportsbookreview.com archive scraper](https://github.com/beckettrj/sportsbook-scraper2/tree/cbd18ed9c92e17baa48381cf4f5be2b947304317), advertises NHL archive coverage through 2023 and fields for opening/closing ML, spread and totals. Its pinned scraper source stores only normalized date/team/score/odds fields; it does not retain retrieval timestamps, bookmaker event IDs or market-side quote IDs. It is therefore a reproducible acquisition lead but remains `RESEARCH_ONLY_BLOCKED` until raw, book-identified responses are supplied.

The official [PuckAPI `get_odds` documentation](https://puckapi.com/docs/get-odds) is a more specific future acquisition lead: it advertises season/game retrieval for NHL closing lines from 2019-20 onward, with bookmaker filtering, opening/closing snapshot labels, game IDs, market prices/points, and a per-snapshot `capturedAt` timestamp. The documented response is sufficient to evaluate a separately authorized non-Bovada cohort, but the endpoint is credit-billed and the project has no API key, raw response, retrieval log, bookmaker event/quote identifiers, or evidence that its bookmaker archive is Bovada. The PuckAPI coverage notes also say availability varies by game, book and market. Therefore no request was made, no rows were ingested, and this lead cannot repair the frozen Bovada v0.1 gate or authorize provider substitution.

The official [PuckAPI timing and rights documentation](https://puckapi.com/docs/timing-and-rights) adds two material provenance limits: the provider does not publish a source list per dataset and keeps only the current version of each record, without per-record revision history or revision IDs. It also states that opening is not necessarily a book's first posting and that closing is recorded once the game starts, with no closing snapshot available before puck drop. Those semantics cannot establish the project's strictly pregame, contemporaneous quote cutoff from documentation alone. The machine-readable companion `docs/research/reproduction/nhl-2026-12-04/puckapi_provenance_audit.json` records these gaps and the zero-row/zero-authority boundary; its offline tests prevent a future provider lead from silently becoming a quote cohort.

The same Drive inventory surfaced six native XLSX leads: `NHL_DB_Gamble.xlsx`
(`1QHsxb9rITlFROzZANA29IDypdJaDAmRi`), `NHL_DB_Gamble2.xlsx`
(`1JfoiXtPyMZohmlWNbIao98MYNvWnnfZU`), `NHL_DB_Gamble_Excel2.xlsx`
(`1rD8HBQldT25gMIWIvMUDKJSMor89rDz5`), `NHL_DB_Gamble91.xlsx`
(`15Z0X1SdK0Ko1UFI67IIVUccqbW92smdi`), `NHL_DB_Gamble_2021.xlsx`
(`1ZujcyH9D58J-b9cYHVjVceyf4582C5kL`), and `NHL_DB_Gamble_Excel.xlsx`
(`1lLK4ScVKmqHYRl6qTOGiz1euRs1JxNZG`). Read-only Drive exports of four
workbooks contain derived odds, puck-line, totals, model-estimate, score and
ledger columns; the parsable date rows span 2021-03-28 through 2024-12-19,
with recurring 2021/2022 sections and later mixed calculation sections. None
contains a source URL, bookmaker name, retrieval timestamp, bookmaker event ID,
market-side quote ID, or an immutable quote-capture key. `NHL_DB_Gamble2.xlsx`
is a 9,349,095-byte native workbook whose readable export is empty at the
connector limit. A temporary read-only inspection resolved it as an NFL
workbook (`NFL_Results`, `NFL_DB_HISTORY`, `ODDS_API_NFL_Hist`, and related NFL
model/ledger tabs), not NHL data; its SHA-256 is
`9cc985b3a93c20be6ac20f8f8ae3fd680b1ce2e7fb356729262db923d0631ed8`. It was
not downloaded into the project or treated as NHL evidence. The similarly named
files are therefore deduplicated metadata/derived-ledger leads, not quote
cohorts. Their `Net $`, `BET $`, `My Bet`, model-estimate and odds columns are
not reconciled account records and cannot be used for P&L attribution. Status:
`RESEARCH_ONLY_DERIVED_WORKBOOK_BLOCKED`; zero rows ingested and no registry,
probability, tier, or daily-betsheet state changed.

A broader connected-Drive search also found Hockey-Reference league-summary
HTML snapshots for 2022-23 (including 2023-02-12, 2023-02-19, 2023-02-26,
2023-03-12, 2023-03-26, and 2023-04-02), 2023-24 (2024-03-19, 2024-03-24,
2024-04-07, and end-of-year), and 2024-25 (2024-12-23). Representative
snapshots (`1cv0MqVuEsT5vZIc8rseUprSu49H9x4o9`,
`158xR_e46Joi6WaUGm8UhNNr1rH0WZpus`, `1jHV0Xois-MajdXGA4JYxSE0hqvLq4PK2`,
and `10lBIchRvevna_6MjnNISsmukSL4cISzj`) point to Hockey-Reference league
pages and contain rendered result tables, but no bookmaker, market-side quote,
retrieval-time, or quote-ID fields. They are result-only cross-check leads and
cannot fill the missing ML/PL/OU market layer. The same search found
`NHL_DB_Gamble81.xlsx` (`15Lq6y7Ej4qkDkB24xuTnUt2ufxj18hXg`, native SHA-256
`A75388D022A58623AEC6BDE686785038B77C157CDD393A789C2CC6A12AF06F11`), whose
derived odds/model ledger has no provenance columns; it remains blocked and
un-ingested. Tableau `tabprotosrv` text logs only describe opening that
workbook and contain no quote payload. No registry, quote cohort, or production
state changed.

Targeted Drive terms `NHL quote`, `NHL market`, `NHL odds`, and `NHL registry`
returned only the already-audited betsheets, derived ledgers, rendered Bovada
or Hockey-Reference pages, and unrelated text/document false positives; no raw
JSON/CSV quote capture or registry payload was found. This closes the filename
and keyword inventory pass without weakening the provenance gate.

Native inspection of `NHL_DB_Gamble_Excel.xlsx` (`1lLK4ScVKmqHYRl6qTOGiz1euRs1JxNZG`,
SHA-256 `45bc1d96c10951493c0f2c221720e2009a1f801dd62720d18882c69313760526`)
also checked for omitted hidden evidence. The workbook has eight visible sheets,
including `NHL_DB_Gamble_Excel`, `NHL_Model`, `Schedule & Results`, and
`Spread Data`; no hidden sheets exist, and no sheet header contains a source URL,
bookmaker, event ID, quote ID, retrieval timestamp, or capture key. Its primary
sheet remains a derived odds/model/ledger table and is not quote-eligible.

The two other native NHL workbook variants were checked the same way:
`NHL_DB_Gamble_Excel2.xlsx` (`1rD8HBQldT25gMIWIvMUDKJSMor89rDz5`, SHA-256
`ec08985f77faf4e1354c96bc58d87071b0a8f4f961fcc6cc40eb118978a919c2`) has nine
visible sheets, and `NHL_DB_Gamble.xlsx`
(`1QHsxb9rITlFROzZANA29IDypdJaDAmRi`, SHA-256
`abdb68642365c95a67066fc307a4d0b443bae8b560993917617df416fafff484`) has
eight visible sheets (one empty analysis tab). Neither has hidden sheets or a
source/bookmaker/event/quote/retrieval header in any sheet. All three native
variants therefore remain derived-only, quote-ineligible evidence.

The machine-readable companion
`docs/research/reproduction/nhl-2026-12-04/drive_workbook_provenance_audit.json`
hash-pins the native artifacts, records the zero-row/zero-eligibility boundary,
and keeps the wrong-sport workbook separate from NHL evidence. Its offline
regression test prevents a future workbook refresh from silently becoming a
quote cohort.

The overnight rerun reproduced the declared research gates from the hash-pinned
ledgers: ML discovery used input SHA-256
`6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015`, evaluated
175 hypotheses, selected none, and assigned `Pass` to all 175; ML calibration
used 500 deterministic week-block bootstrap replicates with production
promotion false. PL input SHA-256 is
`4c26563dbaa1c8a802913c16c18e523218ef3c0045766c024d216d627da36748` and
remains `OUTCOME_ONLY_NO_PRICE_FIELDS` with zero quote-eligible rows. OU input
SHA-256 is `d6415cf64170b743df418ffffe9d313b58ca129043481eab8ca7889c196e8fe3`,
remains `PRICE_PRESENT_BUT_TIMING_UNVERIFIED`, and also has zero quote-eligible
rows. No production authority changed.

The consolidated machine-readable cohort gate at
`docs/research/reproduction/nhl-2026-12-04/historical_quote_cohort_gate.json`
now records the same boundary across all three requested markets: 4,195 of
4,198 ML rows have later-package direct provenance but none has the full
quote-source/timestamp/bookmaker-event/market-side quote contract; PL has 1,398
2024-25 outcome rows but zero price rows; and OU has 59 prices, all timing
unverified. The frozen v0.1 registry replay and discovery-promotion gates are
explicitly false. This is a package-level evidence index, not a replacement
registry or a production authorization.

An additional read-only artifact, `NHL_DB_CLEAN_REBUILT_2025.xlsx`, was found
in the local research archive and hash-pinned at
`docs/research/reproduction/nhl-2026-12-04/clean_rebuilt_workbook_provenance_audit.json`.
Its `NHL_Games` sheet contains 6,551 result/model rows, including 1,395 rows
with ML values and 1,396 with total lines in season-end 2022, and 301 ML/total
rows in season-end 2023. The workbook labels the archive source as
SportsbookReview with the book unspecified, uses closing labels rather than
retrieval timestamps, and has no bookmaker, event-ID, or market-side quote-ID
fields. It is therefore a useful coverage lead but remains
`RESEARCH_ONLY_DERIVED_WORKBOOK_BLOCKED`; zero rows were ingested or made
quote-eligible. Its separate `Source_Records` tab has 2,654 rows, but only
source-row/date/team/identity/stake/net/selection fields and zero provenance
headers, so it does not repair that classification. A target-slate crosswalk
finds 301 market-like rows for 2022-23, none for 2023-24, and 59 for 2024-25
(360 target IDs total); all remain research-only because the quote provenance
contract is absent.

The frozen-first operational rerun is hash-pinned at
`docs/research/reproduction/nhl-2026-12-04/frozen_operational_boundary_rerun_20261204.json`.
Against SQLite SHA-256
`55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`, it
reproduced 558 score rows, 494 quote-linked rows, 441 `PASS`, 21
`RESEARCH_POSITIVE_EV`, 96 `UNSCORED`, and zero production-authorized rows.
The current boundary is verified unchanged; the historical v0.1 registry remains
unavailable and no historical discovery was allowed to alter it.

The daily-export boundary was independently rechecked and pinned at
`docs/research/reproduction/nhl-2026-12-04/daily_export_boundary_recheck_20261204.json`.
The Dec. 3 export has 222 rows and the Dec. 4 provisional export has 72 rows;
both have zero authorized-stake rows and zero populated Adjusted Kelly values.
Their quote statuses remain explicitly unverified/user-pasted, so the research
workstream has not changed daily-betsheet behavior.

The read-only SQLite audit paths now use normalized Windows file URIs. The
full NHL-focused offline suite passes 88/88 tests locally; `python -m gambling
audit` remains integrity-OK with zero foreign-key errors, and the frozen Nov.
11 replay remains unchanged.

On Dec. 5, 2026, the deterministic registry recovery scan was rerun across
both the current repository and the external Gambling workspace. The new
artifact `docs/research/reproduction/nhl-2026-12-04/registry_recovery_both_roots_recheck_20261205.json`
records zero exact frozen-v0.1 payload files and nine reference-only text
mentions. The required physical-game/calendar-block keys and provenance-
complete quote-linked rows remain missing; no later registry, derived workbook,
or text-only mention was substituted, and production authority remains false.

The remote-branch recheck is pinned at
`docs/research/reproduction/nhl-2026-12-04/github_nhl_branch_evidence_recheck_20261205.json`.
Nine known NHL-related branch heads were scanned with complete recursive GitHub
trees. The only quote-like match repeated across branches is the known
`NHL_DAY0_20261112` fixture; Grand Salami matches are code/documentation and the
research branch contains plans/source indexes only. No exact frozen-v0.1 registry
or provenance-complete historical ML/PL/OU quote cohort was found. This is a
read-only negative finding; no evidence was ingested and production authority
remains unchanged.

## December 5 recovery from the Gambling and Sports-Betting projects

The Gambling project's [Cleanup NHL Dataset Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452-gambling/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94)
chat provided the original SportsbookReview reconstruction ZIP. ChatGPT file
search returned the registry workbook and CSV, promotion protocol and ledger
template. The [Continue NHL Model Progress](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452-gambling/c/6ac676b4-1c2c-83e9-a231-0e371361862f)
chat provided the original pre-2023 gap audit. Hash-verified copies are in the
Gambling project under `outputs/NHL_RESEARCH_20261205_RECOVERED/`.

| Recovered file | SHA-256 |
|---|---|
| `NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx` | `552ea4a524f867356219be692defac19c929c901317db7e76da98f50c686f8ce` |
| `NHL_PROSPECTIVE_CHALLENGER_REGISTRY.csv` | `51a7152c44982ed2119e8e457994821b9c2b9c3c5950382f68cefe316c65d9c1` |
| `NHL_PROSPECTIVE_PROMOTION_PROTOCOL.md` | `9410b43782a6c692c2a6dda768849b0f5731a9517bdafcdccb6ab3d1dd9d2a79` |
| `NHL_PROSPECTIVE_EVALUATION_LEDGER_TEMPLATE.csv` | `de78431f2542fc6721a64f94e927689a32c1f696efd5aa4d4ae91d99228c7545` |
| `NHL_PRE2023_MARKET_GAP_AUDIT.csv` | `e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03` |
| `NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip` | `508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2` |

**Registry chronology.** All 12 data rows in the workbook's Registry tab
match the CSV. The protocol identifies `NHL-FROZEN-POST-2025-20261006`, active
on first unseen games after season-end 2025. It registers six outcome/price
tracks, one qualified ML shadow and zero production promotions. The ledger
template has 55 columns and no observations. The historical plan in
[NHL Bet Model Old](https://chatgpt.com/c/6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f)
calls for an unchanged v0.1 replay on 2023–24. Applying the recovered registry
on that season would cross its declared cutoff. The revised filename audit
classifies both recovered files by checksum as the post-2025 release and
requires an independently verified v0.1 checksum for the historical gate.

**Historical market coverage.** The ZIP passes CRC checks and all 12 declared
member hashes match. Its 6,551-game master matches the ML V3 model manifest's
`master_sha256` (`17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8`).
The 28,604 SportsbookReview book-level ML observations have unique model
observation IDs and carry SBR event IDs, selected books, page URLs and page
hashes. The available snapshots are historical opening/latest fields across
six books. The package manifest explicitly reports Bovada unavailable. It
provides reconstruction scripts and normalized observations. The underlying
raw page bodies, acquisition manifest, recorded pregame timestamps and
bookmaker market-side IDs are still missing. Search surfaced the upstream
audited master as a chat attachment whose preview and download failed. The
archived Odds API cohort described in the old chat remains unverified.

| Season | Games | ML pairs | PL pairs | OU pairs |
|---|---:|---:|---:|---:|
| 2022–23 | 1,400 | 1,399 | 300 | 301 |
| 2023–24 | 1,400 | 1,398 | 0 | 0 |
| 2024–25 | 1,398 | 1,398 | 12 | 59 |

These are nonblank market fields from the recovered master. The PL/OU fields
carry the master's legacy/archive provenance. The counts do not establish
book-native, contemporaneous quote eligibility.

**Pre-2023 audit.** The original gap file has 1,009 unique physical games
(952 season-end 2021 and 57 season-end 2022). All join a final result in the
V3 master. The 942 systematic 2021 Over-only flags are confirmed. All 1,005
originally missing Over prices (952 and 53) are still blank in the V3 master.
Earlier partial fields should remain explicit in any reconstruction.

**Verification.** The external Gambling walk-forward CSV matches SHA-256
`6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015`.
`ml_champion_independent_discovery.py --walk-forward <csv>` reproduced
175 hypotheses and zero selections from that separately versioned research
input. `registry_recovery_audit.py <recovery-directory>` found two verified
post-2025 files and zero historical payloads. With temporary files directed
to the writable worktree, `python -m unittest discover -s tests -q` passed
152 tests. `python -m gambling audit` returned integrity OK and zero foreign
key errors. `python -m gambling replay --date 2026-11-11` returned 269 Pass,
11 production-qualified and nine research-positive rows across sports.
Application scoring, quote ingestion and authorization were outside this audit.

### Follow-up on SQLite and NHL betsheet attachments

The live `Sports-Betting/data/gambling.sqlite` and the Dec. 2 backup and
legacy Bovada lines copy each hold 528 offered NHL pregame side rows for
48 event IDs. The quote dates are Nov. 6–12, 2026. The older frozen copy and
the Gambling cross-sport copy each hold 354 rows from Nov. 6–11. Do not add
counts across copies. Read-only SQL against `market_quotes` and `events`
found zero linked NHL games or offered pregame quotes in the July 2022 to
June 2025 target window. The separate Gambling Bovada database has six
Nov. 16–24, 2026 snapshots. The Dec. 3–5 NHL-specific databases contain 2026
results and a Nov. 23 forecast fixture.

In the live database, joining `market_quotes.attempt_id` to
`fetch_attempts` and `fetch_runs` found 174 linked quote rows on 17 event
IDs across Nov. 11–12, with 58 rows for each of ML, PL and OU. All four
referenced local response files matched the stored SHA-256. All 174 rows
had their event, market, outcome and price IDs present in the associated
response JSON and both the quote timestamp and response receipt precede
the joined scheduled start. This subset is a source-backed 2026 cohort.

The four downloaded chat archives passed ZIP CRC checks and are preserved
with the other recovered originals in Gambling. Key findings:

- `NHL_MODEL_CURRENT_AUTHORITATIVE.zip` (SHA-256
  `4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255`):
  74/74 manifest entries match their byte lengths and SHA-256. It contains
  the 156-row `NHL_SEGMENT_CHAMPION_REGISTRY.csv` (SHA-256
  `828b7fb6b7cbf8af5f93e0e1fdb222cbe569ba3275dcbcb698ab6767f9d47ae3`).
  The embedded builder writes those final registry rows for the 2025
  evaluation with training through 2024. The archive also holds the
  14-field post-2025 prospective registry and the separately tagged
  2023–25 walk-forward predictions, including 1,400 2023–24 rows per
  outcome track with fit through season-end 2023 and zero price-track
  rows for that season. The historical v0.1 router identity remains open.
- The same archive resolves the ML V3 `raw_sha256` input
  `79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8`
  to `nhl_validation/data/raw/modern_nhl_schedule.json`, containing 22,002
  schedule/result records. The missing original SportsbookReview page
  bodies and ML V3 scorer hash are separate inputs.
- [NHL Betsheet OLD2](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452-gambling/c/6ac7cf6c-09fc-83e9-a8eb-aa21009499ae)
  yielded two October ZIPs. The joint challenger package (SHA-256
  `8fb161aa46e1892af522a6d63d7fe44571c58f866176b1b861e3b8db30c0b249`)
  lists zero independently timestamp-verified ML or PL quotes in all
  three historical seasons. The validation evidence package (SHA-256
  `0a49e4452b0b32922446cb5e18d808f25b2f09f4280017d8399936b8d2927443`)
  verifies a hash-sealed Oct. 24, 2026 user-provided board registered at
  13:53:48 UTC before the earliest recorded start at 17:00 UTC. Its
  24 matching quote rows have an archive seal. Original sportsbook
  retrieval times and the separate research probabilities are outside
  that seal.
- The Nov. 22 replay package (SHA-256
  `b68f1f86125e806106d4c195403f3f299921cd77364293cc49f62f6e51dfbb31`)
  preserves a Nov. 22, 2026 price board. It documents chat-sourced Bovada
  ML and OU prices with no sportsbook timestamp, alongside
  2026–27 result staging.

Verification used read-only SQLite queries plus `zipfile.testzip` and
SHA-256 checks on archive members and local Bovada response files.
This evidence adds 2026 capture and model lineage. The 2022–25 quote
cohort and historical v0.1 replay remain blocked.

### Follow-up: October 2026 NHL cleanup archive

Recovered `NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip` from the October 5–7, 2026
“Cleanup NHL Dataset Modeling” conversation and preserved a copy outside Git
at `Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED/`. The archive SHA-256 is
`dfb94dd852ab411f81c2bc52288a0dff1205e51d4a2e9d112f8533a6cc6c0d04`; its ZIP
CRC check passed, and all 35 declared member size/hash entries match. The
reproduction manifest is dated 2026-10-06.

The embedded `data/raw/sbr_historical_odds.json` SHA-256 is
`878c961c544c1b291c1f0dae1649e876b42452a4bacfc6ed1d16f40d6edb8a1d`. It has
2,809 game-level records for season-start years 2019–2021. All rows have
nonblank closing ML pairs, closing PL lines/prices on both sides, and one
closing totals line plus one generic totals price field. The JSON has no
retrieval timestamp, sportsbook field, source URL, event ID, quote ID, raw
bookmaker response, normalized market/side/price/line quote rows, or segment
registry member. Its game date is not a quote timestamp, and the single
totals-price field is not evidence of both quoted total sides. It therefore
cannot establish source identity or a qualifying target-season price cohort.

The ZIP supplies an older source dataset and cleanup artifacts; it does not
contain the historical v0.1 registry payload. The exact frozen registry,
bookmaker-linked 2022–25 market-side quotes, and independent source capture
metadata remain missing. Reproduce the file checks and field inventory with
`legacy_sbr_archive_provenance_audit.py`; its hash-pinned report is
`legacy_sbr_archive_provenance_audit_20261205.json`. The same audit verifies
the companion `NHL_MODEL_VALIDATION_AND_REPRODUCTION.zip` (SHA-256
`d826c86bbf0bff66a0d89c03f13a6686c7c2b56d30ce73b3c1b3e02ba51d67e8`): its
CRC passes, its 35 declared member hashes match, and the embedded pooled-model
script hash matches the model manifest. That manifest fits on 2021–22, selects
on 2023, fits final parameters through 2023, calibrates on 2024, and reserves
2025 as holdout. The archive has no registry/router/segment member. It is an
identifiable pooled 2025 research release, not the missing frozen segment v0.1
router. Its model code was not executed during recovery.

Four synthetic offline tests cover source-manifest mismatch, the separation
between file integrity and quote eligibility, and the distinction between a
pooled model manifest and a historical segment registry. No odds were
ingested, no model was rescored, and no production authority changed.

### Pre-2023 result coverage cross-check

The recovered `NHL_PRE2023_MARKET_GAP_AUDIT.csv` is a **market-field gap**
export, not a list of missing final scores. Its 1,009 rows (952 season-end
2021; 57 season-end 2022) have no score columns. A new read-only audit joins
these rows to `data/raw/modern_nhl_schedule.json` in the preserved
`NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip` by exact NHL game ID, then requires exact
away/home abbreviations, final `OFF` state, and nonnegative integer scores.
All 1,009 rows pass; 961 schedule dates match the gap-export date and 48 are
one day later. Date is diagnostic only; it is not used as a join key. The
per-game source URL field is retained in the schedule archive.

The archive contains 952 records for season-start 2020 and 1,400 for
season-start 2021, with final scores present in every row. These cover the
2020-21 and 2021-22 seasons. Their odds fields remain ineligible for a
verified historical quote cohort: the SBR-named JSON has no bookmaker,
retrieval timestamp, source URL, event/market/side quote IDs, or raw
bookmaker response, and its totals data contains only one generic price field.
The pre-2023 gap CSV also labels its SBR attribution as book-unspecified. No
market price was filled or ingested. This result audit verifies outcome
coverage only and does not change quote eligibility, model evaluation, or
production authority.

Reproduce the cross-check by passing the preserved Gambling-folder gap CSV
and archive to
`docs/research/reproduction/nhl-2026-12-04/pre2023_result_coverage_audit.py`.
The audited inputs were gap CSV SHA-256
`e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03`, archive
SHA-256 `dfb94dd852ab411f81c2bc52288a0dff1205e51d4a2e9d112f8533a6cc6c0d04`,
and schedule member SHA-256
`79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8`. The
four regression tests cover exact-ID matching, team mismatches, unfinished or
missing scores, and missing IDs. The source archive and derived 1,009-row
result set remain outside Git.

### Repository and Gambling archive/workbook recovery pass (December 5)

To address the possibility that the frozen registry or historical odds were
stored under another filename or inside an NHL package, the reproducible
`registry_recovery_audit.py` was extended to inspect exact-name payloads,
text references, and workbook sheet names both directly and in supported
archive members. The bounded scan covered the repository and Gambling roots:
143 archive containers scanned (139 readable), 4,456 archive members, nine workbooks with
registry/router-like sheet names (seven NHL-related; two unrelated NFL
workbooks), and one oversized archive member skipped by the 25 MiB member
limit. It recovered zero exact historical v0.1 registry payloads and zero
unverified filename matches. Four archive files were unreadable: three
malformed temporary test fixtures under `nhl-plan-b-local/.test-tmp` and one
malformed duplicate `NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3.zip` under the
Gambling V9 package. These are explicit scan limits; the latter is a later
V3 package copy, not a known historical registry source.

The NHL workbook leads resolve to the later ML V3 `Registry`, the 2025
`Champion_Registry`, and the post-2025 prospective `Registry`. The prospective
CSV/XLSX direct and packaged copies hash to the already identified
`NHL-FROZEN-POST-2025-20261006` release; no workbook sheet-name lead qualifies
as the missing frozen v0.1 payload. Archive member names and text references
are discovery leads only and do not authenticate release identity.

This search expands the earlier filename-only recovery audit. It does not
recursively unpack a malformed nested ZIP, process members larger than the
configured limit, or create market quotes from rendered historical pages.
The quote-cohort gate remains zero eligible rows: the older SBR history has
no contemporaneous book/source/quote identifiers; the saved 2022–23 Bovada
HTML pages omit a verified retrieval time and market-side quote IDs; ML V3
has package-level provenance but lacks raw source snapshots and complete
quote fields; PL has no prices; and all 59 OU prices are timing-unverified.
The pre-2023 market-gap outcomes are complete (1,009/1,009) but do not supply
prices. Exact v0.1 replay and historical segment discovery therefore remain
blocked. No odds, model probabilities, tiers, EV, Kelly, authorization, P&L,
or daily betsheet output were created or changed.

Reproduce the bounded search with:

```powershell
python docs/research/reproduction/nhl-2026-12-04/registry_recovery_audit.py C:\Github\Sports-Betting C:\Users\jberg\Documents\ChatGPT\Gambling
```

Three new offline tests verify nested filename discovery, registry-like
workbook sheet leads, and the rule that nested text mentions are not
payloads. The focused audit suite passed 7/7 tests. This is a recovery audit
only; no model or application behavior changed.
