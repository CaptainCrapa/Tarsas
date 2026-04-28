from __future__ import annotations

import argparse
import json
from typing import Any

from database import DB_COLUMNS, TABLE_NAME, get_connection, initialize_database

_ALLOWED_COLUMNS = set(DB_COLUMNS)


def _validate_columns(payload: dict[str, Any], *, allow_id: bool = True) -> None:
    invalid = [key for key in payload if key not in _ALLOWED_COLUMNS]
    if invalid:
        raise ValueError(f"Ismeretlen oszlop(ok): {invalid}")
    if not allow_id and "id" in payload:
        raise ValueError("Az 'id' mező frissítéskor nem módosítható.")


def create_piac(data: dict[str, Any], db_path: str | None = None) -> None:
    _validate_columns(data)
    if "id" not in data or not str(data["id"]).strip():
        raise ValueError("A létrehozáshoz kötelező az 'id' mező.")

    initialize_database(db_path)

    columns = list(data.keys())
    placeholders = ", ".join(["?"] * len(columns))
    values = [data[col] for col in columns]
    sql = f"INSERT INTO {TABLE_NAME} ({', '.join(columns)}) VALUES ({placeholders})"

    with get_connection(db_path) as conn:
        conn.execute(sql, values)
        conn.commit()


def get_piac(piac_id: str, db_path: str | None = None) -> dict[str, Any] | None:
    initialize_database(db_path)
    with get_connection(db_path) as conn:
        row = conn.execute(f"SELECT * FROM {TABLE_NAME} WHERE id = ?", (piac_id,)).fetchone()
    return dict(row) if row else None


def list_piacok(limit: int = 100, offset: int = 0, db_path: str | None = None) -> list[dict[str, Any]]:
    initialize_database(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"SELECT * FROM {TABLE_NAME} ORDER BY id LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [dict(row) for row in rows]


def update_piac(piac_id: str, data: dict[str, Any], db_path: str | None = None) -> bool:
    _validate_columns(data, allow_id=False)
    if not data:
        raise ValueError("Frissítéshez legalább egy mezőt meg kell adni.")

    initialize_database(db_path)

    assignments = ", ".join([f"{col} = ?" for col in data])
    values = list(data.values()) + [piac_id]
    sql = f"UPDATE {TABLE_NAME} SET {assignments} WHERE id = ?"

    with get_connection(db_path) as conn:
        cursor = conn.execute(sql, values)
        conn.commit()
    return cursor.rowcount > 0


def delete_piac(piac_id: str, db_path: str | None = None) -> bool:
    initialize_database(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute(f"DELETE FROM {TABLE_NAME} WHERE id = ?", (piac_id,))
        conn.commit()
    return cursor.rowcount > 0


def _parse_json_payload(payload: str) -> dict[str, Any]:
    parsed = json.loads(payload)
    if not isinstance(parsed, dict):
        raise ValueError("A --data paraméter JSON objektum kell legyen.")
    return parsed


def main() -> None:
    parser = argparse.ArgumentParser(description="CRUD műveletek a piacok táblához.")
    parser.add_argument("--db", default=None, help="Az SQLite adatbázis elérési útja.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="Piacok listázása.")
    list_parser.add_argument("--limit", type=int, default=100)
    list_parser.add_argument("--offset", type=int, default=0)

    get_parser = subparsers.add_parser("get", help="Piac lekérdezése ID alapján.")
    get_parser.add_argument("id")

    create_parser = subparsers.add_parser("create", help="Új piac létrehozása.")
    create_parser.add_argument("--data", required=True, help="JSON objektum az oszlopértékekkel.")

    update_parser = subparsers.add_parser("update", help="Piac frissítése.")
    update_parser.add_argument("id")
    update_parser.add_argument("--data", required=True, help="JSON objektum a módosítandó mezőkkel.")

    delete_parser = subparsers.add_parser("delete", help="Piac törlése ID alapján.")
    delete_parser.add_argument("id")

    args = parser.parse_args()

    if args.command == "list":
        result = list_piacok(limit=args.limit, offset=args.offset, db_path=args.db)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if args.command == "get":
        result = get_piac(args.id, db_path=args.db)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if args.command == "create":
        payload = _parse_json_payload(args.data)
        create_piac(payload, db_path=args.db)
        print("Létrehozás kész.")
        return

    if args.command == "update":
        payload = _parse_json_payload(args.data)
        updated = update_piac(args.id, payload, db_path=args.db)
        print("Frissítés kész." if updated else "Nem található ilyen ID.")
        return

    if args.command == "delete":
        deleted = delete_piac(args.id, db_path=args.db)
        print("Törlés kész." if deleted else "Nem található ilyen ID.")


if __name__ == "__main__":
    main()