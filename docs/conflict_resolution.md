# Conflict resolution
**Real-time collaboration:** several people edit one document and see each other's changes as they happen.

**WebSocket:** one long-lived, two-way connection, so the server can push changes without page refreshes.

**Why conflicts matter:** A and B both see "cat". A inserts at position 3, B deletes position 0. Positions sent blindly now point at the wrong characters.

**CRDT (Conflict-free Replicated Data Type):** a data structure whose replicas reach the same state once they have the same updates, in any order. Yjs (YATA algorithm) gives each inserted item a unique ID (client, clock) and records its neighbours, not a numeric position.
- Concurrent inserts at one place: both are kept, ordered by the same deterministic rule everywhere.
- Deletes: the item is marked deleted (tombstone), so neighbouring inserts still have an anchor. Deleting twice has no further effect.
- Out of order: an update whose dependencies are missing waits until they arrive.
- Duplicates: already-known IDs are ignored.
- Offline: on reconnect both sides swap state vectors and send what is missing.

**OT (Operational Transformation):** rewrites each operation against concurrent ones (e.g. shifts an insert index) before applying it, usually with a central server fixing the order.

| | CRDT | OT |
|---|---|---|
| Ordering | Any order | Usually server-ordered |
| Complexity | In the data structure | In transform functions |
| Overhead | IDs and tombstones | Small operations |
| Offline | Natural | Harder |

**Why CRDT here:** offline merging and a mature, tested library (Yjs; pycrdt wraps its Rust port, Yrs).

**Limits:** convergence does not guarantee the result matches anyone's intent (two rewrites of a sentence both survive); metadata grows with history; CRDTs do not handle permissions.
