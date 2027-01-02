# April 14, 2025 full-slate Bovada recovery

Base 11b98e6d77d215de76cb66fad51244bb4b09c3e4. Four dated CDX probes of www.bovada.lv/services/sports/event/* covered the four days immediately preceding each outstanding slate cutoff, inclusive of the lower bound and ending one second before the first scheduled start. HTTP 200 index record counts for December 8 2023, January 5 2024, May 16 2024 and April 14 2025 were 27, 42, 6 and 22 respectively. In the first two windows the retained pregame NHL coupons omitted the target matchups. The May window contained baseball and player-props schedule URLs. Those three slates remain partial.

In the April window the earlier four-event multisport coupon omitted LAK–EDM and SJS–VAN. A different hockey-wide pregame coupon returned all six scheduled games including both targets. The [archived raw response](https://web.archive.org/web/20250414070609id_/https://www.bovada.lv/services/sports/event/coupon/events/A/description/hockey?marketFilterId=def&preMatchOnly=true&eventsLimit=50&lang=en) was captured at 07:06:09 UTC April 14, 2025 and retrieved at 05:11:24.528139 UTC December 22, 2026. First scheduled start was 23:00 UTC April 14. Body bytes reproduce CDX base32 SHA-1 AFIV7L5MNDD3PUPZPKRWHI4SB5BT2SYQ and SHA-256 343a323da49096cf1f48e25005cdb98fd3c0c2288650c6ce45b5d939f0f5ad70. The [36-side supplement](../reproduction/nhl-2026-12-04/april14_2025_complete_bovada_sides.csv) retains the original URL, both timestamps, digest, official ID, book event ID, market/outcome/price IDs, side, handicap and American price. All six distinct game boards were verified against the same body.

| Coverage | Frozen v4 | With April supplement |
|---|---:|---:|
| Distinct games with paired ML/PL/OU | 203 | 205 |
| Complete league dates before first scheduled start | 27 | 28 |
| Games on complete dates | 149 | 155 |
| Distinct game-market sides on complete dates | 894 | 930 |

Four April games overlap previous observations. Count them once by game when reporting coverage. Preserve both editions at their actual capture times. Historical recovery targets still missing across the previously identified partial dates fall from 121 to 119. The 678-date denominator is unchanged. No model forecasts, results, or segment scores were inspected for this recovery. The pre-evaluation v0.1 release and native quote-matched forecasts remain outstanding.

## Reproduction

Private Gambling/outputs/NHL_FOUR_TARGET_CDX_20261222T051104Z contains the four complete CDX responses, audit.json with exact request URLs, per-request times, digests and retained-body inventories, and april-hockey.body. Match NHL events by ordered teams on the league schedule. Select Game Lines for the main full-game ML/PL/Total markets and verify six unique sides per game. Feed the resulting ledger and private directory to verify() in wayback_v4_verify_raw.py; the replay returned one body, zero gzip bodies, 36 verified sides. Compare the replay to the public supplement SHA-256 fe1599de880a82dfcc0069837b5003e7c68fd7480e310a5a9b66ba0a1585b348 (LF). The public fixture checks schedule membership, sides, distinct price IDs and capture identity. All 33 NHL research tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
