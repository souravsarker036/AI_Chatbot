import json
import sqlite3
import uuid
from datetime import datetime, timezone

SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS conversations (
        id TEXT PRIMARY KEY,
        conversation_title TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        sources TEXT,
        created_at TEXT NOT NULL
    )
    """,
]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ConversationRepo:
    """Chat er conversation ar message SQLite e rakhe."""

    def __init__(self, path: str):
        self.path = path
        for statement in SCHEMA:
            self._execute(statement)

    def _execute(self, sql: str, params: tuple = ()):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:  # shesh e commit kore
                cursor = conn.execute(sql, params)
                return [dict(r) for r in cursor.fetchall()]
        finally:
            conn.close()

    def create(self, title: str) -> dict:
        conversation_id = uuid.uuid4().hex  # 32 akkhor, anuman kora jay na
        self._execute(
            "INSERT INTO conversations (id, conversation_title, created_at) "
            "VALUES (?, ?, ?)",
            (conversation_id, title.strip()[:60], _now()),
        )
        return self.get(conversation_id)

    def get(self, conversation_id: str) -> dict | None:
        rows = self._execute(
            "SELECT * FROM conversations WHERE id = ?", (conversation_id,)
        )
        return rows[0] if rows else None

    def list_all(self) -> list[dict]:
        return self._execute("SELECT * FROM conversations ORDER BY rowid DESC")

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        sources: list[dict] | None = None,
    ) -> None:
        self._execute(
            "INSERT INTO messages "
            "(conversation_id, role, content, sources, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                conversation_id,
                role,
                content,
                json.dumps(sources) if sources is not None else None,
                _now(),
            ),
        )

    def get_messages(self, conversation_id: str) -> list[dict]:
        rows = self._execute(
            "SELECT role, content, sources, created_at FROM messages "
            "WHERE conversation_id = ? ORDER BY id",
            (conversation_id,),
        )
        for row in rows:
            row["sources"] = json.loads(row["sources"]) if row["sources"] else None
        return rows

    def delete(self, conversation_id: str) -> None:
        self._execute(
            "DELETE FROM messages WHERE conversation_id = ?", (conversation_id,)
        )
        self._execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))