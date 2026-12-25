import sqlite3
from datetime import datetime

DB_NAME = "memory.db"


def get_connection():
    """Create a connection to the SQLite database."""
    return sqlite3.connect(DB_NAME)


def initialize_db():
    """Create the memories table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            memory TEXT NOT NULL,
            category TEXT DEFAULT 'General',
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_memory(memory, category="General", user_id="default_user"):
    """Save a new long-term memory."""
    if not memory or not memory.strip():
        return False

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO memories (user_id, memory, category, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        user_id,
        memory.strip(),
        category,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

    return True


def get_memories(user_id="default_user"):
    """Retrieve all saved memories for a user."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, memory, category, created_at
        FROM memories
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    memories = cursor.fetchall()
    conn.close()

    return memories


def search_memories(keyword, user_id="default_user"):
    """Search saved memories using a keyword."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, memory, category, created_at
        FROM memories
        WHERE user_id = ? AND memory LIKE ?
        ORDER BY id DESC
    """, (user_id, f"%{keyword}%"))

    memories = cursor.fetchall()
    conn.close()

    return memories


def delete_memory(memory_id, user_id="default_user"):
    """Delete one specific memory."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM memories
        WHERE id = ? AND user_id = ?
    """, (memory_id, user_id))

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted


def clear_memories(user_id="default_user"):
    """Delete all memories belonging to a user."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM memories
        WHERE user_id = ?
    """, (user_id,))

    deleted_count = cursor.rowcount

    conn.commit()
    conn.close()

    return deleted_count