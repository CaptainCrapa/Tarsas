from __future__ import annotations

import sqlite3
from pathlib import Path

TABLE_NAME = "piacok"

EXCEL_TO_DB_COLUMNS: list[tuple[str, str]] = [
    ("ID", "id"),
    ("Piac neve", "piac_neve"),
    ("Kezdő birtokos", "kezdo_birtokos"),
    ("Elsődleges érdekkör", "elsodleges_erdekkor"),
    ("Régió/mező", "regio_mezo"),
    ("Piac-típus", "piac_tipus"),
    ("Funkciótípus", "funkciotipus"),
    ("Pont", "pont"),
    ("Kör eleji termelés", "kor_eleji_termeles"),
    ("Passzív hatás", "passziv_hatas"),
    ("Aktiválási költség", "aktivalasi_koltseg"),
    ("Aktiválási hatás", "aktivalasi_hatas"),
    ("Automatikus fenntartás", "automatikus_fenntartas"),
    ("Mélypont/sérülés költség", "melypont_serules_koltseg"),
    ("Ha sérül", "ha_serul"),
    ("Átvételi költség", "atveteli_koltseg"),
    ("Átvételi előfeltétel", "atveteli_elofeltetel"),
    ("Stratégiai érték", "strategiai_ertek"),
    ("Kulcsfüggőség / kinek fáj", "kulcsfuggoseg_kinek_faj"),
    ("Balansz megjegyzés", "balansz_megjegyzes"),
    ("Kezdő piac?", "kezdo_piac"),
]

DB_COLUMNS = [db_col for _, db_col in EXCEL_TO_DB_COLUMNS]


def resolve_db_path(db_path: str | Path | None = None) -> Path:
    if db_path is not None:
        return Path(db_path)
    return Path(__file__).resolve().parent / "tarsas.db"


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(resolve_db_path(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database(db_path: str | Path | None = None) -> None:
    create_table_sql = f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        id TEXT PRIMARY KEY,
        piac_neve TEXT,
        kezdo_birtokos TEXT,
        elsodleges_erdekkor TEXT,
        regio_mezo TEXT,
        piac_tipus TEXT,
        funkciotipus TEXT,
        pont REAL,
        kor_eleji_termeles TEXT,
        passziv_hatas TEXT,
        aktivalasi_koltseg TEXT,
        aktivalasi_hatas TEXT,
        automatikus_fenntartas TEXT,
        melypont_serules_koltseg TEXT,
        ha_serul TEXT,
        atveteli_koltseg TEXT,
        atveteli_elofeltetel TEXT,
        strategiai_ertek TEXT,
        kulcsfuggoseg_kinek_faj TEXT,
        balansz_megjegyzes TEXT,
        kezdo_piac TEXT
    )
    """

    with get_connection(db_path) as conn:
        conn.execute(create_table_sql)
        conn.commit()