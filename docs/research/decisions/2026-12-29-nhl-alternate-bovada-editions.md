# Alternate Bovada snapshots and original NHL totals evidence

December 29, 2026, 12:23–12:35 a.m. Central. PR #80 base 37cc9e3ac5525590448f13ed019143aaddcfa8a2. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Recovered 32 additional six-sided observations for 25 existing games.** Across all editions, 20 physical games now have a Bovada total and both prices equal to an original workbook forecast contract. Twelve meet the historical input timing screen. All 20 still lack a verified workbook capture time and pre-quote forecast receipt. Zero new games qualify for frozen replay.

## Coverage and provenance

Used the [Gambling project conversation map](2026-12-29-nhl-original-training-sources.md) to distinguish the original workbook, later V3 SportsbookReview repairs and archived Bovada quotes. Reviewed the cleanup thread's bookmaker limitation and the prior model and progress threads' instructions on cohort roles and chronology. The [original selected boards](2026-12-29-nhl-selected-game-boards.md) and [232-edition inventory](2026-12-22-nhl-all-edition-market-references.md) remain immutable. The new ledger is a separate inventory. Scheduled dates span October 20, 2022 through June 4, 2025.

| Season | Physical games | Previously indexed editions | Added editions | All editions |
|---|---:|---:|---:|---:|
| 2022–23 | 21 | 21 | 0 | 21 |
| 2023–24 | 93 | 95 | 2 | 97 |
| 2024–25 | 104 | 116 | 30 | 146 |
| Total | 218 | 232 | 32 | 264 |

