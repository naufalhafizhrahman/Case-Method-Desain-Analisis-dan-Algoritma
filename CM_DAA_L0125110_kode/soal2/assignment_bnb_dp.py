"""Soal 2 - Penugasan asisten praktikum: branch and bound (matriks tereduksi) dan program dinamis.
Varian NIM L0125110: d2 = 1 -> A(a,1) = 11 - 1 = 10, A(c,3) = 1 + 2 = 3.
"""
from itertools import permutations
from functools import lru_cache

INF = float("inf")
NAMES = "abcd"
d2 = 1
C = [
    [11 - d2, 9, 13, 9],
    [12, 2, 14, 12],
    [10, 12, d2 + 2, 5],
    [12, 3, 12, 13],
]
n = len(C)


def fmt(M):
    out = []
    for r, row in enumerate(M):
        out.append(f"  {NAMES[r]} | " + " ".join(f"{'∞' if x == INF else int(x):>3}" for x in row))
    return "\n".join(out)


def reduce(M):
    M = [row[:] for row in M]
    r = 0
    rows, cols = [], []
    for i in range(n):
        m = min(M[i])
        if m != INF and m > 0:
            M[i] = [x - m if x != INF else INF for x in M[i]]
            r += m
            rows.append((NAMES[i], m))
    for j in range(n):
        m = min(M[i][j] for i in range(n))
        if m != INF and m > 0:
            for i in range(n):
                if M[i][j] != INF:
                    M[i][j] -= m
            r += m
            cols.append((j + 1, m))
    return M, r, rows, cols


def branch_and_bound():
    log = []
    R0, r0, rows, cols = reduce(C)
    nodes = {1: dict(M=R0, cost=r0, level=0, assign=(), parent=None)}
    log.append(f"Simpul 1 (akar): reduksi baris {rows}, kolom {cols}, r = {r0}, ĉ = {r0}\n{fmt(R0)}")
    live = [1]
    counter = 1
    expanded = []
    while True:
        e = min(live, key=lambda k: (nodes[k]["cost"], k))
        live.remove(e)
        E = nodes[e]
        if E["level"] == n:
            log.append(f"Simpul-E terpilih = simpul {e} (daun) -> berhenti")
            return nodes, e, counter, expanded, log
        expanded.append(e)
        i = E["level"]
        log.append(f"\nEkspansi simpul-E {e} (ĉ = {E['cost']}), menetapkan kelas untuk asisten {NAMES[i]}")
        used = set(E["assign"])
        for j in range(n):
            if j in used:
                continue
            counter += 1
            Aij = E["M"][i][j]
            M = [row[:] for row in E["M"]]
            for k in range(n):
                M[i][k] = INF
                M[k][j] = INF
            M2, r, rws, cls = reduce(M)
            cost = E["cost"] + Aij + r
            nodes[counter] = dict(M=M2, cost=cost, level=i + 1, assign=E["assign"] + (j,), parent=e)
            live.append(counter)
            log.append(
                f"  Simpul {counter}: {NAMES[i]}->K{j + 1}; A({NAMES[i]},{j + 1}) = {int(Aij)}; "
                f"reduksi baris {rws}, kolom {cls}, r = {r}; ĉ = {E['cost']} + {int(Aij)} + {r} = {cost}\n{fmt(M2)}"
            )
        log.append(f"  simpul hidup: {sorted(((nodes[k]['cost'], k) for k in live))}")


@lru_cache(maxsize=None)
def f(k, S):
    if k == n:
        return 0, None
    best = (INF, None)
    for j in range(n):
        if S >> j & 1:
            v = C[k][j] + f(k + 1, S & ~(1 << j))[0]
            if v < best[0]:
                best = (v, j)
    return best


def setname(S):
    return "{" + ",".join(str(j + 1) for j in range(n) if S >> j & 1) + "}"


if __name__ == "__main__":
    print("Matriks ongkos:\n" + fmt(C))
    nodes, leaf, gen, expanded, log = branch_and_bound()
    print("\n".join(log))
    a = nodes[leaf]["assign"]
    print(f"\nPenugasan B&B: " + ", ".join(f"{NAMES[i]}->K{j + 1}" for i, j in enumerate(a)),
          f"total = {sum(C[i][j] for i, j in enumerate(a))}, simpul dibangkitkan = {gen}, simpul diekspansi = {expanded}")

    print("\nProgram dinamis f(k,S):")
    for k in range(n, -1, -1):
        size = n - k
        for S in range(1 << n):
            if bin(S).count("1") == size:
                v, j = f(k, S)
                if k < n:
                    detail = ", ".join(
                        f"K{jj + 1}:{C[k][jj]}+{f(k + 1, S & ~(1 << jj))[0]}={C[k][jj] + f(k + 1, S & ~(1 << jj))[0]}"
                        for jj in range(n) if S >> jj & 1)
                    print(f"  f({k + 1},{setname(S)}) [asisten {NAMES[k]}] = {v}, j* = K{j + 1}   ({detail})")
                else:
                    print(f"  f({k + 1},{{}}) = 0 (basis)")
    S, k, plan = (1 << n) - 1, 0, []
    while k < n:
        v, j = f(k, S)
        plan.append(f"{NAMES[k]}->K{j + 1}")
        S &= ~(1 << j)
        k += 1
    print("Rekonstruksi DP:", ", ".join(plan), "total =", f(0, (1 << n) - 1)[0])

    best = min(permutations(range(n)), key=lambda p: sum(C[i][p[i]] for i in range(n)))
    allopt = [p for p in permutations(range(n)) if sum(C[i][p[i]] for i in range(n)) == sum(C[i][best[i]] for i in range(n))]
    print("Brute force: 24 permutasi, optimum =", sum(C[i][best[i]] for i in range(n)),
          "solusi optimum:", [", ".join(f"{NAMES[i]}->K{p[i] + 1}" for i in range(n)) for p in allopt])
