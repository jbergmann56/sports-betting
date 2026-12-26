"""Workbook output from standardized daily presentation data."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

COUNT_COLUMNS = ("4W bets", "YTD bets", "cash_bets", "Positive EV rows", "Tickets", "Cash import", "Cash link run", "Import", "Link run")
MONEY_COLUMNS = ("Hist. P&L", "$/Bet", "cash_pnl", "cash_pnl_per_bet", "cash_per_ticket", "bonus_pnl", "4W P&L ($)", "YTD P&L ($)")


def excel_value(column, value):
    if column in COUNT_COLUMNS + MONEY_COLUMNS and isinstance(value, str) and value.strip():
        try:
            number = float(value)
        except ValueError:
            return value
        return int(number) if column in COUNT_COLUMNS and number == int(number) else number
    if column != 'Time CT' or value in (None, ''):
        return value
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError('Time CT requires an aware timestamp')
    return dt.astimezone(ZoneInfo('America/Chicago')).strftime('%Y-%m-%d %H:%M CT')


def write_workbook(chat, export, receipt, path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    wb = Workbook()
    wb.remove(wb.active)

    def sheet(name, columns, rows):
        ws = wb.create_sheet(name)
        ws.append(columns)
        ws.freeze_panes = "A2"
        ws.row_dimensions[1].height = 28
        for cell in ws[1]:
            cell.fill = PatternFill("solid", fgColor="16324F")
            cell.font = Font(bold=True, color="FFFFFF")
            cell.alignment = Alignment(wrap_text=True)
        for i, column in enumerate(columns, 1):
            ws.column_dimensions[get_column_letter(i)].width = (
                76 if column == "Unscored reason" else
                32 if column in ("published_spplus_ml_ev_research","Source status","Team") else
                44 if column in ("model", "previous_utc", "quote_utc", "signal", "segment") else
                32 if column in ("sealed_utc", "feature_cutoff") else
                46 if column == "Matchup" else
                30 if column in ("Schedule", "Kickoff CT") else
                52 if column == "Bet" and "Score" in columns else
                34 if column in ("Bet", "model_version", "matchup", "Score") else
                24 if column == "Time CT" else 17
            )
        for i, row in enumerate(rows, 2):
            for j, column in enumerate(columns, 1):
                value = excel_value(column, row.get(column))
                cell = ws.cell(i, j, value)
                if isinstance(value, str):
                    cell.data_type = "s"
                if column in ("Away win", "Home win", "EV", "p_win", "p_loss", "p_push", "Full Kelly", "Adj. Kelly", "baseline_ev",
                              "published_spplus_ml_ev_research","SP+ win","mean_p","win_rate",
                              "mean_ev","flat_roi","mean_full_kelly_return","mean_adj_kelly_return",
                              "old_ev","ev") or column.endswith(" EV"):
                    cell.number_format = "0.00%"
                if column == "Away margin":
                    cell.number_format = "+0.00;-0.00;0.00"
                if column in MONEY_COLUMNS:
                    cell.number_format = '"$"#,##0.00;-"$"#,##0.00'
                if column == "Paper P&L":
                    cell.number_format = '0.00"u"'
        if rows:
            ws.auto_filter.ref = ws.dimensions
        return ws

    columns = export["columns"]
    rows = export["rows"]
    positive = [r for r in rows if r.get("EV") is not None and r["EV"] > 0]
    positive.sort(key=lambda r: r["EV"], reverse=True)
    sheet("Positive EV", columns, positive)
    if "consensus_indices" in export:
        matches = [rows[i] for i in export["consensus_indices"]]
        consensus = sheet("Moneyline consensus", columns, matches)
        consensus.freeze_panes = "D2"
        consensus.column_dimensions["C"].width = 27
    if export.get("game_coverage"):
        games = export["game_coverage"]
        sheet("Game coverage", list(games[0]), games)
    sheet("All records", columns, rows)
    for title, report in export.get("reports", {}).items():
        if report:
            sheet(title, list(report[0]), report)
    notes = [{"Field": k, "Value": str(v)} for k,v in receipt.items()]
    if export.get("reports"):
        notes.extend([{"Field":"Account only", "Value":"Reconciled pregame singles across available exports. Cash excludes bonus funds. No model attribution."},
                      {"Field":"Paper results", "Value":"Last pregame score per game, market, side and model. Hypothetical units only."},
                      {"Field":"Changes", "Value":"Compared with previous completed live run. Line and price movements repeat across models."},
                      {"Field":"SP+", "Value":"Published comparisons are unverified. Only exact kickoff and team pairs match."}])
    if "4W bets" in columns:
        notes.extend([{"Field":"4W / YTD cash", "Value":"Cash bets and P&L of settled, reconciled original pre-bet tickets linked to the row's release, market and segment. 4W = latest four reconciled report weeks; YTD from the first reconciled export. A dash means no verified link or unsupported coverage, never zero. Hist. P&L and $/Bet repeat the YTD cell. Cohort values repeat on every row of a cohort and are not additive."},
                      {"Field":"Account cash sheets", "Value":"Account cash states each cohort window, status, cutoff, import and link run. Cash link coverage counts NCAAFB tickets by attribution class and reason, including those not credited to any model."}])
    notes += [{"Field":"Paper P&L", "Value":"Historical simulated flat-stake units; repeated cohort values are not additive."},
              {"Field":"Authority", "Value": (
                  "W8 postseason champion on eligible moneylines. Adjusted Kelly unavailable. "
                  "Use Model Role and Qualification for effective roles. Original release fields remain frozen."
                  if receipt.get("postseason_champion") else "Research only. Missing values are not zero.")}]
    notes.append({"Field": "Conditional EV", "Value": "Expected return given a decisive outcome (excluding pushes)."})
    readme = sheet("Read me", ["Field", "Value"], notes)
    readme.column_dimensions["A"].width = 28
    readme.column_dimensions["B"].width = 90
    for cell in readme["B"][1:]:
        cell.alignment = Alignment(wrap_text=True,vertical="center")
        readme.row_dimensions[cell.row].height = min(240, 18*(1+len(str(cell.value))//75))
    with path.open("xb") as output:
        wb.save(output)
    return path
