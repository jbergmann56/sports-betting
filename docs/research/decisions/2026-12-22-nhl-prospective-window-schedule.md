# Frozen schedule population for the remaining prospective totals window

December 22 at 05:39 UTC, PR base 9cae5c2. The [registered Day-0 OU V1 versus V15 V6 comparison](2026-12-20-nhl-prospective-ordered-totals.md) requires every regular-season game on 28 league dates. Add 186 distinct future games across the remaining 27 dates to the [first five games](2026-12-20-nhl-dec21-native-totals-schedule.md), yielding 191 scheduled games. The December 22 league date has 11 scheduled, first start 2026-12-23T00:00:00Z. Zero-game dates: 2026-12-23, 2026-12-24, 2026-12-25. Every captured game was FUT. Use the original IDs to reconcile postponements, additions, cancellations and missing forecast pairs. A schedule row establishes eligibility for monitoring only.

[Schedule ledger](../reproduction/nhl-2026-12-04/prospective_totals_dec22_jan17_schedule.csv) SHA-256 5f1bb0af81bcecdbfa7eb1865751c83fcfd30771b81410bf8828721e99dfa082. Four private source files under Gambling/outputs/NHL_WINDOW_SCHEDULE_20261222T053913Z use the query date as filename. Parse gameWeek in each response, keep league dates in the interval and gameType 2. Project date, id, ordered abbreviations, startTimeUTC, gameScheduleState and gameState. Sort by date and id, write UTF-8 with LF. Verify unique dates, unique game IDs, all future starts and all source hashes. Initial Python HTTP request received 403. Timestamped curl requests succeeded.

| Official NHL week | Receipt UTC | Raw SHA-256 |
|---|---|---|
| [2026-12-22](https://api-web.nhle.com/v1/schedule/2026-12-22?check=20261222T053913Z) | 2026-12-22T05:39:13.4741975Z | ff4a87be240220c813d35cec37393fa247f456cda95fcccba1bdbc2647420087 |
| [2026-12-29](https://api-web.nhle.com/v1/schedule/2026-12-29?check=20261222T053913Z) | 2026-12-22T05:39:13.7475785Z | a55c3288f9c00c42fc29728f2bd0c08ece2475689b1ce968e58780570381b059 |
| [2027-01-05](https://api-web.nhle.com/v1/schedule/2027-01-05?check=20261222T053913Z) | 2026-12-22T05:39:13.9991971Z | 9336598f2b4fef309cfbf69e984f86322d32c2bc6b3d559130a716ba8cf79fcb |
| [2027-01-12](https://api-web.nhle.com/v1/schedule/2027-01-12?check=20261222T053914Z) | 2026-12-22T05:39:14.2913792Z | 12a1208ad360638171123df12a6a963faf79c22841de4bb9284c27d76ffff122 |

No outcomes or scores enter this schedule freeze. The primary contrast, four weekly blocks and endpoint remain as registered. Uncertainty, multiplicity and promotion are inapplicable to this population audit. Verification: 34 scoped tests passed using python -m unittest discover -s scripts/research -p "test_nhl*.py" -q. Next track pregame capture against each league date.
