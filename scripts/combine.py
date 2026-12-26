#!/usr/bin/env python3
"""entries that follow from the table and data/known_extra.txt by combining two codes:
side by side (same dimension), (u|u+v), and concatenation with a code over the subfield.
prints them in the format of data/known_extra.txt. the table alone gives nothing here.
"""
import os
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
QS = (2, 3, 4, 5, 7, 8, 9)
SUB = {4: (2, 2), 8: (2, 3), 9: (3, 2)}  # field: (subfield, degree)

lo, hi = {}, {}
for q in QS:
    rows = [tuple(map(int, l.split())) for l in open(os.path.join(ROOT, "data", "bounds", f"q{q}.txt"))]
    nmax = max(r[0] for r in rows)
    lo[q] = np.zeros((nmax + 2, nmax + 2), dtype=np.int32)
    hi[q] = np.zeros((nmax + 2, nmax + 2), dtype=np.int32)
    for n, k, a, b in rows:
        lo[q][n, k], hi[q][n, k] = a, b
for l in open(os.path.join(ROOT, "data", "known_extra.txt")):
    if l.strip() and not l.startswith("#") and "follows from" not in l:
        q, n, k, d = map(int, l.split()[:4])
        if n < lo[q].shape[0] - 1 and lo[q][n, k] < d <= hi[q][n, k]:
            lo[q][n, k] = d

def simple(q):
    # puncture, shorten, pad, subcode, parity bit
    L, H = lo[q], hi[q]
    nmax = L.shape[0] - 2
    again = True
    while again:
        again = False
        for n in range(nmax, 0, -1):
            for k in range(1, n + 1):
                d = L[n, k]
                steps = [(n - 1, k, d - 1), (n - 1, k - 1, d), (n, k - 1, d), (n + 1, k, d)]
                if q == 2 and d % 2 == 1:
                    steps.append((n + 1, k, d + 1))
                for n2, k2, d2 in steps:
                    if 1 <= k2 <= n2 <= nmax and L[n2, k2] < d2 <= H[n2, k2]:
                        L[n2, k2] = d2
                        again = True

found = {}
def put(q, n, k, d, how):
    if lo[q][n, k] < d <= hi[q][n, k]:
        lo[q][n, k] = d
        found[(q, n, k)] = (d, how)
        return True
    return False

again = True
while again:
    again = False
    for q in QS:
        simple(q)
        L = lo[q]
        nmax = L.shape[0] - 2
        for k in range(1, nmax + 1):
            for n1 in range(k, nmax // 2 + 1):
                for n2 in range(n1, nmax - n1 + 1):
                    if L[n1, k] + L[n2, k] > L[n1 + n2, k]:
                        again |= put(q, n1 + n2, k, int(L[n1, k] + L[n2, k]),
                                     f"side by side [{n1},{k},{L[n1, k]}] [{n2},{k},{L[n2, k]}]")
        for n in range(2, nmax // 2 + 1):
            for k1 in range(1, n + 1):
                for k2 in range(1, n + 1):
                    d = int(min(2 * L[n, k1], L[n, k2]))
                    if d > L[2 * n, k1 + k2]:
                        again |= put(q, 2 * n, k1 + k2, d, f"u|u+v [{n},{k1},{L[n, k1]}] [{n},{k2},{L[n, k2]}]")
    for Q, (q, e) in SUB.items():
        nmax = lo[q].shape[0] - 2
        for N in range(1, lo[Q].shape[0] - 1):
            for K in range(1, N + 1):
                for ni in range(e, nmax // N + 1):
                    d = int(lo[Q][N, K] * lo[q][ni, e])
                    if K * e <= N * ni and d > lo[q][N * ni, K * e]:
                        again |= put(q, N * ni, K * e, d,
                                     f"concatenation gf({Q}) [{N},{K},{lo[Q][N, K]}] with [{ni},{e},{lo[q][ni, e]}]")
for (q, n, k), (d, how) in sorted(found.items()):
    print(f"{q} {n} {k} {d} follows from codes above: {how}")
