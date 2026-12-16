"""Algoritma Greedy untuk knapsack multitahap (satu bahan per kelompok).

Mengikuti tiga strategi pada materi Integer Knapsack:
  - by profit  : pilih objek dengan keuntungan p terbesar
  - by weight  : pilih objek dengan bobot w (harga) terkecil
  - by density : pilih objek dengan p/w terbesar

Seluruh bahan diurutkan sekali menurut kriteria strategi, lalu dipindai satu
per satu. Sebuah bahan diambil jika kelompoknya belum terisi dan harganya
masih muat setelah menyisakan dana minimum untuk kelompok lain yang belum
terisi (agar menu tetap lengkap). Keputusan tidak pernah ditinjau ulang.
Kompleksitas: O(n log n) untuk pengurutan + O(n) untuk pemindaian.
"""

from __future__ import annotations

from typing import Callable, Dict

from .model import Instance, Item, Solution

STRATEGIES: Dict[str, Callable[[Item], tuple]] = {
    # kunci pengurutan menaik (ascending); tie-breaker dibuat deterministik
    "profit": lambda it: (-it.profit, it.cost, it.name),
    "weight": lambda it: (it.cost, -it.profit, it.name),
    "density": lambda it: (-round(it.density, 7), -it.profit, it.name),
}

LABELS = {
    "profit": "Greedy by Profit",
    "weight": "Greedy by Weight",
    "density": "Greedy by Density",
}


def greedy(inst: Instance, strategy: str) -> Solution:
    if strategy not in STRATEGIES:
        raise ValueError(f"strategi tidak dikenal: {strategy}")
    order = sorted(inst.all_items(), key=STRATEGIES[strategy])

    min_cost = {g: inst.min_cost(g) for g in inst.groups}
    unfilled = set(inst.groups)
    remaining = inst.budget
    chosen = {}
    for it in order:
        if not unfilled:
            break
        if it.group not in unfilled:
            continue
        reserve = sum(min_cost[g] for g in unfilled if g != it.group)
        if it.cost + reserve <= remaining:
            chosen[it.group] = it
            unfilled.discard(it.group)
            remaining -= it.cost

    picked = [chosen[g] for g in inst.groups if g in chosen]
    return Solution(
        algorithm=LABELS[strategy],
        chosen=picked,
        feasible=not unfilled,
    )
