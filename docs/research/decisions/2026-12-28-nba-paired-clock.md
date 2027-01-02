# December 28 NBA paired clock decision • MOD-01 and N28-04

Manual addendum to the [champion review](../nba/manual-20261228/CHAMPION_REVIEW.md). Same snapshot, no extra games. The reason for the December 15 completion discrepancy is resolved. The board wrapper passes its start clock through finish and archival sealing. Do not use either field as an independent completion timestamp. No evidence here establishes late scoring.

On the [pinned snapshot](../nba/manual-20261228/CAPTURE_PROTOCOL.md), query the same 36 LIVE run IDs as [the paired audit](../../../scripts/research/nba_december_pairs.py), join md_run_inputs to the ordered chunks for manifest.json and run_archive.json, verify both SHA-256 values per run and compare started_utc, finished_utc and sealed_utc. All 36 triplets are equal. All manifests list no uncommitted changes. Inspected four source files for each of 12 producing commits. Each contains the same clock flow. At the first version for December 15 see gambling/pipeline/nba_run.py lines 57 and 78 (now=started), nba.py lines 412–413 (finish and seal with now), common.py line 127 and run_archive.py line 147 (both reuse now).

|Producer source|Runs|
|---|---:|
|[af996cc7](https://github.com/jbergmann56/sports-betting/tree/af996cc77c9d4fdae38a565a643c467db8ebc4fb/gambling/pipeline)|9|
|[4ef94f5e](https://github.com/jbergmann56/sports-betting/tree/4ef94f5ee186eed3a9880071a36a097c1d56bffc/gambling/pipeline)|5|
|[895bb76a](https://github.com/jbergmann56/sports-betting/tree/895bb76ae4a3e09e01b4620641457542437c1560/gambling/pipeline)|4|
|[7f894929](https://github.com/jbergmann56/sports-betting/tree/7f8949295122015ba2920f5c65b0cfa73644b52f/gambling/pipeline)|4|
|[9bd4d556](https://github.com/jbergmann56/sports-betting/tree/9bd4d55658451bca00add9b28e423342106b3181/gambling/pipeline)|3|
|[032b717c](https://github.com/jbergmann56/sports-betting/tree/032b717c781c41773c523a7a959affb40b0fad12/gambling/pipeline)|2|
|[f00744de](https://github.com/jbergmann56/sports-betting/tree/f00744de6dff9c460063c737c1ec38bf538a8a22/gambling/pipeline)|2|
|[3423ac23](https://github.com/jbergmann56/sports-betting/tree/3423ac2380c93182bc2c64e5d85b06f99c2dfe21/gambling/pipeline)|2|
|[438ce49c](https://github.com/jbergmann56/sports-betting/tree/438ce49c52cd189a8bf6447af5fdcebf47d0ebe2/gambling/pipeline)|2|
|[befb5c11](https://github.com/jbergmann56/sports-betting/tree/befb5c117e0f56fe152ce649cfd2a35a68b751b7/gambling/pipeline)|1|
|[0a14762a](https://github.com/jbergmann56/sports-betting/tree/0a14762aa0912753a307c6eea913eb6d8bb42c7e/gambling/pipeline)|1|
|[53cf0054](https://github.com/jbergmann56/sports-betting/tree/53cf0054415319d3cb690dd088014b8ba4bb61ef/gambling/pipeline)|1|

The 93/93 pre-tip registrations are a promising separate witness. All 93 have receipt metadata and none have a complete provider body set in the model-data store. Retain the 89 new finals as retrospective, 4 pending, 154 graded across separate capture cohorts and zero certified. No release or operational change. Both earlier protocols and all restrictions persist.

Next scheduled step supersedes the first-source inspection in the previous handoff. Verify the first December 15 pair's forecast bytes against the original sealed archive, independent file registration and source-attempt response body. Predeclare acceptable independent time evidence for future cohorts before opening outcomes. Do not repeat the 12-version clock source check. Keep original training/selection and feature availability open. Preserve the side pane and previous night summary.
