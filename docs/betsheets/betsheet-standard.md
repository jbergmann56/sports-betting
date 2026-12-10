# Bet-sheet standard (all sports)

- **Adopted:** 2026-12-09 by Berg. "This betsheet looks good … use it as a standard for all betsheet migrations."
- **Reference implementation:** NBA (`gambling/pipeline/nba_run.py`, `nba_v1.py`, `nba_master.py`, `run_archive.py`).
- **Applies to:** every sport's migration (NFL, NHL, NCAAFB, NCAABB) before cutover.
- **Field definitions:** `docs/betsheets/nba-authoritative-fields.md`, read with "the sport's" in place of NBA.
- **Shared with ChatGPT** through this file and `docs/betsheets/shared-contract.md`.

## 1. One sheet per run

- A run scores every game on the board, meaning every date (or week) in the capture from today on, into **one folder named for when it ran**: `data/daily/<SPORT>/runs/<run date CT>/<run id>/`. Rows keep their game date.
- Per-date (or per-week) records go under `slates/<date or week>/`. Each holds that slate's inputs, features, forecasts, context and per-slate sheet, scored by the sport's validated per-slate pipeline. The run only combines and records.
- One combined `betsheet_v1` (every scored contract, including negative EV, zero EV, Pass and research rows) and one `master_betsheet_pos_ev` (`.html` interactive, `.xlsx`, `.csv`).

## 2. The short sheet (`master_betsheet_pos_ev`)

The columns, in order:

| # | Column |
|---|---|
| 1 | Date |
| 2 | Game Time CT |
| 3 | Matchup |
| 4 | Selection |
| 5 | Market |
| 6 | Model |
| 7 | Model Role |
| 8 | Segment/Tier |
| 9 | EV Basis |
| 10 | EV |
| 11 | **External baseline EV** (the sport's named benchmark) |
| 12 | Actual Cash P&L |
| 13 | Cash P&L per Bet |
| 14 | Historical Bet Count |
| 15 | **P&L Current To** (Central time: the cutoff of the last weekly P&L summary, i.e. the Tuesday Bovada export; the same on every row) |
| 16 | Full Kelly |
| 17 | Adjusted Kelly |
| 18 | Adjusted Kelly Basis |
| 19 | Qualification |
| 20 | Bet Status |
| 21 | Signal Status |
| 22–24 | Look-back Cash P&L / per Bet / Bet Count, each marked **(research)** |

Sports may add columns for their own comparisons, for example NFL's stale-champion comparison. They never remove or rename the columns above.

| Rule | |
|---|---|
| External baseline | One named benchmark per sport: NBA D&T (`NOT_SUPPLIED` until subscribed), NFL nfelo, NCAABB T-Rank, and whatever the sport has adopted for NHL and NCAAFB. Comparison only: never authorizes, never sizes. Pregame values only; a value captured after tip is never shown as the pregame EV. Moneyline first; spread and total only with a validated margin/total-to-probability conversion. |
| Research signals | A signal from a broad or research probability layer appears **once per contract**, under that layer's release with Model Role "Research". It is not repeated under each frozen release. Segment/Tier lists the frozen releases' own tiers for the contract. |
| Adjusted Kelly | The release's recorded value where one exists. A challenger's value is labelled "not wager-authorized". Otherwise an **uncalibrated shadow of ¼ × Full Kelly**, until a calibrated method is approved. `Adjusted Kelly Basis` always says which. The shadow is display-only and never changes a release's sizing. |
| Three statuses | Qualification (Production-qualified / Challenger / Research / Shadow / Pass / Not evaluated), Bet Status (from the account ledger) and Signal Status (NEW / EXISTING / CHANGED / REMOVED vs the latest earlier run that scored the game) are separate fields. They are never combined. |
| Cash | Actual cash only, never hypothetical units. Actual (pre-bet attributed) and look-back (retrospective, research) are separate columns and never added together. A missing record is never $0. |
| Unavailable values | A dash, with the reason for each unavailable column printed under the table. |
| Presentation | Filters by model role and qualification, with counts; a new-signals-only toggle; sortable columns; displayed signal count, unique contracts and mean EV. Default order: chronological (CT), then EV. |

## 3. Run routine

`python -m gambling morning <SPORT>` runs, in order:
1. Record recent finals (tolerated on failure; the scorer's own staleness guard decides).
2. NBA only: refresh the look-back cash report.
3. Capture Bovada lines (a failed capture stops the run). A pasted `--board --as-of` can replace the capture.
4. `ingest --all` into the line history (tolerated).
5. Score every game on the board into one run.

The 7 AM Windows task runs it, then mirrors run folders and captures to Google Drive and takes the database snapshot (`db backup`, 14 kept). Sports with weekly slates (NFL) add pre-kickoff runs.

## 4. Archive and reproduction

Every run folder is a sealed, self-contained record (`run_archive.py`):
- **Model inputs:** history, scorer quotes, capture copy or pasted board, and per-game features (`features_*.csv`) checked against the scorer.
- **Context outside the model** (`inputs/context/`): accounts import and tickets, look-back report, registry roles at quote time, previous signals.
- **Seal:** `run_archive.json`, the SHA-256 of every file.
- **Manifest:** code commit, uncommitted changes and library versions.

The commands are `python -m gambling archive verify <run>` and `python -m gambling reproduce <slate folder>`. Every scored slate is also recorded in `gambling.sqlite` (`pipeline_runs`, `pipeline_sheet_rows`).

## 5. Account P&L

- Bovada exports are imported by hand once a week, on Tuesday. Every run that week uses that import, and Bet Status says which import it reflects.
- Attribution (linking each ticket to the sealed sheet row it was bet from) is specified in `docs/betsheets/attribution-spec.md` and applies to all sports.
- A weekly P&L package goes to Google Drive for ChatGPT.

## 6. Unchanged by this standard

No frozen model, coefficient, calibration, tier, threshold, registry role or sizing rule changes. Model research and calibration stay with ChatGPT through decision records.

## 7. Per-sport adoption checklist

- [ ] One run folder per run; per-slate records under `slates/`; one combined sheet.
- [ ] Short sheet columns 1–24 in order, with the sport's baseline named in column 11 and P&L Current To in column 15.
- [ ] Research signals once under their layer; Adjusted Kelly with basis; three separate statuses.
- [ ] Signal Status against the latest earlier run that scored the game.
- [ ] Archive context, features, seal; `reproduce` returns REPRODUCED on a real run.
- [ ] `morning <SPORT>` step order and stop-on-failed-capture tested.
- [ ] Interactive HTML with role and qualification filters and new-only toggle.

| Sport | Status (2026-12-09) |
|---|---|
| NBA | Reference implementation; all items done |
| NFL | Short sheet (columns 1-24), statuses, previous-run comparison, `morning NFL`, seal and `reproduce` done (2026-12-10). Keeps week folders: one week is one slate. Open: per-contract bet status, attribution and look-back columns, and a week of clean runs |
| NHL, NCAAFB, NCAABB | Not started; adopt at migration |
