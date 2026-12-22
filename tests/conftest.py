import asyncio, socket, sys, threading, time
from pathlib import Path
import httpx, pytest, uvicorn, websockets
from pycrdt import Doc, Text, create_sync_message, create_update_message, handle_sync_message

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))
from main import create_app

def start_server(db):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(create_app(db), port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True); thread.start()
    while not server.started:
        time.sleep(0.01)
    def stop():
        server.should_exit = True; thread.join()
    return f"127.0.0.1:{port}", stop

@pytest.fixture
def server(tmp_path):
    host, stop = start_server(str(tmp_path / "t.db"))
    yield host
    stop()

def new_room(host):
    return httpx.post(f"http://{host}/api/rooms").json()["room_id"]

class Client:
    """A real peer: own CRDT replica, real socket, same protocol as the browser."""
    def __init__(self):
        self.doc = Doc()
        self.text = self.doc.get("quill", type=Text)

    async def connect(self, host, room):
        self.ws = await websockets.connect(f"ws://{host}/ws/{room}")
        await self.ws.send(create_sync_message(self.doc))
        await self.pump()

    async def pump(self, idle=0.2):
        try:
            while True:
                msg = await asyncio.wait_for(self.ws.recv(), idle)
                if msg[0] == 0:
                    reply = handle_sync_message(msg[1:], self.doc)
                    if reply:
                        await self.ws.send(reply)
        except asyncio.TimeoutError:
            pass

    async def edit(self, fn):
        before = self.doc.get_state()
        fn(self.text)
        await self.ws.send(create_update_message(self.doc.get_update(before)))
