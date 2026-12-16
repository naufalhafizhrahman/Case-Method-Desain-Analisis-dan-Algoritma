"""Soal 1a - Penelusuran binary search dan interpolation search (indeks mulai 1).
Varian NIM L0125110: d1 = 0 -> KP = 19, KQ = 11.
"""

P = [12, 19, 27, 33, 41, 48, 56, 62, 70, 77, 85, 93]
Q = [2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17, 2048]
KP, KQ = 19, 11


def A(arr, k):
    return arr[k - 1]


def binary_trace(arr, K):
    i, j, rows = 1, len(arr), []
    while i <= j:
        mid = (i + j) // 2
        v = A(arr, mid)
        if v == K:
            rows.append((i, j, mid, v, "A(mid) = K, ketemu"))
            return mid, rows
        if v < K:
            rows.append((i, j, mid, v, f"A(mid) < K, i <- {mid + 1}"))
            i = mid + 1
        else:
            rows.append((i, j, mid, v, f"A(mid) > K, j <- {mid - 1}"))
            j = mid - 1
    return -1, rows


def interpolation_trace(arr, K):
    i, j, rows = 1, len(arr), []
    while i <= j:
        ai, aj = A(arr, i), A(arr, j)
        if ai == aj:
            mid = i
        else:
            mid = i + ((j - i) * (K - ai)) // (aj - ai)
        v = A(arr, mid)
        if v == K:
            rows.append((i, j, mid, v, "A(mid) = K, ketemu"))
            return mid, rows
        if v < K:
            rows.append((i, j, mid, v, f"A(mid) < K, i <- {mid + 1}"))
            i = mid + 1
        else:
            rows.append((i, j, mid, v, f"A(mid) > K, j <- {mid - 1}"))
            j = mid - 1
    return -1, rows


def show(title, res):
    idx, rows = res
    print(title)
    print(f"{'langkah':>7} {'i':>3} {'j':>3} {'mid':>4} {'A(mid)':>7}  keputusan")
    for n, (i, j, m, v, d) in enumerate(rows, 1):
        print(f"{n:>7} {i:>3} {j:>3} {m:>4} {v:>7}  {d}")
    print(f"idx = {idx}, jumlah probe = {len(rows)}\n")


if __name__ == "__main__":
    show(f"Binary search KP = {KP} pada P", binary_trace(P, KP))
    show(f"Interpolation search KP = {KP} pada P", interpolation_trace(P, KP))
    show(f"Binary search KQ = {KQ} pada Q", binary_trace(Q, KQ))
    show(f"Interpolation search KQ = {KQ} pada Q", interpolation_trace(Q, KQ))
