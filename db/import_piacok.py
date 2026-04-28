from __future__ import annotations

import argparse
from pathlib import Path

import openpyxl

from database import DB_COLUMNS, EXCEL_TO_DB_COLUMNS, TABLE_NAME, get_connection, initialize_database


def _normalize_value(value: object) -> object:
    if value is None:
        return None
    if isinstance(value, str):
        stripped = value.strip()
        return stripped if stripped else None
    return value


def import_piacok_from_excel(excel_path: str | Path, db_path: str | Path | None = None) -> int:
    workbook = openpyxl.load_workbook(excel_path, data_only=True)
    if "Piacok" not in workbook.sheetnames:
        raise ValueError("A 'Piacok' munkalap nem található az Excel fájlban.")

    worksheet = workbook["Piacok"]
    header_cells = next(worksheet.iter_rows(min_row=1, max_row=1, values_only=True))
    headers = [cell for cell in header_cells]

    expected_headers = [excel_col for excel_col, _ in EXCEL_TO_DB_COLUMNS]
    missing_headers = [header for header in expected_headers if header not in headers]
    if missing_headers:
        raise ValueError(f"Hiányzó oszlopok a Piacok munkalapon: {missing_headers}")

    header_index = {header: idx for idx, header in enumerate(headers)}
    ordered_excel_headers = [excel_col for excel_col, _ in EXCEL_TO_DB_COLUMNS]

    records: list[tuple[object, ...]] = []
    for row in worksheet.iter_rows(min_row=2, values_only=True):
        values = [_normalize_value(row[header_index[excel_header]]) for excel_header in ordered_excel_headers]
        if not any(value is not None for value in values):
            continue
        records.append(tuple(values))

    initialize_database(db_path)

    columns_sql = ", ".join(DB_COLUMNS)
    placeholders = ", ".join(["?"] * len(DB_COLUMNS))
    insert_sql = f"INSERT OR REPLACE INTO {TABLE_NAME} ({columns_sql}) VALUES ({placeholders})"

    with get_connection(db_path) as conn:
        conn.executemany(insert_sql, records)
        conn.commit()

    return len(records)


def main() -> None:
    parser = argparse.ArgumentParser(description="Piacok munkalap importálása SQLite adatbázisba.")
    parser.add_argument(
        "--excel",
        default=str(Path(__file__).resolve().parent.parent / "Orgaan_piacok_javitott_tablazat.xlsx"),
        help="Az Excel fájl elérési útja.",
    )
    parser.add_argument(
        "--db",
        default=None,
        help="Az SQLite adatbázis elérési útja (alapértelmezett: db/tarsas.db).",
    )
    args = parser.parse_args()

    imported_count = import_piacok_from_excel(args.excel, args.db)
    print(f"Sikeres import. Feldolgozott sorok: {imported_count}")


if __name__ == "__main__":
    main()