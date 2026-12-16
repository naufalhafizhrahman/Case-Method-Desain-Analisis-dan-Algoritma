"""Program Dinamis multitahap (DP maju) untuk knapsack satu-bahan-per-kelompok.

Tahap k      : kelompok pangan ke-k (k = 1..G)
Status y     : anggaran yang tersedia (dalam satuan `unit` rupiah)
Keputusan x_k: bahan j pada kelompok k yang dipilih

Relasi rekurens (lihat materi Program Dinamis, Persoalan 1 dan 2):
    f_0(y) = 0                                   , y = 0, 1, ..., M
    f_k(y) = max_{j in G_k, w_kj <= y} { p_kj + f_{k-1}(y - w_kj) }
    f_k(y) = -inf jika tidak ada bahan di G_k yang muat
Solusi optimum = f_G(M); menu direkonstruksi mundur dari tabel keputusan.

Kompleksitas waktu O(n * M) dan ruang O(G * M), dengan n = total bahan,
G = jumlah kelompok, M = anggaran dalam satuan `unit` (pseudo-polinomial).
"""

from __future__ import annotations

import math
from typing import List, Tuple

from .model import Instance, Solution

NEG = float("-inf")


def _scaled_cost(cost: int, unit: int) -> int:
    # dibulatkan ke atas agar solusi tetap layak pada harga rupiah sebenarnya
    return math.ceil(cost / unit)


def dp_multistage(inst: Instance, unit: int = 1) -> Solution:
    W = inst.budget // unit
    f_prev = [0.0] * (W + 1)
    decisions: List[List[int]] = []

    for g in inst.groups:
        items = inst.items[g]
        f_cur = [NEG] * (W + 1)
        dec = [-1] * (W + 1)
        for j, it in enumerate(items):
            c = _scaled_cost(it.cost, unit)
            p = it.profit
            if c > W:
                continue
            for y in range(c, W + 1):
                prev = f_prev[y - c]
                if prev != NEG:
                    val = prev + p
                    if val > f_cur[y]:
                        f_cur[y] = val
                        dec[y] = j
        decisions.append(dec)
        f_prev = f_cur

    if f_prev[W] == NEG:
        return Solution("Program Dinamis", [], False, {"W": W, "cells": len(inst.groups) * (W + 1)})

    # Di antara semua solusi optimal, ambil yang termurah: f_G(y) monoton naik
    # terhadap y, sehingga y* terkecil dengan f_G(y*) = f_G(M) adalah biaya minimum.
    best = f_prev[W]
    y_star = W
    for y in range(W + 1):
        if f_prev[y] >= best - 1e-9:
            y_star = y
            break

    # rekonstruksi mundur
    chosen = []
    y = y_star
    for k in range(len(inst.groups) - 1, -1, -1):
        g = inst.groups[k]
        j = decisions[k][y]
        it = inst.items[g][j]
        chosen.append(it)
        y -= _scaled_cost(it.cost, unit)
    chosen.reverse()
    return Solution(
        "Program Dinamis",
        chosen,
        True,
        {"W": W, "cells": len(inst.groups) * (W + 1), "f_opt": f_prev[W]},
    )


def dp_table(inst: Instance, unit: int = 1) -> Tuple[List[List[float]], List[List[int]]]:
    """Kembalikan tabel f_k(y) dan tabel keputusan, untuk visualisasi instans kecil."""
    W = inst.budget // unit
    f_rows = [[0.0] * (W + 1)]
    dec_rows: List[List[int]] = []
    for g in inst.groups:
        f_prev = f_rows[-1]
        f_cur = [NEG] * (W + 1)
        dec = [-1] * (W + 1)
        for j, it in enumerate(inst.items[g]):
            c = _scaled_cost(it.cost, unit)
            for y in range(c, W + 1):
                if f_prev[y - c] != NEG and f_prev[y - c] + it.profit > f_cur[y]:
                    f_cur[y] = f_prev[y - c] + it.profit
                    dec[y] = j
        f_rows.append(f_cur)
        dec_rows.append(dec)
    return f_rows, dec_rows
