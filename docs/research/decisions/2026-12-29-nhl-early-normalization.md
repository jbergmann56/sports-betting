# Seven missing pairs of normalized historical moneyline probabilities

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at b6e60d7d8c7ce151bca5fc78e59063520cbca13c · [Run and verification](2026-12-29-nhl-gs-handicap-results.md)

**Seven V3 and V13 records had verified closing prices on both teams but empty market probabilities.** The [new research supplement](../reproduction/nhl-2026-12-04/earlier_ml_derived.csv) gives the exact normalized fractions, decimal values and source references. Six are Seattle regular-season games from 2021–22. One is Islanders at Tampa Bay on June 25, 2021 in the playoffs. All seven are bookmaker-unspecified, with no pregame capture timestamp. Neither a frozen input nor an authorization was edited.

## Chain of evidence

Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model](2026-12-29-nhl-original-training-sources.md). Compared both team schedules against V13 for **all 2,353 games** ending in 2021 and 2022. Required ordered teams, date, scheduled UTC start, regular/playoff identity and exact scores from both official club records. All matched. The [63 original receipts](../reproduction/nhl-2026-12-04/pre2023_official_schedule_manifest.json) cover 2,180 regular and 173 playoff games. No missing or changed result.

Rebuilt the [1,086-field audit](2026-12-29-nhl-gap-editions.md) and rechecked V3 against V13 on identity, price fields, source, snapshot, eligibility, audit status and both stored normalized probabilities. Of 2,353 games, 2,343 already had normalized pairs matching the two prices within 5.01 × 10⁻¹¹. Seven additional games had both prices in the later cleanup but lacked both probabilities. Three remained blocked. [Counts by source, season, type and disposition](../reproduction/nhl-2026-12-04/earlier_ml_counts.csv).

For each of the seven required both original price cells to have been missing, later status directly_recovered, a matching source row and extract index, the raw closing ML on each side, and matching final scores and prices in the [publisher sheet](2026-12-22-nhl-ten-gap-publisher-ml.md). Used the [original archived spreadsheets and receipt hashes](../reproduction/nhl-2026-12-04/sbro_publisher_manifest.json). The publisher sheet and republished extract may share one source. They do not establish independent bookmaker observations.

Compute each implied price as 100/(100+a) for positive American odds a or |a|/(100+|a|) for negative a. Divide each by the sum of the two implied prices. For example Seattle +205 at Vegas −230 gives 660/2063 and 1403/2063. This is market normalization only. No model prediction or vig-free probability was inserted into a historical model.

Two publisher finals conflict with the official results, Montreal at Toronto on January 13 and Toronto at Vancouver on March 4, 2021. Montreal at Tampa Bay on July 7, 2021 has a malformed original archive record. Keep all three quarantined. Preserve the 1,086 blanks in the original release and the 57 later observed fields already accounted for separately. The seven calculations add **zero** new quotes, bookmaker IDs, receipts or qualifying replay games.

## Season coverage for the next test

Six dates with one absent Seattle normalization each account for 36 regular games. Requiring complete dates with stored normalized values leaves 1,276 games on 183 dates in 2021–22. Including these six separately derived pairs permits a diagnostic on 1,312 games and 189 dates. The playoff pair is excluded. Of 1,312 regular pairs, 1,259 are workbook prices with unknown capture time, 52 are closing pairs with unspecified bookmaker and one is from the dated multi-book selection. No evidence that these prices were jointly available before the first start. The V3 and V13 masters both end with season-end 2025. No 2025–26 cohort is implied.

## Registry evidence

The first catalog check deliberately stopped when the [original 411-file fingerprint](2026-12-26-nhl-live-catalog-registry-search.md) differed from the current selection. Restricting the original group to registrations before December 29 reproduced its fingerprint 99104af094e369df9cd3cafc575e60bd5d737f13e983e3ad0b1ec987b3e34d25. A separate 41-file addition through 13:13:54.025243 UTC has fingerprint 715d8df1b6c51c1b57eb2a3fa72a75bc166540806eccf90dc7df896c45899262. Forty were inputs to the December 29 V11 research run and one was its separately registered state file. Two more inputs to that run were already in the older group.

The [read-only search](../reproduction/nhl-2026-12-04/october_named_sources.py) verified 38,959,211 bytes against source lengths, chunk order, counts and SHA-256. Searched all [nine literal stems](2026-12-29-nhl-version-mentions.md) plus SEGMENT_ROUTER in UTF-8 and both UTF-16 byte orders. [Zero matching files](../reproduction/nhl-2026-12-04/october_named_sources.csv) among 401 internal and 51 public-market sources. No search of private wager records. A fresh Drive revision listing returned 68 entries beginning October 25, 2022, no earlier than the [previous October 24 evidence](2026-12-29-nhl-october-drive-fields.md). Literal searches cannot exclude renamed, encoded or inaccessible files.

## Reproduction

Run [python earlier_ml.py](../reproduction/nhl-2026-12-04/earlier_ml.py) and python october_named_sources.py from docs/research/reproduction/nhl-2026-12-04 with the prior private archives and read-only catalog. The first normalization run stopped because raw_field is a column label. The revised verification resolves that label in the pinned raw extract and reads the price there. Both outputs and the catalog ledger then repeated by hash.

| Artifact | SHA-256 |
|---|---|
| Archived closing-price extract | 878c961c544c1b291c1f0dae1649e876b42452a4bacfc6ed1d16f40d6edb8a1d |
| Gap comparison ledger | a45fa4a9122634d4e2f923b816ee40b80a79f7b5871f0d1eab5c1f319a12c3ac |
| Official receipts | 04f977e312b96b2eacb3a87c7de1f3e6b376638502388c2841e65378b11c4a59 |
| Publisher manifest | 65c602495e10ffa56e983aede58dc7705c7c5f98e4f1fd2dd2de31d1478b63ec |
| Derived pairs | 7de1a2b7261312549e5b2457e2ed86e2ddfa841f48e50e4a702f9465a955224d |
| Coverage | ed6eb94f2f04bdb068a1d6166870ff55fed2bcec5cf915d5c98fb6058680e4ce |
| Source search | 953de40c8c6b94d61c18a15d465f897277f8f781a53ea9481720d593cd1ded7d |
