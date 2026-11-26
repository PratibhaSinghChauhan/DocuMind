
import json
import sqlite3

DB_PATH = "documind_history.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT,
                pdf_name TEXT,
                updated_at TEXT,
                messages_json TEXT
            )
        """)


def save_conversation_db(conv: dict):
    init_db()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT OR REPLACE INTO conversations
            (id, title, pdf_name, updated_at, messages_json)
            VALUES (?, ?, ?, ?, ?)
        """, (
            conv["id"],
            conv["title"],
            conv["pdf_name"],
            conv["updated_at"],
            json.dumps(conv["messages"]),
        ))


def load_all_conversations_db() -> dict:
    init_db()

    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute("""
            SELECT * FROM conversations
            ORDER BY updated_at DESC
        """).fetchall()

    return {
        r[0]: {
            "id": r[0],
            "title": r[1],
            "pdf_name": r[2],
            "updated_at": r[3],
            "messages": json.loads(r[4]),
        }
        for r in rows
    }


def delete_conversation_db(conv_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM conversations WHERE id = ?",
            (conv_id,)
        )


def clear_history_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM conversations")
