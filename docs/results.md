# Measured results
Localhost loopback, one server process, Python clients, sequential edits, Linux x86_64, Python 3.12.3.
These are not internet or browser-rendering latencies. Rerun on your machine with `python tests/evaluate.py`.

| Clients | Deliveries | Median ms | p95 ms | All replicas identical |
|---|---|---|---|---|
| 2 | 50 | 0.50 | 0.73 | yes |
| 3 | 100 | 0.60 | 1.82 | yes |
| 5 | 200 | 0.64 | 0.88 | yes |
| 10 | 450 | 0.78 | 0.92 | yes |
| 20 | 950 | 1.41 | 2.73 | yes |

![latency](latency.png)
