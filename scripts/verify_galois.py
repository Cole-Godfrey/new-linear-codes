#!/usr/bin/env python3
"""second check of a code's minimum distance, using the galois library for the field arithmetic.

usage: uv run --with galois --with numpy python scripts/verify_galois.py FILE [FILE...]
lists all codewords with leading coefficient 1, in chunks. meant for q^k up to about 1e9.
"""
import sys, itertools
import numpy as np
import galois

def check(path):
    with open(path) as fh:
        q, n, k = map(int, fh.readline().split())
        rows = [list(map(int, fh.readline().split())) for _ in range(k)]
    GF = galois.GF(q)
    G = GF(rows)
    assert G.shape == (k, n)
    if np.linalg.matrix_rank(G) != k:
        return f"{path}: rank deficient"
    best = n
    count = 0
    # messages with first nonzero coordinate 1; the tail is split into a head part and a block part
    for lead in range(k):
        free = k - lead - 1
        blk = min(free, max(1, int(np.log(2e5) / np.log(q))))
        tails = GF(np.array(list(itertools.product(range(q), repeat=blk)), dtype=np.uint8).reshape(-1, blk)) if blk else None
        base_tail = tails @ G[k - blk:] if blk else None
        for head in itertools.product(range(q), repeat=free - blk):
            v = G[lead].copy()
            for i, c in enumerate(head):
                if c:
                    v = v + GF(c) * G[lead + 1 + i]
            words = base_tail + v if blk else v.reshape(1, -1)
            w = np.count_nonzero(np.asarray(words), axis=1)
            m = int(w.min())
            if m < best:
                best, count = m, 0
            if m == best:
                count += int((w == best).sum())
    return f"{path}: q={q} n={n} k={k} d={best} words of that weight={count * (q - 1)}"

for p in sys.argv[1:]:
    print(check(p), flush=True)
