"""Soal 1b - Interpolation search yang sudah diperbaiki (indeks mulai 0)."""


def interpolation_search(A, K):
    i, j = 0, len(A) - 1
    while i <= j and A[i] <= K <= A[j]:
        if A[i] == A[j]:
            return i if A[i] == K else -1
        mid = i + (j - i) * (K - A[i]) // (A[j] - A[i])
        if A[mid] == K:
            return mid
        elif A[mid] < K:
            i = mid + 1
        else:
            j = mid - 1
    return -1


if __name__ == "__main__":
    P = [12, 19, 27, 33, 41, 48, 56, 62, 70, 77, 85, 93]
    Q = [2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17, 2048]
    tests = [
        ("P", P, 19), ("Q", Q, 11),
        ("P", P, 50), ("Q", Q, 10),
        ("P", P, 200), ("P", P, 1), ("[7]", [7], 7), ("[5,5,5]", [5, 5, 5], 5),
    ]
    for name, arr, k in tests:
        r = interpolation_search(arr, k)
        ok = (r == -1 and k not in arr) or (r != -1 and arr[r] == k)
        print(f"cari {k:>4} di {name:<8} -> indeks {r:>2}" + (f" (posisi ke-{r + 1})" if r >= 0 else " (tidak ada)") + f"  benar={ok}")
    import random
    random.seed(110)
    for _ in range(20000):
        arr = sorted(random.randint(0, 60) for _ in range(random.randint(1, 15)))
        k = random.randint(-5, 65)
        r = interpolation_search(arr, k)
        assert (r == -1 and k not in arr) or (r != -1 and arr[r] == k)
    print("uji acak 20000 kasus (termasuk duplikat dan nilai di luar rentang): semua benar")
