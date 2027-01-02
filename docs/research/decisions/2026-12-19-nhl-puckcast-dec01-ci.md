# December 1 PuckCast forecast availability and outcome check

Base 059d6a37880724b9c85feae7c5d4367f2ea8e2bf, PR #80. Could a separately timestamped forecast board be validated against official starts? All 101 listed GitHub Actions artifacts were enumerated. Six had PuckCast certification names. Four contained raw and receipt files only. Two contained identical predictions. The NHL reproducibility artifact contained audit, replay and test logs plus a receipt and Python version. The December 14 native daily receipt records run start, with no completion clock for the forecast file.

Use GitHub artifact IDs 15563098880 and 15564129002, retrieved from the repository Actions artifacts API using the ZIP endpoint. SHA-256 digests are e7b8b9c3ad16920413fc82627a8e3f217914816947b72fd38c2708fd46503fef and f567a5f5eb0b04fc96e6fee82a33a2226804b46b0511acb095449a617dda0987 respectively. Both normalized prediction members have digest fff6525f420419caea50260b7223b7aeb2f9a766037348e9609837f44c9adfa1. The raw publisher response matches receipt digest 25cff07228b5de44b6f5bcfdf6b0ec3db7cebef09e71778314cdfc622315a6e8. PuckCast v2.0 reported a December 1 19:17:25 UTC generation time. Capture occurred December 2 at 02:35:15 and 02:35:22 UTC. GitHub records artifact creation at 02:35:17 and 02:35:23 UTC respectively. Deduplicate by NHL game ID.

Match the nine IDs and start times to the archived NHL December 1 score response (SHA-256 d20c3dd91bcb0d550b456dcad77a713f1cc6c6a5af471081a8727b144d9a8df6 under NHL-Dec03-04/history/receipts/2026-12-01). All nine games were final in that snapshot. Require the artifact to exist before the scheduled start. Six games had started before capture and are excluded. All three retained rows also match the ordered teams, date and final goals in the pinned December 18 results ledger (SHA-256 e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb).

| Game ID | Away at home | Start UTC, Dec 2 | PuckCast home win | Final away–home |
|---|---|---|---:|---|
| 2026020442 | DAL at SEA | 02:40 | .4011 | 4–2 |
| 2026020443 | MIN at ANA | 03:00 | .4113 | 5–4 |
| 2026020444 | VGK at LAK | 03:00 | .4553 | 3–4 |

Score one home probability per game. Mean binary Brier was .208916 versus .250000 for a symmetric baseline. Mean natural-log loss was .609766 versus .693147. All three games belong to one date in the same calendar week as the earlier December 3–5 comparison. The date is distinct but adds no independent week. No reliable calendar-block interval, fitting or multiple-testing claim applies. A filename search in the local outputs for December 1 NHL CSV/XLSX releases yielded no native forecast file for pairing. Keep these three publisher-only observations separate from the 28 paired games. No change to authority, sizing or tiers.

Reproduce by extracting the two prediction members and receipts, checking the hashes, joining the official response by game ID, and applying the earlier artifact creation timestamp as cutoff. Squared probability error and negative log probability of the observed winner reproduce the scores above. All 24 NHL research tests passed. Previously documented broader-suite exceptions remain open. Next look for a native December 1 forecast with a delivery receipt or hosted artifact predating the three starts.
