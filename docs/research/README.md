# Research decision and implementation evidence

This area is the durable interface between ChatGPT model evaluation and Claude Code implementation.

- `decisions/`: ChatGPT research proposals, user approval, dataset SHA256, frozen comparison specification.
- `implementations/`: Claude PR/commit hashes, implementation summary, exact tests and outcomes.
- `docs/handoff/RESEARCH_CHANGE_REQUEST_TEMPLATE.md`: template for a research proposal.
- `docs/handoff/RESEARCH_TO_DEVELOPMENT.md`: end-to-end collaboration protocol.

Only small human-readable specifications and safe test fixtures should be committed. Do not store actual betting-account exports, credentials, personal finance details, raw unrestricted data or unverified reports in Git.

A discussion is never evidence that a model was promoted. The model registry and historical status history establish past scoring/authorization, and approved implementations record new release IDs.

## NHL Grand Salami research

- [Research plan](plans/2026-12-03-nhl-grand-salami.md): evidence, prioritized work, paired comparison protocol and promotion gates.
- [Source index](nhl-grand-salami-source-index.json): pinned GitHub commits/blobs, private source digests and actual-store synchronization status.

The NHL code and detailed recovery evidence are pinned to `sport/nhl`; shared modeldata work is on open PRs #21 and #22. These references do not imply integration on `main` or an authorized model release.

- [December 20 paired-cohort readiness checkpoint](decisions/2026-12-20-nhl-gs-paired-cohort-readiness.md): four saved dates audited, zero qualifying prospective rows; December 19 settlement is descriptive only.
