from contextlib import closing
from .connection import get_connection

def list_vehicles() -> list[str]:

    with closing(get_connection()) as connection:

        rows = connection.execute("""

            SELECT code
            FROM vehicles
            WHERE active = 1
            ORDER BY id
        """).fetchall()

        return [row["code"] for row in rows]

def add_vehicle(code: str) -> None:

    code = code.strip().upper()

    if not code:
        raise ValueError("Infomre um código válido.")

    with closing(get_connection()) as connection:

        connection.execute("""
            INSERT INTO VEHICLES (code, active)
            VALUES (?, 1)
            ON CONFLICT(code)
            DO UPDATE SET active = 1
    """, (code,))

        connection.commit()

def remove_vehicle(code: str) -> None:

    with closing(get_connection()) as connection:

        connection.execute("""
            UPDATE vehicles
            SET active = 0
            WHERE code = ?
    """, (code.strip().upper(),))

        connection.commit()