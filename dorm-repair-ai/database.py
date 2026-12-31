import sqlite3
from typing import Any
from config import DB_PATH


class Database:
    def __init__(self, db_path: str = DB_PATH) -> None:
        self.db_path = db_path
        self.init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    urgency TEXT NOT NULL,
                    building TEXT NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def insert_ticket(
        self,
        description: str,
        category: str,
        urgency: str,
        building: str,
        status: str,
    ) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO tickets (description, category, urgency, building, status)
                VALUES (?, ?, ?, ?, ?)
                """,
                (description, category, urgency, building, status),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def list_tickets(self, category: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if category and category != "全部":
                rows = conn.execute(
                    """
                    SELECT id, description, category, urgency, building, status
                    FROM tickets
                    WHERE category = ?
                    """,
                    (category,),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT id, description, category, urgency, building, status
                    FROM tickets
                    """
                ).fetchall()
        return [dict(row) for row in rows]

    def get_ticket(self, ticket_id: int) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, description, category, urgency, building, status
                FROM tickets
                WHERE id = ?
                """,
                (ticket_id,),
            ).fetchone()
        return dict(row) if row else None

    def update_status(self, ticket_id: int, status: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE tickets SET status = ? WHERE id = ?",
                (status, ticket_id),
            )
            conn.commit()
