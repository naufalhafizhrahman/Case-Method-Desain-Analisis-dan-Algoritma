"""Exhaustive search, hanya untuk memverifikasi kebenaran DP pada instans kecil.

Menelusuri seluruh kombinasi satu-bahan-per-kelompok: O(prod |G_k|).
"""

from __future__ import annotations

import itertools

from .model import Instance, Solution


def brute_force(inst: Instance) -> Solution:
    best, best_p = None, float("-inf")
    for combo in itertools.product(*(inst.items[g] for g in inst.groups)):
        cost = sum(it.cost for it in combo)
        if cost <= inst.budget:
            p = sum(it.profit for it in combo)
            if p > best_p + 1e-12:
                best, best_p = combo, p
    if best is None:
        return Solution("Exhaustive Search", [], False)
    return Solution("Exhaustive Search", list(best), True)
