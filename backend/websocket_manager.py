"""y-websocket wire protocol: sync (0), awareness (1), query awareness (3), plus saved ack (100)."""
import asyncio
from pycrdt import create_sync_message, handle_sync_message

SYNC, AWARENESS, QUERY_AWARENESS, SAVED = 0, 1, 3, 100

def read_uint(b, i):
    n = shift = 0
    while True:
        byte = b[i]; i += 1
        n |= (byte & 0x7F) << shift; shift += 7
        if byte < 0x80:
            return n, i

def write_uint(n):
    out = bytearray()
    while n > 0x7F:
        out.append(0x80 | (n & 0x7F)); n >>= 7
    out.append(n)
    return bytes(out)

def read_bytes(b, i):
    n, i = read_uint(b, i)
    if i + n > len(b):
        raise ValueError("truncated message")
    return b[i:i + n], i + n

def decode_awareness(msg):
    body, _ = read_bytes(msg, 1)
    count, i = read_uint(body, 0)
    for _ in range(count):
        client, i = read_uint(body, i)
        clock, i = read_uint(body, i)
        state, i = read_bytes(body, i)
        yield client, clock, state

def encode_awareness(entries):
    body = write_uint(len(entries))
    for client, clock, state in entries:
        body += write_uint(client) + write_uint(clock) + write_uint(len(state)) + state
    return bytes([AWARENESS]) + write_uint(len(body)) + body

class Room:
    def __init__(self):
        self.clients = {}    # websocket -> (send lock, set of awareness ids it owns)
        self.awareness = {}  # client id -> (clock, state bytes)

class WebSocketManager:
    def __init__(self, documents):
        self.documents, self.rooms = documents, {}

    async def _send(self, room, ws, data):
        entry = room.clients.get(ws)
        if not entry:
            return
        try:
            async with entry[0]:
                await ws.send_bytes(data)
        except Exception:
            pass  # the receive loop of that socket performs cleanup

    async def _broadcast(self, room, data, skip=None):
        for ws in list(room.clients):
            if ws is not skip:
                await self._send(room, ws, data)

    async def connect(self, name, ws):
        room = self.rooms.setdefault(name, Room())
        room.clients[ws] = (asyncio.Lock(), set())
        await self._send(room, ws, create_sync_message(self.documents.get(name)))
        if room.awareness:
            await self._send(room, ws, encode_awareness([(c, k, s) for c, (k, s) in room.awareness.items()]))

    async def handle(self, name, ws, msg):
        room, kind = self.rooms[name], msg[0]
        if kind == SYNC:
            sub = msg[1]
            if sub not in (0, 1, 2):
                raise ValueError("unknown sync type")
            read_bytes(msg, 2)  # length check
            reply = handle_sync_message(msg[1:], self.documents.get(name))
            if reply:
                await self._send(room, ws, reply)
            if sub in (1, 2):  # carries an update: persist, relay, acknowledge
                self.documents.save(name)
                await self._broadcast(room, bytes([SYNC, 2]) + msg[2:], skip=ws)
                await self._send(room, ws, bytes([SAVED]))
        elif kind == AWARENESS:
            for client, clock, state in decode_awareness(msg):
                if state == b"null":
                    room.awareness.pop(client, None)
                else:
                    room.awareness[client] = (clock, state)
                    room.clients[ws][1].add(client)
            await self._broadcast(room, msg, skip=ws)
        elif kind == QUERY_AWARENESS:
            await self._send(room, ws, encode_awareness([(c, k, s) for c, (k, s) in room.awareness.items()]))
        else:
            raise ValueError("unknown message type")

    async def disconnect(self, name, ws):
        room = self.rooms.get(name)
        if not room or ws not in room.clients:
            return
        _, owned = room.clients.pop(ws)
        gone = [(c, room.awareness.pop(c)[0], b"null") for c in owned if c in room.awareness]
        if gone:
            await self._broadcast(room, encode_awareness(gone))
        if not room.clients:
            self.rooms.pop(name, None)
            self.documents.docs.pop(name, None)  # already persisted
