# Oversized rolling-export registry evidence

December 21. Resumed goal, PR #80 base 3784923. Close the four outstanding large CSV member checks from the [two-root recovery audit](2026-12-21-nhl-registry-recheck-workbook-payload.md). Read every byte of each member in the private GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES_20261126.zip (archive SHA-256 a8b5397aafaec8ef9d895f58d4336e3991068dbae32b8a84f42701e293779362). The private workbook JSON was already checked separately. No quote, score or settlement values were used for model evaluation.

| Member in exports/ | Bytes | SHA-256 | Generic registry mentions |
|---|---:|---|---:|
| model_score_outcomes.csv | 41,597,269 | 30c4997a57a0633bb99bc94d44c38f3233048bb9b96244e60da1037682065879 | 1,524 |
| nfl_external_forecasts.csv | 29,615,204 | 6ca51c34f6cffe1cd3eae30842d0594123135f25f8b51c0186d4ef14ad1af4cf | 0 |
| events.csv | 36,486,988 | a47871c3aeafaa7d3309cd833729acd8e954171182120784f40ab992ee9f69fd | 0 |
| model_scores.csv | 44,596,031 | aac74753589ebdddb7867e8391befe3c015fa58d1795c92e9a15e1f862a0e061 | 1,524 |

No member contained any of the five case-insensitive terms nhl_segment_router, prospective_challenger_registry, pl_early_composite, ou_late_over_consensus or v0.1. Parse the two score CSVs by header. Each contains 558 NHL rows, with zero generic registry mentions on NHL rows. Every generic registry mention in both files occurs in the model_health field of an NCAAFB row. The separate external_model_registry.csv contains zero NHL rows. This removes the four oversized CSVs as leads under the known identifiers. Differently named evidence elsewhere remains possible. The complete original NHL v0.1 rules and an independently dated freeze identity remain necessary for unchanged replay and subsequent discovery.

Reproduce by opening the named ZIP via Python zipfile, reading the four named members, hashing their original bytes with SHA-256 and counting each term in the lowercased bytes. Parse each score export with csv.DictReader using utf-8-sig, count rows by sport and count registry text in each field by sport. Verification: python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q passed all ten tests. No holdout, clustering test, performance estimate or release change applies.
