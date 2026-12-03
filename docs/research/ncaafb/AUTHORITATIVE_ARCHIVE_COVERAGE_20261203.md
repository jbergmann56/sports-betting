# Authoritative archive check for 2023 championship quotes — 2026-12-03

**Result:** The active scoring-history SQLite contains no NCAAFB event, market-quote, or official-result record in the December 2023 conference-championship window. Historical evaluation remains blocked at quote recovery.

## Coverage finding

The supplied 2023 schedule audit identified 10 FBS conference championship candidates. The active authoritative scoring-history database has no NCAAFB events or market quotes from Dec. 1–10, 2023, and no official results in that period. Its NCAAFB events span Nov. 7–22, 2026 only.

| Check | Count / range |
|---|---:|
| Supplied 2023 FBS conference championship candidates | 10 |
| NCAAFB event rows in authoritative DB, Dec. 1–10, 2023 | 0 |
| NCAAFB market quotes attached to events starting Dec. 1–10, 2023 | 0 |
| NCAAFB official result rows in authoritative DB, Dec. 1–10, 2023 | 0 |
| NCAAFB event rows in DB, all available dates | 712 rows; 188 distinct game keys across 14 batches |
| NCAAFB quote rows in DB, all available dates | 4,272 |
| NCAAFB event date span | 2026-11-07 through 2026-11-22 UTC |

```mermaid
xychart-beta
    title "2023 championship candidates vs. archive quote coverage"
    x-axis ["Candidate games", "Archive games in period"]
    y-axis "Games" 0 --> 10
    bar [10, 0]
```

The 2023 schedule and ESPN-era line table still identify all 10 candidate games and numeric spread/total fields, but those numbers do not fill this archive gap: they carry no verified Bovada source, side-price, or quote-time provenance. This active quote database also has no 2023 event rows at all, so there is no source event identity to join to those schedule game IDs.

## Source identity and method

Read-only source: local `GAMBLING_ROLLING_SCORING_HISTORY.sqlite`, SHA-256 `81e559819e43f5f58eda94fd5643e5321375616ccfdb1fca1b4dbc672b4663be`. The source file remains local and was not copied to Git. Whole-database counts at audit time: 60 capture batches, 2,123 events, 12,738 market quotes, 20,478 model scores, and 347 official game results across all sports.

The same date-window event check was repeated against both older local SQLite snapshots; neither contains a 2023 NCAAFB event:

| Snapshot | SHA-256 | NCAAFB event rows in Dec. 1–10, 2023 | All NCAAFB event rows |
|---|---|---:|---:|
| `current_sheet/work/GAMBLING_ROLLING_SCORING_HISTORY.sqlite` | `81e559819e43f5f58eda94fd5643e5321375616ccfdb1fca1b4dbc672b4663be` | 0 | 712 |
| `current_sheet/refreshed/GAMBLING_ROLLING_SCORING_HISTORY.sqlite` | `9504f25ece80f7229c1d88ac6650c85ba662ecefa1b18243f6b2e30486e9d5b9` | 0 | 651 |
| `nov17/history/GAMBLING_ROLLING_SCORING_HISTORY.sqlite` | `9433590465dd06ed8a90774054d241861ede617b38e4f502dd82bd38d2676af7` | 0 | 651 |

To check whether the standalone files omitted an older packaged copy, all nine local rolling-archive ZIPs with embedded SQLite files were scanned. The embedded files reduce to seven distinct database hashes; each was queried read-only for NCAAFB events and quotes joined to games starting Dec. 1–10, 2023. All seven versions returned zero events and zero linked quotes. The raw ZIP/SQLite sources remain local and were not copied to Git.

| Embedded SQLite SHA-256 prefix | ZIP copies | NCAAFB event rows, all dates | Dec. 1–10, 2023 events | Linked quotes for those events |
|---|---:|---:|---:|---:|
| `9504f25ece80` | 1 | 651 | 0 | 0 |
| `0019a11f4383` | 3 | 651 | 0 | 0 |
| `81e559819e43` | 1 | 712 | 0 | 0 |
| `f98aa4822094` | 1 | 585 | 0 | 0 |
| `9433590465dd` | 1 | 651 | 0 | 0 |
| `41db2b7f6f32` | 1 | 585 | 0 | 0 |
| `55e8774b2c28` | 1 | 295 | 0 | 0 |
| **Unique versions / ZIPs scanned** | **7 / 9** | — | **0** | **0** |

The earliest date in these NCAAFB datasets remains Nov. 7, 2026, so the result is consistent across the standalone archives and packaged snapshots checked locally.

Reproduce with Python's SQLite module in read-only mode. For each query below, use `sport='NCAAFB'`:

```sql
SELECT min(start_utc), max(start_utc), count(*)
FROM events WHERE sport='NCAAFB';

SELECT substr(start_utc, 1, 4) AS season,
       count(DISTINCT game_key), count(DISTINCT batch_id)
FROM events WHERE sport='NCAAFB'
GROUP BY season ORDER BY season;

SELECT count(*) FROM events
WHERE sport='NCAAFB'
  AND start_utc >= '2023-12-01' AND start_utc < '2023-12-10';

SELECT count(*) FROM events e
JOIN market_quotes q
  USING (batch_id, sport, event_id)
WHERE e.sport='NCAAFB'
  AND e.start_utc >= '2023-12-01' AND e.start_utc < '2023-12-10';

SELECT count(*) FROM official_game_results
WHERE sport='NCAAFB'
  AND game_date >= '2023-12-01' AND game_date < '2023-12-10';
```

No source data were modified or imported. No score, probability, ROI, or cash P&L was computed from this coverage check.

## Effect on Plan B

B1 conference championship population classification is Partial; the archived historical Champion/Challenger/Shadow comparison cannot be frozen from currently available authoritative quotes. To resume it, recover a timestamped 2023 Bovada quote snapshot and the matching point-in-time feature bundle for the 10 exact games. Bowl/CFP segmentation and current-season Week 12 checks remain separate cohorts.
