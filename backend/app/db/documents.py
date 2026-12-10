import sqlite3
from datetime import datetime, timezone

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_hash TEXT NOT NULL,
    upload_date TEXT NOT NULL,
    processing_status TEXT NOT NULL DEFAULT 'processing'
)
"""


class DocumentRepo:
    """Upload kora document er record SQLite e rakhe."""

    def __init__(self, path: str):
        self.path = path
        self._execute(CREATE_TABLE)

    def _execute(self, sql: str, params: tuple = ()):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:  # shesh e commit kore
                cursor = conn.execute(sql, params)
                rows = [dict(r) for r in cursor.fetchall()]
                return rows, cursor.lastrowid
        finally:
            conn.close()

    def add(self, filename: str, file_type: str, file_hash: str) -> dict:
        _, new_id = self._execute(
            "INSERT INTO documents "
            "(filename, file_type, file_hash, upload_date, processing_status) "
            "VALUES (?, ?, ?, ?, 'processing')",
            (filename, file_type, file_hash, datetime.now(timezone.utc).isoformat()),
        )
        return self.get(new_id)

    def get(self, document_id: int) -> dict | None:
        rows, _ = self._execute("SELECT * FROM documents WHERE id = ?", (document_id,))
        return rows[0] if rows else None

    def list_all(self) -> list[dict]:
        rows, _ = self._execute("SELECT * FROM documents ORDER BY id")
        return rows

    def find_by_hash(self, file_hash: str) -> dict | None:
        rows, _ = self._execute(
            "SELECT * FROM documents WHERE file_hash = ?", (file_hash,)
        )
        return rows[0] if rows else None

    def set_status(self, document_id: int, status: str) -> None:
        self._execute(
            "UPDATE documents SET processing_status = ? WHERE id = ?",
            (status, document_id),
        )

    def delete(self, document_id: int) -> None:
        self._execute("DELETE FROM documents WHERE id = ?", (document_id,))