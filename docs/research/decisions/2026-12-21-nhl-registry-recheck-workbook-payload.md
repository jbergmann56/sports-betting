# December 21 frozen registry recovery recheck

PR #80 base 2e8fe80. Fetched both Git remotes. No new NHL branch head supplied rules since the prior check. Ran the existing registry_recovery_audit.py separately on C:/Github/Sports-Betting and the private Documents/ChatGPT/Gambling root. No independently dated historical checksum was supplied. Inspect the separate unverified-candidate and known-later-release categories as well as the verified field.

| Root | Containers | Members | Later-release filename matches | Unverified filename matches | Registry-like sheet findings | Text references |
|---|---:|---:|---:|---:|---:|---:|
| Sports-Betting | 371 | 11,361 | 0 | 0 | 0 | 9 |
| Gambling | 156 | 5,352 | 4 | 0 | 6 | 5 |

The four matches are assigned to known post-2025 fingerprints. A sheet name or reference alone cannot authenticate a historical version. Three unreadable project archives were empty authority.zip files in temporary test directories. One private nested ML V3 ZIP failed the ZIP format check; the separately extracted V3 evidence is discussed in the existing authority overlay audit. Neither root contained a ZIP over 300 MiB. Five eligible archive members in Gambling exceeded the 25 MiB read limit. Four were rolling export CSVs (model_score_outcomes, nfl_external_forecasts, events and model_scores). The fifth was data/workbook_payload.json in NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip.

Read the latter in full as JSON, 28,771,731 bytes, SHA-256 d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b. Its top-level keys include games, ledger, audit, benchmarks, dictionary and validation_details. Case-insensitive byte counts were zero for NHL_SEGMENT_ROUTER, PROSPECTIVE_CHALLENGER_REGISTRY, PL_EARLY_COMPOSITE, OU_LATE_OVER_CONSENSUS, v0.1 and registry. A differently named or differently encoded artifact remains possible. These checks do not establish a historical freeze identity. The original chat records a failed workbook export, and the known prospective workbook belongs to a later release.

Reproduce using the two root arguments separately with docs/research/reproduction/nhl-2026-12-04/registry_recovery_audit.py. For the supplemental check open the named ZIP via Python zipfile, read the member, hash it, json.loads it, and count the terms in the lowercased bytes. Ten focused tests passed with python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q. This is a provenance audit; no probabilities, outcomes or segment holdout were evaluated. Unchanged replay and dependent discovery require the complete original rules and independent evidence dating their freeze.
