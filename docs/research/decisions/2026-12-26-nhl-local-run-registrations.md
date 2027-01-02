# New NHL run registrations in the local project databases

December 26, 2026. Base 1fde92d9bf6fdfce52ea76087b6c83c805fefb37. Compared the live project data directory with the [December 22 shared exchange](2026-12-26-nhl-shared-exchange-coverage.md) to test whether later registrations supplied prospective Day-0 OU V1 and V15 Conditional Count V6 pairs. Open each SQLite file in read-only mode and begin a read transaction. No account or wager tables entered the audit.

| Local file | NHL quotes | Latest captured | NHL scores | Latest scored | NHL run registrations |
|---|---:|---|---:|---|---:|
| history.sqlite | 360 | Nov 11 | 558 | Nov 11 | Table absent |
| gambling.sqlite | 708 | Nov 28 | 558 | Nov 11 | 17 |

The shared snapshot had 10 NHL run registrations. The seven newer local registrations are V11 archives for Dec 14 (one), Dec 15 (one), Dec 16 (two), Dec 17 (two) and Dec 18 (one). The last registration was made Dec 23 at 02:48:19 UTC. Both Dec 16 and Dec 17 have a superseded entry. The registration date cannot serve as forecast issuance. Preserve those editions separately if evaluating V11 historically. All seven are marked RESEARCH and have null input_cutoff_utc. No Day-0/V15 pair for the eleven Dec 22 or eleven Dec 26 games was recovered. The live external_forecast_rows table is empty.

Reproduce by selecting event_id, game_key, quote_captured_utc (or scored_at_utc for model_scores), source_sha256 from the respective table where upper(sport) = 'NHL', ordered by all four selected columns. Compare the 22 official game IDs to the identifiers present, and take minimum and maximum nonempty timestamps. No identifiers matched. Some historical event IDs can use different namespaces, so this check alone would be insufficient; the date bounds and run identities are reported separately. Hashes below are SHA-256 of UTF-8 Python repr of each ordered list of tuples, scoped to these four columns. Both model score projections yielded a2a6c3a968cd4a16578c39f59362ce428080b9e93ea74a4057f996d815be18b1. The history and gambling quote projections yielded 921ec845c947ae54e036a89ff815fd265f3a7655f375153ff544d11c61ed1338 and 4a33958257dd85a43cd2605e253a1e6b173136419a9b265425bd41bf77770b2e.

No eligible forecast or outcome comparison was added. The [enrollment check](2026-12-26-nhl-prospective-enrollment.md) remains current for the examined data. Next distinguish delivery time and supersession in the newly registered V11 archives before using them for independent historical evaluation. The original v0.1 segment dispatch remains outstanding. Ten scoped registry audit tests passed. The database observations derive from the live read-only queries.
