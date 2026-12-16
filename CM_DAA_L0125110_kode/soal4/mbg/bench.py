"""Pengukuran waktu eksekusi dan memori puncak."""

from __future__ import annotations

import gc
import statistics
import time
import tracemalloc
from typing import Callable, Tuple


def measure(fn: Callable[[], object], repeats: int = 5) -> Tuple[object, float, float]:
    """Kembalikan (hasil, median waktu ms, memori puncak KiB).

    Waktu diukur dengan time.perf_counter (GC dimatikan selama pengukuran);
    memori diukur terpisah dengan tracemalloc agar overhead tracemalloc tidak
    ikut terhitung dalam waktu.
    """
    times = []
    result = None
    gc.collect()
    gc_was_enabled = gc.isenabled()
    gc.disable()
    try:
        for _ in range(repeats):
            t0 = time.perf_counter()
            result = fn()
            times.append((time.perf_counter() - t0) * 1000.0)
    finally:
        if gc_was_enabled:
            gc.enable()

    gc.collect()
    tracemalloc.start()  # mulai baru: puncak memori otomatis dari nol
    if hasattr(tracemalloc, "reset_peak"):  # tersedia sejak Python 3.9
        tracemalloc.reset_peak()
    fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, statistics.median(times), peak / 1024.0
