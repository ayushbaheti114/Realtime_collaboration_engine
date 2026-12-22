"""Measures propagation latency and convergence. Writes docs/results.md and docs/latency.png."""
import asyncio, platform, statistics, tempfile, time
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from conftest import Client, new_room, start_server

async def run(host, n, rounds=50):
    room = new_room(host); cs = [Client() for _ in range(n)]
    for c in cs:
        await c.connect(host, room)
    await asyncio.gather(*(c.pump() for c in cs))
    lat = []
    for r in range(rounds):
        start = time.perf_counter()
        await cs[r % n].edit(lambda t: t.insert(0, "x"))
        async def receive(c):
            from pycrdt import handle_sync_message
            msg = await asyncio.wait_for(c.ws.recv(), 5)
            handle_sync_message(msg[1:], c.doc)
            lat.append((time.perf_counter() - start) * 1000)
        await asyncio.gather(*(receive(c) for i, c in enumerate(cs) if i != r % n))
        await asyncio.wait_for(cs[r % n].ws.recv(), 5)  # saved ack
    ok = len({str(c.text) for c in cs}) == 1 and len(str(cs[0].text)) == rounds
    for c in cs:
        await c.ws.close()
    lat.sort()
    return n, len(lat), statistics.median(lat), lat[int(len(lat) * .95)], ok

host, stop = start_server(str(Path(tempfile.mkdtemp()) / "e.db"))
rows = [asyncio.run(run(host, n)) for n in (2, 3, 5, 10, 20)]
stop()
docs = Path(__file__).parents[1] / "docs"
table = "\n".join(f"| {n} | {d} | {m:.2f} | {p:.2f} | {'yes' if ok else 'NO'} |" for n, d, m, p, ok in rows)
(docs / "results.md").write_text(f"""# Measured results
Localhost loopback, one server process, Python clients, sequential edits, {platform.system()} {platform.machine()}, Python {platform.python_version()}.
These are not internet or browser-rendering latencies. Rerun on your machine with `python tests/evaluate.py`.

| Clients | Deliveries | Median ms | p95 ms | All replicas identical |
|---|---|---|---|---|
{table}

![latency](latency.png)
""")
for i, label in ((2, "median"), (3, "p95")):
    plt.plot([r[0] for r in rows], [r[i] for r in rows], marker="o", label=label)
plt.xlabel("connected clients"); plt.ylabel("latency (ms)"); plt.legend(); plt.savefig(docs / "latency.png", dpi=120)
print(table)
