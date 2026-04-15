"""SQLite memory engine with full-text search."""
import sqlite3
import json
import os
from datetime import datetime
from .config import NEURAL_CORE_DB_PATH


class NeuralDB:
    """SQLite-backed memory storage with FTS5 full-text search."""

    def __init__(self, db_path=NEURAL_CORE_DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        # Auto-recreate on schema mismatch
        if os.path.exists(db_path):
            try:
                conn = sqlite3.connect(db_path)
                conn.execute("SELECT uuid FROM memories LIMIT 1")
                conn.close()
            except sqlite3.OperationalError:
                os.remove(db_path)

        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid TEXT UNIQUE NOT NULL,
                agent_id TEXT NOT NULL,
                timestamp REAL NOT NULL,
                content TEXT NOT NULL,
                mem_type TEXT DEFAULT 'short',
                importance REAL DEFAULT 0.5,
                metadata TEXT DEFAULT '{}'
            )
        """)
        try:
            c.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts
                USING fts5(content, content='memories', content_rowid='id')
            """)
        except sqlite3.OperationalError:
            pass

        # FTS5 sync triggers
        c.execute("""
            CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories
            BEGIN
                INSERT INTO memories_fts(rowid, content) VALUES (new.id, new.content);
            END
        """)
        c.execute("""
            CREATE TRIGGER IF NOT EXISTS memories_ad AFTER DELETE ON memories
            BEGIN
                INSERT INTO memories_fts(memories_fts, rowid, content)
                VALUES('delete', old.id, old.content);
            END
        """)
        c.execute("""
            CREATE TRIGGER IF NOT EXISTS memories_au AFTER UPDATE ON memories
            BEGIN
                INSERT INTO memories_fts(memories_fts, rowid, content)
                VALUES('delete', old.id, old.content);
                INSERT INTO memories_fts(rowid, content)
                VALUES (new.id, new.content);
            END
        """)
        self.conn.commit()

    def store(self, agent_id, content, uuid_val, mem_type='short',
              importance=0.5, metadata=None):
        """Store a memory entry."""
        c = self.conn.cursor()
        c.execute(
            """INSERT OR REPLACE INTO memories
               (uuid, agent_id, timestamp, content, mem_type, importance, metadata)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (uuid_val, agent_id, datetime.now().timestamp(), content,
             mem_type, importance, json.dumps(metadata or {}))
        )
        self.conn.commit()
        return c.lastrowid

    def search(self, agent_id, query, limit=5):
        """Search memories using LIKE (robust across platforms)."""
        c = self.conn.cursor()
        c.execute("""
            SELECT id, uuid, content, mem_type, importance, timestamp
            FROM memories
            WHERE agent_id = ? AND content LIKE ?
            ORDER BY (importance * 0.7 + (timestamp / 1000000000.0) * 0.3) DESC
            LIMIT ?
        """, (agent_id, f"%{query}%", limit))
        return [dict(r) for r in c.fetchall()]

    def get_short_term(self, agent_id, cutoff_ts):
        """Get short-term memories older than cutoff."""
        c = self.conn.cursor()
        c.execute(
            """SELECT id, content FROM memories
               WHERE agent_id = ? AND mem_type = 'short' AND timestamp < ?""",
            (agent_id, cutoff_ts)
        )
        return c.fetchall()

    def promote_to_long_term(self, mem_id):
        """Promote a memory from short-term to long-term."""
        c = self.conn.cursor()
        c.execute(
            """UPDATE memories SET mem_type = 'long', importance = importance + 0.2
               WHERE id = ?""",
            (mem_id,)
        )
        self.conn.commit()
