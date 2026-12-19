import sqlite3
import os 

from pathlib import Path
from contextlib import closing

APP_DATA = Path(
    os.getenv("LOCALAPPDATA") or Path.home()
) / "MacroPilot"


APP_DATA.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = APP_DATA / "macropilot.db"

def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection

def initialize_database():

    with closing(get_connection()) as connection:

        connection.executescript("""
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE COLLATE NOCASE,
                active INTEGER NOT NULL DEFAULT 1
                    CHECK(active IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
        """)

        connection.commit()
