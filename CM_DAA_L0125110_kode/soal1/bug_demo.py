"""Soal 1b - Bukti kesalahan pada kode interpolation search dari asisten AI (indeks mulai 0)."""

P = [12, 19, 27, 33, 41, 48, 56, 62, 70, 77, 85, 93]
Q = [2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17, 2048]

MAX_ITER = 1000


def interpolation_search_ai(A, K):
    i, j = 0, len(A) - 1
    it = 0
    while i <= j:
        it += 1
        if it > MAX_ITER:
            raise RuntimeError(f"perulangan tak berhenti (i={i}, j={j}, mid={mid} terus berulang)")
        mid = i + (j - i) * (K - A[i]) // (A[j] - A[i])
        if A[mid] == K:
            return mid
        elif A[mid] < K:
            i = mid
        else:
            j = mid - 1
    return -1


def run(label, A, K):
    try:
        print(f"{label}: hasil = {interpolation_search_ai(A, K)}")
    except Exception as e:
        print(f"{label}: {type(e).__name__}: {e}")


if __name__ == "__main__":
    run("Kesalahan 1 (baris 8)  Q, K=11", Q, 11)
    run("Kesalahan 2 (baris 4)  A=[7], K=7", [7], 7)
    run("Kesalahan 2 (baris 4)  A=[5,5,5], K=5", [5, 5, 5], 5)
    run("Kesalahan 3 (baris 3-4) P, K=200", P, 200)
