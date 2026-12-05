# Standing model-analysis reporting setting

User requirement, recorded December 4, 2026. Applies to all sports and all
model improvements, model analysis, performance attribution, calibration,
validation, feature research, portfolio/sizing research and promotion reviews.
Applies after every manual, scheduled and overnight run, including blocked,
failed and no-change runs.

**Detail level: comprehensive. Full plan/status after every run: enabled.**

Each run report must contain:
1. Objective and testable hypothesis; identify the step actually performed.
2. Exact data/artifact identities, hashes when verified, population,
   inclusion/exclusion rules, coverage and point-in-time availability.
3. Model family, frozen release/candidate version, features and quote/feature
   cutoffs; mark unavailable identities explicitly.
4. Method, transformation/fitting choices, comparator, chronological split and
   leakage controls appropriate to the work.
5. Quantitative results and sample size, with before/after comparisons on the
   same contracts. Use tables/charts when they clarify the result.
6. Uncertainty, calibration, stability, missing evidence and limitations.
7. Decision and practical implication. Distinguish numerical correctness,
   retrospective diagnostics, out-of-sample validation, prospective evidence,
   hypothetical returns and actual reconciled account returns.
8. Exact next task, dependencies and actionable blocker.
9. The full current research plan with every workstream's status, completed
   substeps and outstanding requirements; explain any changed status.
10. Reproducible code/report/commit links and verification actually performed.

For metadata discovery or a blocked run, report acquisition/coverage counts and
the missing input; mark performance as not computed. Do not repeat old metrics
as new results or count overlapping archives/refreshes as independent games.
Clearly label carried-forward findings and source-reported test results.

Persist the report and checkpoint in the relevant research branch. Inspect the
latest checkpoint before resuming. A repeated check with unchanged evidence is
not a model improvement; when independent work is exhausted, surface the exact
input needed. Do not create additional synthetic guards just to show activity.

This setting governs reporting. It does not authorize a model promotion,
operational probability/tier/allocation change, account ingestion, new schedule,
or a claim that an unobserved run executed. Existing task schedules and
enablement remain as configured.
