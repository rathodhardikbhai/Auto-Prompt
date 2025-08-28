from __future__ import annotations
import time

try:
    from prometheus_client import Counter, Histogram
    _PROM = True
except Exception:
    _PROM = False

if _PROM:
    REQUESTS = Counter("opt_requests_total", "Total optimization requests")
    LATENCY = Histogram("opt_latency_seconds", "Optimization latency", buckets=(0.01,0.05,0.1,0.2,0.5,1,2,5))
else:
    REQUESTS = None
    LATENCY = None

class LatencyTimer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self
    def __exit__(self, exc_type, exc, tb):
        self.elapsed = time.perf_counter() - self.t0
        if LATENCY:
            LATENCY.observe(self.elapsed)