Reopened all 38 previously verified responses. Enumerating NHL competition 23142 directly found 13 additional boards with known event IDs. A link-only search would also have missed two previously indexed listings lacking links. The local Wayback coupon cache supplied a separate October 9 response with 19 more pregame boards. Replayed the [exact archived URL](https://web.archive.org/web/20241009134022id_/https://www.bovada.lv/services/sports/event/coupon/events/A/description/) at 06:27:02.843249–06:27:15.495572 UTC December 29. The 7,943,702 bytes matched the previously saved response, CDX digest DFUDG4CAGYHQHPZZHM4LCIBZSFCN4TOM and SHA-256 8a62c5f7f9be3a4b075f44fcb02ed522e4f4a2f06136f354c4f0df0953006a55. Its historic capture was 13:40:22 UTC October 9, 2024. Five other candidate bodies in this cache contained 18 live NHL events, excluded.

Require a nonlive upcoming game, game-level main period, open market and both open outcomes, signed complementary puck lines, common total, exact competitor orientation, event, market, outcome and price IDs. Use the original event-to-game mappings. Verify names, start within one hour of league schedule, capture before book start and original cutoff. Preserve the earliest game deadline on complete slates and individual deadlines on partial dates. Four previous alternatives had a different event ID from the selected edition. Retain each actual ID. The [Detroit start change](https://www.nhl.com/redwings/news/red-wings-announce-updated-start-time-to-8-00-pm-for-opening-night-on-thursday-oct-10-vs-penguins-at-little-caesars-arena) accounts for the October 10 Pittsburgh–Detroit schedule discrepancy. The older book start remains in the ledger.

One additional six-sided listing, Chicago at Buffalo event 12834526, was [postponed](https://www.nhl.com/news/chicago-buffalo-game-postponed-to-january-18). Its original date and event differ from the rescheduled game’s event 12931830. Keep all six sides in the blocked ledger only. No historical substitute or settlement inference.

All 39 included bodies have individual retrieval receipts, capture timestamps, source URLs and hashes. There are 792 two-sided market observations and 1,584 sides. Across 1,320 event/market/outcome identities, 204 recur and 110 vary in handicap or price. Of 1,468 distinct price IDs, 106 recur with identical terms. Retain the full capture key for each observation. No new dates or original pre-2023 field fills resulted.

## Timing and forecast comparisons

All 46 alternatives precede their corresponding selected snapshots. Reapply both teams’ previous-game clocks and the archived strength regime. For current-season strength, check preceding league-date regular-season inputs starting within 24 hours of capture or later. Assume older starts finished within 24 hours. Require the entire official end minute to have elapsed. The 21 reports were retrieved and hashed separately. Prior-strength cases remain subject to season initialization. Completion time cannot establish publication or forecast delivery.

- **36 of 46 alternatives across 23 games** passed both screens. Eight had unfinished team history. The two earlier January 17, 2024 listings depended on eight unfinished league games each. Seven of the ten failures also failed at the selected capture. No earlier quote rescued a failed selected game.
- Structural side and line comparisons identified four extra matches across three games. Winnipeg at Edmonton had Over 6.5 instead of 6. Colorado at Vegas had home −1.5 instead of +1.5 in two earlier captures. Dallas at Nashville also had home −1.5 instead of +1.5. One Calgary at Vancouver capture lost a totals match. These are separate time observations. Preserve the original 343 common structural matches and 256 on 23 complete dates.
- Independently regenerated all 28 available original price-specific tracks. No earlier pair matched both later V3 moneyline prices. Original price-track matches were exclusively totals. The 46 alternative boards included 24 such matches. Across selected and alternative editions there are 34 observations of 20 distinct games, all in the original 2024–25 holdout. No outcomes were opened for scoring.

| Original totals comparison | Distinct games with line and both prices | Also clear input timing | Verified issuance |
|---|---:|---:|---:|
| Selected only | 10 | 4 | 0 |
| Additional distinct games | 10 | 8 | 0 |
| Union of editions | 20 | 12 | 0 |

The eight additional clock-qualified leads are games 2024020006, 0008, 0009, 0010, 0012, 0016, 0017 and 0018, all with prefix 202402. Workbook rows 2599–2618 confirm all 20 dates, ordered teams, lines and prices as literal entries. Date2 and Time are blank throughout. No quote timestamp was assigned to the workbook. Searching across snapshots expands the chance of a coincidental match. Choosing by agreement would bias a backtest. No probability, EV, confidence interval, clustering, multiplicity, return, tier or Kelly analysis applies to this deterministic identity check.

## Reproduction

[Audit code](../reproduction/nhl-2026-12-04/alternate_bovada_editions.py) pins the input ledgers. All output hashes below use UTF-8 with LF endings. Reproduce with the retained private response directories and independent [raw verifier](../reproduction/nhl-2026-12-04/wayback_v4_verify_raw.py) from the reproduction directory. The new body, original HTTP headers, receipt and official reports are in Gambling/outputs/NHL_EDITION_RECOVERY_20261229T0627Z. Preserve these exact bytes and retrieval times.

```python
from pathlib import Path
from zipfile import ZipFile
from alternate_bovada_editions import CACHE, ledgers, ledger, pin
from wayback_v4_verify_raw import verify
from partial_date_price_tracks import rows as price_rows
root = Path.home() / "Documents/ChatGPT/Gambling/outputs"
package = Path.home() / "Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
later = root / "NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
for name, data in ledgers(root):
    assert Path(name).read_text(encoding="utf8") == data
    print(name, pin(data.encode()))
assert list(price_rows(package, True)) == [list(r.values()) for r in ledger("all_available_price_tracks")]
sides = ledger("alternate_bovada_sides") + ledger("alternate_bovada_blocked")
for folder in ("NHL_COMPLETE_RECEIPTS_20261222T065314Z", "NHL_REMAINING_RECEIPTS_20261222T065535Z", CACHE):
    hashes = {r["response_sha256"] for r in ledger("alternate_bovada_sources") if r["cache_file"].startswith(folder + "/")}
    print(verify(root / folder, [r for r in sides if r["response_sha256"] in hashes]))
from workbook_market_origins import WORKBOOK, source_cells, market_values
from alternate_bovada_editions import TEAMS,ledger,pin
from decimal import Decimal
from datetime import date,timedelta
with ZipFile(later.parent/'NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip') as z:
 raw=z.read(WORKBOOK)
assert pin(raw)=='4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159'
cells, formulas=source_cells(raw)
schedule={r['game_id']:r for r in ledger('historical_market_recovery_index')}
matches={r['game_id']:r for r in ledger('alternate_bovada_totals')}
assert len(matches)==20
for gid,r in matches.items():
 n=int(r['workbook_row'])
 c=cells[n]
 assert (TEAMS[c['K']],TEAMS[c['L']])==(schedule[gid]['away_abbr'],schedule[gid]['home_abbr'])
 assert all(f'{col}{n}' not in formulas for col in 'CKLTU')
 assert not c.get('AL') and not c.get('AM')
 assert (date(1899,12,30)+timedelta(days=int(c['C']))).isoformat()==schedule[gid]['date']
 m=market_values('total',c,False)
 assert Decimal(m['total_line'])==Decimal(r['line'])
 assert all(Decimal(m[k])==Decimal(r[k].replace('EVEN','100')) for k in ['over_price','under_price'])
```

| Output | SHA-256 |
|---|---|
| [All sides](../reproduction/nhl-2026-12-04/alternate_bovada_sides.csv) | e68c5491a42e59b2a229506f8873ea9d0801428a8adef94a85f322ce0e0cd79d |
| [Receipts](../reproduction/nhl-2026-12-04/alternate_bovada_sources.csv) | 92af5a8e5bccdb63c01cbb7fa73161221d61345ffb1f69a513892f642010e929 |
| [Blocked event](../reproduction/nhl-2026-12-04/alternate_bovada_blocked.csv) | 7f62607cdfe937f00f86de17378bb4e464c344a16167f34f400d42023bcbf5da |
| [Timing and structural lines](../reproduction/nhl-2026-12-04/alternate_bovada_timing.csv) | c3cff1fa8dab6e4ecc0ec5a0f5c6262486fec431aea4c8cdb20782e7cfc0fee0 |
| [League reports](../reproduction/nhl-2026-12-04/alternate_bovada_end_reports.csv) | 9ec31a1ce69d394ab825aa7d8a8912a332eadb470c5d6d44260d111bb915fb6c |
| [Quote versions](../reproduction/nhl-2026-12-04/alternate_bovada_versions.csv) | 4fa38dd77207b22a887d78e6c9fee939f763dd36b7127d5023226242e605a572 |
| [Price comparisons](../reproduction/nhl-2026-12-04/alternate_bovada_crosswalk.csv) | df90dbebb040ad3a3f04ec80c109b5c1e934d48ab83dc3ac2b456ada4112db88 |
| [Exact totals](../reproduction/nhl-2026-12-04/alternate_bovada_totals.csv) | a4f7ffe7023981626932c35ec620dc92d277fb3259f72731e692269ee0e00a5e |

The independent verifier reproduced 1,590 sides including the six blocked ones. No selected row changed. At repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 63 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. [Regression tests](../reproduction/nhl-2026-12-04/test_alternate_bovada_editions.py)

Next trace dated delivery and exact release evidence for the eight new leads. Continue the [pregame watch](2026-12-29-nhl-prospective-watch.md). The original dated v0.1 rule definitions, boundary conventions, dispatch order and eligible forecast receipts remain unverified. Keep frozen replay and discovery blocked. No changes to authorizations or production.
