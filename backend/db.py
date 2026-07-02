import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "assistant.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            when_text TEXT NOT NULL,
            notes TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def list_todos(include_done=True):
    conn = get_conn()
    query = "SELECT * FROM todos"
    if not include_done:
        query += " WHERE done = 0"
    query += " ORDER BY done ASC, id DESC"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_todo(text):
    conn = get_conn()
    cur = conn.execute("INSERT INTO todos (text) VALUES (?)", (text,))
    conn.commit()
    todo_id = cur.lastrowid
    conn.close()
    return todo_id


def complete_todo(todo_id, done=True):
    conn = get_conn()
    conn.execute("UPDATE todos SET done = ? WHERE id = ?", (1 if done else 0, todo_id))
    conn.commit()
    changed = conn.total_changes
    conn.close()
    return changed > 0


def delete_todo(todo_id):
    conn = get_conn()
    conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    changed = conn.total_changes
    conn.close()
    return changed > 0


def list_events():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM events ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_event(title, when_text, notes=None):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO events (title, when_text, notes) VALUES (?, ?, ?)",
        (title, when_text, notes),
    )
    conn.commit()
    event_id = cur.lastrowid
    conn.close()
    return event_id


def delete_event(event_id):
    conn = get_conn()
    conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
    conn.commit()
    changed = conn.total_changes
    conn.close()
    return changed > 0
