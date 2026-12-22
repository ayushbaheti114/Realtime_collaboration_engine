import asyncio
import httpx, pytest, websockets
from conftest import Client, new_room
from websocket_manager import decode_awareness, encode_awareness

def test_invalid_room(server):
    assert httpx.get(f"http://{server}/api/rooms/nope").status_code == 404
    async def run():
        ws = await websockets.connect(f"ws://{server}/ws/ffffffffff")
        with pytest.raises(websockets.ConnectionClosed) as e:
            await ws.recv()
        assert e.value.rcvd.code == 4404
    asyncio.run(run())

@pytest.mark.parametrize("bad", [b"", b"\x09", b"\x00\x07\x00", b"\x00\x02\x05ab", b"\x00\x02\x03\xff\xff\xff", "text"])
def test_invalid_message_does_not_harm_others(server, bad):
    async def run():
        room = new_room(server); good, evil = Client(), Client()
        await good.connect(server, room); await evil.connect(server, room)
        await evil.ws.send(bad)
        with pytest.raises(websockets.ConnectionClosed):
            while True:
                await asyncio.wait_for(evil.ws.recv(), 2)
        await good.edit(lambda t: t.insert(0, "ok")); await good.pump()
        late = Client(); await late.connect(server, room)
        assert str(late.text) == "ok"
    asyncio.run(run())

def test_presence_removed_on_disconnect(server):
    async def run():
        room = new_room(server); a, b = Client(), Client()
        await a.connect(server, room); await b.connect(server, room)
        await a.ws.send(encode_awareness([(42, 1, b'{"user":{"name":"A"}}')]))
        assert list(decode_awareness(await b.ws.recv()))[0][0] == 42
        await a.ws.close()
        assert list(decode_awareness(await b.ws.recv())) == [(42, 1, b"null")]
    asyncio.run(run())
