import asyncio
import pytest
from conftest import Client, new_room, start_server

async def join(host, room, n):
    clients = [Client() for _ in range(n)]
    for c in clients:
        await c.connect(host, room)
    return clients

async def settle(clients):
    await asyncio.gather(*(c.pump() for c in clients))

@pytest.mark.parametrize("n", [1, 2, 3, 5])
def test_concurrent_insertions(server, n):
    async def run():
        room = new_room(server); cs = await join(server, room, n)
        await asyncio.gather(*(c.edit(lambda t, i=i: t.insert(0, f"<u{i}>")) for i, c in enumerate(cs)))
        await settle(cs)
        [late] = await join(server, room, 1)
        assert len({str(c.text) for c in cs + [late]}) == 1
        assert all(f"<u{i}>" in str(late.text) for i in range(n))
    asyncio.run(run())

def test_concurrent_overlapping_deletions(server):
    async def run():
        a, b = await join(server, new_room(server), 2)
        await a.edit(lambda t: t.insert(0, "0123456789")); await settle([a, b])
        await asyncio.gather(a.edit(lambda t: t.__delitem__(slice(2, 6))), b.edit(lambda t: t.__delitem__(slice(4, 8))))
        await settle([a, b])
        assert str(a.text) == str(b.text) == "0189"
    asyncio.run(run())

def test_reconnect_merges_offline_edits(server):
    async def run():
        room = new_room(server); a, b = await join(server, room, 2)
        await b.ws.close()
        b.text.insert(0, "[offline]")
        await a.edit(lambda t: t.insert(0, "[online]")); await a.pump()
        await b.connect(server, room); await a.pump()
        assert str(a.text) == str(b.text)
        assert "[offline]" in str(a.text) and "[online]" in str(a.text)
    asyncio.run(run())

def test_persists_across_server_restart(tmp_path):
    db = str(tmp_path / "p.db")
    async def write(host, room):
        [a] = await join(host, room, 1)
        assert str(a.text) == ""  # empty document
        await a.edit(lambda t: t.insert(0, "saved")); await a.pump(); await a.ws.close()
    async def read(host, room):
        [a] = await join(host, room, 1)
        assert str(a.text) == "saved"
    host, stop = start_server(db); room = new_room(host); asyncio.run(write(host, room)); stop()
    host, stop = start_server(db); asyncio.run(read(host, room)); stop()
