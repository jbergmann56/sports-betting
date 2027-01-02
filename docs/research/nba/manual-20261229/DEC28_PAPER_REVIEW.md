**Current resolution — 12/29/2026, 07:00:24 Central:** the executor recovered after the recorded interruption. Exact GitHub bytes were copied and hash-verified before execution; all four bounded repeat outputs matched prior authorities. Byte-exact post-publication repeat is now **VERIFIED**, with no new games/control credit. Earlier failed-to-return probes remain historical, not retroactive passes. [Recovery evidence](https://github.com/jbergmann56/sports-betting/blob/1b5425df67469fb6600b05f3ddb0ebd2d83cbb7b/docs/research/nba/manual-20261229/EXACT_BYTE_RECOVERY_REVIEW.md).

# December 28 supplemental paper-return endpoint

Manual follow-up recorded **12/29/2026, 06:32:36 America/Chicago**, after [night20261228's close](https://github.com/jbergmann56/sports-betting/blob/1f11f18b12adb00a0d2583f70d52afbdc71177f3/docs/research/nba/night-20261228/CLOSE_0600.md). Not another scheduled slot or new game cohort. [Endpoint plan](DEC28_PAPER_PLAN.md) at 1d81cc929c65203dafe2f2620f5b15fd9a4c7736 preceded source qualification and return calculations. It was recorded **after the four outcomes were known**, so this endpoint is retrospective and selected for investigation after outcomes, not prospective validation.

## Objective and hypothesis

MOD-02–05: determine whether original archived market outputs and pregame quote contracts for the four December 28 games support a reproducible **fixed EV > 0** hypothetical return diagnostic. R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains the baseline, R3 NBA_AUTHORITATIVE_R3_20261029 the challenger, and NBA_V3_FULL_MARKET_20261122 a separate probability sidecar. No new threshold, scoring, fit, tier, allocation or sizing rule.

The previous 89-game paper study is the method baseline, not a pooled comparison. This iteration does not rerun its grades or the earlier65 capture games, 93-pair source audit, historical attribution or four-game structural model metrics.

## Exact sources and eligible population

Use only existing private snapshot SHA256 cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056 and selected run **NBA_LIVE_20261228T130346Z_2026-12-28**. The endpoint population is all **49 archived full-market rows** across the same four games:48broad rows (2releases ×3markets ×2sides ×4games) and1R4original SpreadB row. **24 capture quotes** represent the physical contracts. Each frozen forecastCSV has12rows; no forecasts were rescored.

| Artifact | SHA256 | Bytes |
|---|---|---:|
|fullmarket.csv|2aa89da73fd605e49d9805abd15dc5c99576b3ab7b18ecb8f9546d7e3256311e|98,989|
|inputs/capture_quotes.csv|2d6b3f8f0e5b69750ce4bf09e559037aabd4d93c0a03d1ee0b66041c7d656278|6,424|
|forecasts.csv, R4|b71446aed7fbccafbb425a9500746eea6d3e51b73b12c23053f29d8f714a8098|6,549|
|forecasts_r3.csv|0cd3be2e3f36d222e7e3ff34dc7b42974819b30c1ad0913801586de2f45621f6|6,248|
|manifest.json|9aeebb27d6b25642767415e54eb9cd0c0f92ed163a7f5a5dbe11592eb5160a03|8,892|
|run_archive.json|eeafe5e3f32b6edb9dd0ef3d2e08ecd4c169ac41eebdd95a96fde2f0d9871b9c|6,986|

All six artifact pins matched the saved selected-run references and original archive. The original manifest directly pins the fullmarket output and frozen V3 code/config. Only whitelisted model/contract fields were analyzed; cash/account/exposure/sizing columns present in that report were ignored and not published. No account database bodies or new operational files were queried.

Four-game identities/tips come from the prior selection50edc0cd155c9a366c04981a1e0453e79688c000. Reused final-feed source01631c76f15a0ca579fc1e3e838484a85aa6e65b has SHA a9641602f4b1032da7efa57240a6a1819320ba4abb867bd46e6416aa90317537 and class **NBA_RESULTS_TOOL_FEED_SUPPLEMENT**. No new final query. Original ESPN final bodies/IDs remain unavailable; source joins retain exactdate/teams/uniquetip,not an unsupportedprovider-ID equivalence.

## Source qualification and chronology

Every market row matched a unique captured event/price/side/line/odds/as-of contract. All24quotes were offered pregame, nonlive and physical. Each game maps to one unique provider event, while ESPN pregame IDs use a distinct namespace. Probability vectors sum to1, and stored EV matches p_win × net_odds − p_loss within1e-8. The original-tier row's tier, odds and probability match its frozen forecast. No duplicate contracts or opposing positive sides were admitted within a model/basis/game/market.

Original input cutoff12:59:52UTC, R4freeze13:03:51.069913/R3freeze13:03:55.530579 onDec28; history throughDec27. The fullmarket body registered at **13:04:02.107889UTC**, after both freezes and before allfour scheduled tips (Dec29 00:30–03:30UTC). Quote as-of precedes the row's recorded marker.

**Scored UTC is13:03:46UTC on every row, before model freezes.** Manifest finish/seal also reuse the start clock. These are recorded start markers, not independent scoring-completion witnesses. This is the already known start-clock reuse pattern applied explicitly to this endpoint. Pre-tip byte registration/pins support descriptive use; they do not prove original training disjointness, provider-clock truth or untouched validation.

[Executed source admission](DEC28_PAPER_SOURCE_ADMISSION.json) was saved at 0ee92339497b46ea9f00a258704412e8ae7e9d17 **before return metrics**. Its canonical digest2c514e668bcb79b56118dfb077657d63a8c62f33c8bab7ce9ea88bcbf18c89f0 is pinned in the evaluator; no caller PASS override. The private49-row normalized input SHA is **a38ad30d010da00c345d3084f782f6e6dc485b4dedc419919dce59251838ff1e**. It contains no account fields and stays outside Git.

## Methods and numerical results

Include every source-qualified row; apply the existing strict **EV > 0** rule without tuning. **46rows were nonpositive;3portfolio entries qualified.** Deduplicate by release/basis/game/market/side/line. Keep portfolios separate because model/basis selections overlap.

Assume exactly **$100 hypothetical risk per selected contract**. American-odds win payoff, loss−$100, push net0 with push risk retained in the denominator. No fills, commissions, slippage or actual stake/cash inference.

| Separate portfolio | Available rows | Selected | W–L–P | Expected paper net | Realized paper net | Hypothetical ROI |
|---|---:|---:|---|---:|---:|---:|
|R3 / BROAD_V3 / Spread|8|1|1–0–0|$0.18|$95.24|95.24%|
|R4 / BROAD_V3 / Spread|8|1|1–0–0|$3.88|$95.24|95.24%|
|R4 / ORIGINAL_TIER / SpreadB|1|1|1–0–0|$6.14|$95.24|95.24%|
|R3 / BROAD_V3 / Moneyline|8|0|—|Unavailable|Unavailable|Unavailable|
|R4 / BROAD_V3 / Moneyline|8|0|—|Unavailable|Unavailable|Unavailable|
|R3 / BROAD_V3 / Total|8|0|—|Unavailable|Unavailable|Unavailable|
|R4 / BROAD_V3 / Total|8|0|—|Unavailable|Unavailable|Unavailable|

**The three entries are the same underlying spread contract in one game, not three independent wins.** Never sum their paper profits as a combined portfolio or claimN=3independent bets. R3 and R4 broad observed paper returns tie; different stored probability estimates yield expected net differences, not a causal forecasting comparison.

One slate date/week and one selected unique contract support **no meaningful clustered interval or profitability winner**. No original R3tier row or original moneyline/total tier signal was present; absent signals are not losses or zero-ROI samples. Four games remain one existing supplemental cohort, not additional model-validation credit.

## Tests, failures and reproducibility

[Code](../../../../scripts/research/nba_dec28_paper_supplement.py) finalcommit 49f20df04cb85a50f3ac2abe7fd50af02dd1c290; GitHub-byte SHA256 fa351bac162f40dec5992a0e408e9887630ea61e617eaebe38c48c09edb75b62; executed repeat-cache SHA256 55e473949e024beb3ee3e9c21546508c33f0cee2e3bac7554b2914f2b26ef451. Run qualify and controls with the six private pinned files plus saved selection/registration metadata; evaluate uses the private normalized input, exact published admission and unchanged final-feed bytes.

- **22 new source rejection controls** passed, covering quote contracts/status/clocks, probabilities/EV, manifests, releases, original-tier matching, duplicate contracts and namespaces.
- **3 bound-input rejections** passed for altered normalized bytes, admission and final-feed bytes.
- **8 settlement regressions** passed for this newly integrated endpoint; these are existing rule checks, not eight new research cohorts.
- **3 independent rational-arithmetic settlement checks** matched the three overlapping portfolio views.
- The GitHub-derived repeat cache reproduced qualification, controls and return results, but contained one additional trailing LF. A byte-exact GitHub-file repeat is unverified. The overlap-count addition changed no prior endpoint metrics. Repeats are reproducibility, not extra tests/games.

Draft attempts rejected two unsupported schema assumptions: long database run ID versus short manifest ID, and provider-ID equality with ESPN ID. Exact source fields justified explicit namespace mappings; no evidence requirement was waived. A draft mutation targeted a broad row rather than the original-tier row and was corrected before the final22-control pass. A temporary extra trailing newline in the local copy of final evidence was removed only after confirming that removal restored the existing pinned bytes. None of these failed/draft attempts is claimed as a pass or new source evidence.

[Safe results](DEC28_PAPER_RESULTS.json) at 54bfc94b22e053f01614ad1ada6a5ba0406b8024 contain aggregates, source pins and tests, not raw private rows. No old65/89cohort/paper grades or full93source audit ran.

## Decision, status and next action

This adds a reproducible retrospective paper endpoint to MOD-02/03 coverage; **no reliable profitability or promotion decision is supported**. MOD-05 still has no qualifying total-return sample here. The known-outcome analysis plan, tiny dependent selection and incomplete original execution/availability proof prevent independent inference. No new error/calibration metrics were computed. Actual cash P&L, executable-price proof and Kelly results remain unavailable.

Current samples unchanged: **158 unique retrospective captures =65+89+4, unpooled;2,632historicalpairs separate;0certifieduntouched**. No newgames/finals, no refit/scoring/promotion/threshold/registry/runtime/capture/tier/sizingorPlanAchange. Frozen R3/R4/V3 remain intact.

Full39status:0complete/1inprogress/7partial/31pending. MOD-01inprogress;MOD-02–05/MOD-07–08/FEAT-01partial;MOD-06/MOD-09,FEAT-02–11,EXT-01–10,SIZE-01–09pending. The completed night remains8/9verifiedresearchcheckpoints with2AMunverified;thismanualwork addsnoslot. Lastactualsourceinventory remains6AM,no newmetadata scanclaimed.

Next advance original executed fit/selection/nested provenance and authenticated actual prospective admissions before outcomes. No further threshold fitting or repeated tiny-cohort exploration is justified by these results. Reconcile later primary finals without recountingthefour. Update samePage/manualnotes/handoff while preservingtheclosednight andall39tasks;existinggoal/jobactive.


## Source-byte correction after executor disconnection

[Verified correction](https://github.com/jbergmann56/sports-betting/blob/13168c651905536baddad6f3c0e4c22a36a9c9e5/docs/research/nba/manual-20261229/SOURCE_BYTE_TRANSPORT_CORRECTION.md) distinguishes exact GitHub bytes from the executed cache's one extra trailing LF. Completed result objects are unchanged; byte-exact execution remains unverified. The executor subsequently reported offline, and a brief connection probe yielded no result. No post-disconnection local analysis or retry pass is claimed. On recovery restore exact fetched bytes/hash and repeat only these newly affected checks, justified by this byte-identity finding. Do not rerun old cohorts or count tests/games again.


## Dated recovery resolution

The recovery above closes REC-01 only. Original fit/selection/nested/availability and actual prospective gates remain open; all39formalstatuses and sample counts are unchanged. The old newline-cache checksums/blocked attempts remain evidence of what happened then. No programmatic goal stop was issued; external recovery restored meaningful work. Do not repeat the now verified bounded checks without another changed input or new failure.
