"""Soal 3 - Route planning layanan ambulan: UCS dan A* (agenda berisi jalur).
Varian NIM L0125110: d3 = 1 -> waktu tol B-T = 2*1 + 4 = 6 menit.
"""
import heapq
import itertools

d3 = 1
EDGES = [("S", "A", 5), ("S", "B", 9), ("A", "C", 3), ("A", "D", 11), ("B", "D", 10),
         ("C", "E", 4), ("C", "T", 11), ("D", "E", 11), ("E", "T", 6), ("B", "T", 2 * d3 + 4)]
H = {"S": 12, "A": 10, "B": 15, "C": 8, "D": 14, "E": 5, "T": 0}

G = {}
for u, v, w in EDGES:
    G.setdefault(u, {})[v] = w
    G.setdefault(v, {})[u] = w


def label(path, g):
    return path[-1] + "".join(path[:-1]) + f"-{g}"


def search(kind, start="S", goal="T", verbose=True):
    cnt = itertools.count()
    key = (lambda p, g: g) if kind == "UCS" else (lambda p, g: g + H[p[-1]])
    agenda = [(key([start], 0), next(cnt), [start], 0)]
    step, expanded, rows = 0, 0, []
    while agenda:
        f, _, path, g = heapq.heappop(agenda)
        step += 1
        e_lbl = label(path, g) + ("" if kind == "UCS" else f" (f={f})")
        if path[-1] == goal:
            rows.append((step, e_lbl, "T diambil -> solusi", sorted(agenda)))
            if verbose:
                show(kind, rows)
            return path, g, expanded
        expanded += 1
        children = []
        for v in sorted(G[path[-1]]):
            if v in path:
                continue
            g2 = g + G[path[-1]][v]
            p2 = path + [v]
            heapq.heappush(agenda, (key(p2, g2), next(cnt), p2, g2))
            children.append(label(p2, g2) + ("" if kind == "UCS" else f"/{key(p2, g2)}"))
        rows.append((step, e_lbl, ", ".join(children) if children else "(tidak ada anak)", sorted(agenda)))
    return None, None, expanded


def show(kind, rows):
    print(f"=== {kind} ===")
    for step, e, ch, ag in rows:
        live = ", ".join(label(p, g) + ("" if kind == "UCS" else f"/{f}") for f, _, p, g in ag)
        print(f"{step:>2}. simpul-E: {e:<16} anak: {ch}")
        print(f"    simpul hidup: {live}")


def h_star():
    import heapq as hq
    dist = {v: float("inf") for v in G}
    dist["T"] = 0
    pq = [(0, "T")]
    while pq:
        d, u = hq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in G[u].items():
            if d + w < dist[v]:
                dist[v] = d + w
                hq.heappush(pq, (dist[v], v))
    return dist


if __name__ == "__main__":
    for kind in ("UCS", "A*"):
        path, g, ex = search(kind)
        print(f"Rute {kind}: {' -> '.join(path)}, waktu = {g} menit, simpul diekspansi = {ex}\n")
    hs = h_star()
    print("h*(n):", hs)
    print("admissible per simpul:", {v: H[v] <= hs[v] for v in G})
    print("\nh*(B) untuk setiap d3 dan h* lainnya:")
    for dd in range(10):
        EDGES[-1] = ("B", "T", 2 * dd + 4)
        G.clear()
        for u, v, w in EDGES:
            G.setdefault(u, {})[v] = w
            G.setdefault(v, {})[u] = w
        hs = h_star()
        bad = [v for v in G if H[v] > hs[v]]
        p, gg, ex = search("A*", verbose=False)
        p2, g2, ex2 = search("UCS", verbose=False)
        print(f"  d3={dd}: tol={2 * dd + 4:>2}, h*={hs}, tidak admissible di {bad}, "
              f"A*: {''.join(p)}-{gg} ({ex} ekspansi), UCS: {''.join(p2)}-{g2} ({ex2} ekspansi)")

    print("\nA* dengan usulan h(B) = 4:")
    H["B"] = 4
    for dd in (1, 9):
        EDGES[-1] = ("B", "T", 2 * dd + 4)
        G.clear()
        for u, v, w in EDGES:
            G.setdefault(u, {})[v] = w
            G.setdefault(v, {})[u] = w
        hs = h_star()
        cons = all(H[u] <= w + H[v] for u in G for v, w in G[u].items())
        print(f"--- d3={dd}, admissible={all(H[v] <= hs[v] for v in G)}, konsisten={cons}")
        p, gg, ex = search("A*", verbose=(dd == 1))
        print(f"  A*: {' -> '.join(p)}, waktu = {gg}, ekspansi = {ex}")
