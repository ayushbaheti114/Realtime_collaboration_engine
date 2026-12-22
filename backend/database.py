"""SQLite persistence: one row per room holding the full Yjs state."""
import os, sqlite3

class Database:
    def __init__(self, path=None):
        self.conn = sqlite3.connect(path or os.getenv("RCE_DB", "rce.db"), check_same_thread=False)
        self.conn.execute("CREATE TABLE IF NOT EXISTS docs(room TEXT PRIMARY KEY, state BLOB)")
        self.conn.commit()

    def create(self, room):
        with self.conn:
            self.conn.execute("INSERT INTO docs VALUES(?, NULL)", (room,))

    def exists(self, room):
        return self.conn.execute("SELECT 1 FROM docs WHERE room=?", (room,)).fetchone() is not None

    def load(self, room):
        row = self.conn.execute("SELECT state FROM docs WHERE room=?", (room,)).fetchone()
        return row[0] if row else None

    def save(self, room, state):
        with self.conn:
            self.conn.execute("UPDATE docs SET state=? WHERE room=?", (state, room))
