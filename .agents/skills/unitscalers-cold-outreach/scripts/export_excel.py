#!/usr/bin/env python3
"""Export UnitScalers outreach_tracker.csv to a formatted Excel workbook (.xlsx)."""
import csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "outreach_tracker.csv"
WORKSPACE_ROOT = ROOT.parent.parent.parent
OUT_XLSX = WORKSPACE_ROOT / "UnitScalers_Cold_Outreach_Tracker.xlsx"

STATUS_FILLS = {
    "new": PatternFill("solid", fgColor="E2E8F0"),
    "initial_sent": PatternFill("solid", fgColor="DBEAFE"),
    "fu1_sent": PatternFill("solid", fgColor="FEF3C7"),
    "fu2_sent": PatternFill("solid", fgColor="FDE68A"),
    "replied": PatternFill("solid", fgColor="D1FAE5"),
    "booked": PatternFill("solid", fgColor="A7F3D0"),
    "unsubscribed": PatternFill("solid", fgColor="FEE2E2"),
    "bounced": PatternFill("solid", fgColor="FECACA"),
    "closed": PatternFill("solid", fgColor="F1F5F9"),
}

COL_WIDTHS = {
    "lead_id": 10,
    "date_added": 13,
    "business_name": 34,
    "trade": 14,
    "country": 11,
    "city": 20,
    "website": 30,
    "contact_name": 18,
    "email": 32,
    "email_source_url": 30,
    "entity_type": 16,
    "personalization_note": 48,
    "status": 14,
    "initial_sent_at": 19,
    "fu1_due": 13,
    "fu1_sent_at": 19,
    "fu2_due": 13,
    "fu2_sent_at": 19,
    "last_reply_at": 19,
    "reply_summary": 32,
    "call_booked": 12,
    "notes": 30,
}


def build_workbook():
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows:
        raise SystemExit("outreach_tracker.csv is empty")

    headers = rows[0]
    data_rows = rows[1:]

    wb = Workbook()
    ws = wb.active
    ws.title = "Outreach Tracker"

    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="0F172A")
    link_font = Font(name="Calibri", size=10, color="2563EB", underline="single")
    thin_side = Side(style="thin", color="CBD5E1")
    border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    # Header row
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left", vertical="center")
        cell.border = border
    ws.row_dimensions[1].height = 24

    status_col = headers.index("status") + 1
    website_col = headers.index("website") + 1
    source_col = headers.index("email_source_url") + 1
    wrap_cols = {
        headers.index(c) + 1
        for c in ("personalization_note", "reply_summary", "notes")
        if c in headers
    }

    for r_idx, row in enumerate(data_rows, start=2):
        ws.append(row)
        status_val = (row[status_col - 1] if len(row) >= status_col else "").strip().lower()
        for c_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=r_idx, column=c_idx)
            cell.font = body_font
            cell.border = border
            cell.alignment = Alignment(
                horizontal="left",
                vertical="top",
                wrap_text=(c_idx in wrap_cols),
            )
            if c_idx in (website_col, source_col) and str(cell.value or "").startswith("http"):
                cell.hyperlink = str(cell.value)
                cell.font = link_font
            if c_idx == status_col and status_val in STATUS_FILLS:
                cell.fill = STATUS_FILLS[status_val]
                cell.font = Font(name="Calibri", size=10, bold=True, color="0F172A")
        ws.row_dimensions[r_idx].height = 30

    for c_idx, name in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(c_idx)].width = COL_WIDTHS.get(name, 16)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(len(data_rows) + 1, 2)}"

    # Summary sheet
    sum_ws = wb.create_sheet("Summary")
    sum_ws["A1"] = "UnitScalers Cold Outreach Summary"
    sum_ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="1E293B")

    def write_section(start_row, title, col_letter_ref, items):
        sum_ws.cell(row=start_row, column=1, value=title).font = Font(
            name="Calibri", size=11, bold=True, color="FFFFFF"
        )
        sum_ws.cell(row=start_row, column=1).fill = header_fill
        sum_ws.cell(row=start_row, column=2, value="Count").font = Font(
            name="Calibri", size=11, bold=True, color="FFFFFF"
        )
        sum_ws.cell(row=start_row, column=2).fill = header_fill
        for offset, label in enumerate(items, start=1):
            r = start_row + offset
            c1 = sum_ws.cell(row=r, column=1, value=label)
            c2 = sum_ws.cell(
                row=r,
                column=2,
                value=f"=COUNTIF('Outreach Tracker'!${col_letter_ref}$2:${col_letter_ref}$1000, A{r})",
            )
            c1.border = border
            c2.border = border
            c1.font = body_font
            c2.font = body_font
        return start_row + len(items) + 2

    sum_ws["A3"] = "Total Leads"
    sum_ws["A3"].font = Font(name="Calibri", size=11, bold=True)
    sum_ws["B3"] = "=COUNTA('Outreach Tracker'!A2:A1000)"
    sum_ws["B3"].font = Font(name="Calibri", size=11, bold=True)

    status_col_letter = get_column_letter(status_col)
    country_col_letter = get_column_letter(headers.index("country") + 1)
    trade_col_letter = get_column_letter(headers.index("trade") + 1)

    next_row = write_section(
        5,
        "By Status",
        status_col_letter,
        ["new", "initial_sent", "fu1_sent", "fu2_sent", "replied", "booked", "unsubscribed", "bounced", "closed"],
    )
    next_row = write_section(next_row, "By Country", country_col_letter, ["UK", "US", "Canada", "India"])
    write_section(
        next_row, "By Trade", trade_col_letter, ["HVAC", "plumbing", "electrical", "cleaning", "landscaping"]
    )

    sum_ws.column_dimensions["A"].width = 24
    sum_ws.column_dimensions["B"].width = 12

    wb.save(OUT_XLSX)
    print(f"Saved {OUT_XLSX} ({len(data_rows)} leads)")


if __name__ == "__main__":
    build_workbook()
