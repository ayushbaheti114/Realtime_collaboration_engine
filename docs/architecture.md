# Architecture
```mermaid
flowchart LR
  A[Browser A: Quill + Y.Doc] <-- WebSocket /ws/room --> S
  B[Browser B: Quill + Y.Doc] <-- WebSocket /ws/room --> S
  A -- REST /api/rooms --> S[FastAPI]
  S --> W[WebSocketManager: sync + presence]
  W --> D[DocumentManager: pycrdt replica]
  D --> Q[(SQLite)]
```
- Quill is the editor; y-quill maps its edits to the shared Y.Text.
- y-websocket sends updates, reconnects, and carries presence ("awareness").
- WebSocketManager relays messages and removes presence on disconnect.
- DocumentManager validates rooms and holds a server replica.
- SQLite stores one CRDT state per room.

Flow: create or check room, open socket, exchange state vectors (what each side has), send only missing updates, then stream live updates which are applied, saved, relayed and acknowledged.
