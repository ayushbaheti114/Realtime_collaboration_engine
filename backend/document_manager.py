"""Server-side CRDT replicas (pycrdt = Python bindings for Yrs, the Rust Yjs)."""
import re, secrets
from pycrdt import Doc

ROOM_RE = re.compile(r"^[a-f0-9]{10}$")

class DocumentManager:
    def __init__(self, db):
        self.db, self.docs = db, {}

    def create_room(self):
        room = secrets.token_hex(5)
        self.db.create(room)
        return room

    def valid(self, room):
        return bool(ROOM_RE.match(room)) and self.db.exists(room)

    def get(self, room):
        if room not in self.docs:
            doc = Doc()
            state = self.db.load(room)
            if state:
                doc.apply_update(state)
            self.docs[room] = doc
        return self.docs[room]

    def save(self, room):
        self.db.save(room, self.docs[room].get_update())
