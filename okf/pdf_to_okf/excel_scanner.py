from datetime import date, datetime
from pathlib import Path
from typing import Any
import openpyxl
from tabulate import tabulate


def _format_cell_value(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, float) and val.is_integer():
        return str(int(val))
    val_str = str(val).strip()
    val_str = val_str.replace("|", "\\|")
    val_str = val_str.replace("\r\n", "<br>").replace("\n", "<br>").replace("\r", "<br>")
    return val_str


def extract_excel(excel_path: str | Path) -> str:
    path = Path(excel_path)
    wb = openpyxl.load_workbook(filename=str(path), data_only=True, read_only=True)
    sheet_markdowns: list[str] = []

    try:
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            raw_rows: list[list[str]] = []
            for row in ws.iter_rows(values_only=True):
                formatted_row = [_format_cell_value(cell) for cell in row]
                if any(formatted_row):
                    raw_rows.append(formatted_row)

            if not raw_rows:
                continue

            # Determine maximum column extent with non-empty content
            max_cols = 0
            for r in raw_rows:
                for idx in range(len(r) - 1, -1, -1):
                    if r[idx]:
                        max_cols = max(max_cols, idx + 1)
                        break

            if max_cols == 0:
                continue

            # Standardize row lengths to max_cols
            trimmed_rows: list[list[str]] = []
            for r in raw_rows:
                trimmed = r[:max_cols]
                if len(trimmed) < max_cols:
                    trimmed.extend([""] * (max_cols - len(trimmed)))
                trimmed_rows.append(trimmed)

            # Generate table with fallback header names for blank cells
            header_row = [
                cell if cell else f"Column_{i+1}"
                for i, cell in enumerate(trimmed_rows[0])
            ]
            data_rows = trimmed_rows[1:]
            table_md = tabulate(data_rows, headers=header_row, tablefmt="github")

            sheet_markdowns.append(f"## Sheet: {sheet_name}\n\n{table_md}")
    finally:
        wb.close()

    return "\n\n".join(sheet_markdowns).strip()


def is_empty_excel(excel_path: str | Path) -> bool:
    try:
        text = extract_excel(excel_path)
        return len(text.strip()) == 0
    except Exception:
        return True

