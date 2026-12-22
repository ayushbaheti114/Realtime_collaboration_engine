# Realtime Collaboration Engine
A multi-user rich-text editor using WebSockets and CRDT (Yjs) conflict resolution.

## Problem and objectives
Naive "send the whole text" sync lets one user overwrite another. Goals: concurrent editing without lost changes, live cursors and presence, persistence, reconnection, measured evaluation.

## Stack
React, Vite, Quill, Yjs, y-websocket, y-quill · Python 3.10+, FastAPI, pycrdt, Pydantic, SQLite.

## Setup (macOS; needs Python 3.10+ and Node 18+)
Terminal 1, from the project root:

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r backend/requirements.txt
    cd backend && uvicorn main:app --port 8000

Terminal 2, from the project root:

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173 in a normal and a private window. Create a document in one, join by room ID in the other.

## Testing
From the project root (venv active):

    python -m pytest tests -v
    python tests/evaluate.py

With the backend running, from `frontend/`: `npm run interop` (three real Yjs clients, offline merge).

Manual check: type in both windows at once; stop the backend, type in both, restart it, and confirm both texts merge.

## Results
See [docs/results.md](docs/results.md). Automated suite: 17 tests covering 1/2/3/5 users, concurrent insert and delete, any delivery order, duplicates, reconnection, restart persistence, invalid rooms and messages, presence removal.
Reconnection and correctness are pass/fail tests, not statistical success rates.

## Docs
[Architecture](docs/architecture.md) · [Conflict resolution](docs/conflict_resolution.md) · [Demo plan](docs/demo.md)

## Screenshots
Add your own to `screenshots/`.

## Limitations
- No authentication: anyone with the room ID can edit.
- One server process; scaling out needs a shared pub/sub.
- The full document is rewritten to SQLite on every update, on the event loop.
- A slow client can delay broadcasts to others.
- Offline edits live in tab memory and are lost if the tab closes.
- "Saved" means the server acknowledged an update, not necessarily your latest keystroke.
- After reconnecting, other users can take about 15 s to reappear in presence.

## Future scope
Authentication, IndexedDB offline storage, update log with compaction, Redis fan-out, browser end-to-end tests.
