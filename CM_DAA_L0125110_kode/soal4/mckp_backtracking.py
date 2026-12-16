"""Soal 4 - Paradigma pembanding runut-balik (d1 mod 4 = 0) untuk persoalan final project MBG.

Persoalan: pilih tepat satu bahan-porsi dari setiap kelompok pangan sehingga skor gizi maksimum
dan total harga <= anggaran M (multiple-choice knapsack problem, MCKP).
Paket `mbg/` dan `data/bahan.csv` disalin dari repositori tim (mbg-optimizer) tanpa diubah.
"""
from __future__ import annotations

import time

from mbg.data import build_instance, load_foods
from mbg.dp import dp_multistage, _scaled_cost
from mbg.greedy import greedy, STRATEGIES
from mbg.bruteforce import brute_force
from mbg.model import Instance

AKG_KEY = "7-9 tahun"
M = 6000
PICK = {
    "Makanan Pokok": ["Beras SPHP Medium 50 g", "Beras SPHP Medium 100 g"],
    "Lauk Hewani": ["Telur Ayam Ras 60 g", "Daging Ayam Ras 100 g"],
    "Sayur": ["Kangkung 75 g", "Kangkung 150 g"],
}


def small_instance(budget=M):
    base = build_instance(load_foods(), AKG_KEY, budget)
    items = {g: [it for it in base.items[g] if it.name in names] for g, names in PICK.items()}
    return Instance(groups=list(PICK), items=items, budget=budget)


def backtracking(inst: Instance, use_bound=True, trace=None):
    """Runut-balik rekursif.

    x_k        : indeks bahan yang dipilih pada kelompok k
    T(k)       : semua bahan kelompok k, menurut urutan daftar (porsi kecil dahulu)
    B1 (layak) : C + w_kj + sum_{l>k} min w_l <= M
    B2 (batas) : P + p_kj + sum_{l>k} max p_l > P_terbaik
    """
    G = inst.groups
    min_rest = [sum(inst.min_cost(g) for g in G[k + 1:]) for k in range(len(G))]
    max_rest = [sum(max(it.profit for it in inst.items[g]) for g in G[k + 1:]) for k in range(len(G))]
    best = {"p": float("-inf"), "x": None, "c": None}
    stat = {"generated": 1, "killed_B1": 0, "killed_B2": 0, "leaves": 0}
    counter = [1]

    def rec(k, x, C, P, parent):
        if k == len(G):
            stat["leaves"] += 1
            if P > best["p"] + 1e-12:
                best.update(p=P, x=list(x), c=C)
                if trace is not None:
                    trace.append((parent, "", "", "", "", "", f"daun: solusi baru, P* = {P:.3f}"))
            return
        for j, it in enumerate(inst.items[G[k]]):
            counter[0] += 1
            node = counter[0]
            stat["generated"] += 1
            C2, P2 = C + it.cost, P + it.profit
            ok1 = C2 + min_rest[k] <= inst.budget
            ub = P2 + max_rest[k]
            ok2 = (not use_bound) or ub > best["p"] + 1e-12
            if trace is not None:
                act = "lanjut" if ok1 and ok2 else ("mati (B1)" if not ok1 else "mati (B2)")
                trace.append((node, f"x{k + 1}={j + 1}: {it.name}", C2, C2 + min_rest[k], round(P2, 3), round(ub, 3),
                              act + ("" if best['p'] == float('-inf') else f"  [P*={best['p']:.3f}]")))
            if not ok1:
                stat["killed_B1"] += 1
                continue
            if not ok2:
                stat["killed_B2"] += 1
                continue
            x.append(j)
            rec(k + 1, x, C2, P2, node)
            x.pop()

    rec(0, [], 0, 0.0, 1)
    return best, stat


def dp_counts(inst: Instance, unit: int):
    W = inst.budget // unit
    cells = len(inst.groups) * (W + 1)
    relax = sum(max(0, W - _scaled_cost(it.cost, unit) + 1) for it in inst.all_items())
    return W, cells, relax


def timeit(fn, rep=2000):
    t = time.perf_counter()
    for _ in range(rep):
        fn()
    return (time.perf_counter() - t) / rep * 1e6


if __name__ == "__main__":
    inst = small_instance()
    print(f"Instansi: skenario {AKG_KEY}, M = Rp{M}, n = {inst.n}, G = {len(inst.groups)}")
    for g in inst.groups:
        for j, it in enumerate(inst.items[g], 1):
            print(f"  {g:<14} x={j}: {it.name:<26} w = {it.cost:>5}  p = {it.profit:.3f}")

    tr = []
    best, st = backtracking(inst, True, tr)
    print("\nJejak runut-balik (simpul, keputusan, C, C+sisa_min, P, batas atas, aksi):")
    for r in tr:
        print("  ", r)
    print("Solusi runut-balik:", [inst.items[g][j].name for g, j in zip(inst.groups, best["x"])],
          f"biaya = {best['c']}, skor = {best['p']:.3f}", st)
    b2, st2 = backtracking(inst, False)
    print("Tanpa B2 (hanya kelayakan):", st2, f"skor = {b2['p']:.3f}")

    print("\nAlgoritma tim pada instansi yang sama:")
    bf = brute_force(inst)
    for s in STRATEGIES:
        sol = greedy(inst, s)
        gap = 100 * (bf.total_profit - sol.total_profit) / bf.total_profit
        print(f"  {sol.algorithm:<18}: {[it.name for it in sol.chosen]}, biaya = {sol.total_cost}, "
              f"skor = {sol.total_profit:.3f}, gap = {gap:.2f}%, langkah = sort 6 bahan + pindai <= 6")
    for u in (1, 500):
        sol = dp_multistage(inst, u)
        W, cells, relax = dp_counts(inst, u)
        print(f"  Program Dinamis u={u:<3}: {[it.name for it in sol.chosen]}, biaya = {sol.total_cost}, "
              f"skor = {sol.total_profit:.3f}, W = {W}, sel tabel = {cells}, relaksasi = {relax}")
    print(f"  Exhaustive: skor = {bf.total_profit:.3f}, kombinasi = 8")

    print("\nWaktu rata-rata (mikrodetik, satu instansi):")
    print(f"  runut-balik      : {timeit(lambda: backtracking(inst)):.1f}")
    print(f"  Greedy by Density: {timeit(lambda: greedy(inst, 'density')):.1f}")
    print(f"  PD u=1           : {timeit(lambda: dp_multistage(inst, 1), 50):.1f}")

    print("\nPerbandingan pada data riil penuh (5 kelompok, 59 bahan-porsi, M = Rp8.000):")
    full = build_instance(load_foods(), AKG_KEY, 8000)
    tb = time.perf_counter(); bfull, sfull = backtracking(full); tb = time.perf_counter() - tb
    sp = 1
    for g in full.groups:
        sp *= len(full.items[g])
    dpf = dp_multistage(full, 1)
    print(f"  ruang solusi = {sp} kombinasi; runut-balik membangkitkan {sfull['generated']} simpul "
          f"({sfull['leaves']} daun), skor = {bfull['p']:.3f}, waktu = {tb * 1000:.1f} ms")
    print(f"  PD u=1: skor = {dpf.total_profit:.3f}, sel = {dp_counts(full, 1)[1]}, relaksasi = {dp_counts(full, 1)[2]}")
