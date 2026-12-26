#!/usr/bin/env python3
"""write data/frontier/q*.txt: the table bounds with every lower bound raised to the best code
known anywhere (the table, data/known_extra.txt, the codes in results/), closed under the
standard steps. a search run with --bounds data/frontier only reports codes nobody has yet.
"""
import csv, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.makedirs(os.path.join(ROOT, "data", "frontier"), exist_ok=True)
claims = {}
for l in open(os.path.join(ROOT, "data", "known_extra.txt")):
    if l.strip() and not l.startswith("#"):
        q, n, k, d = map(int, l.split()[:4])
        claims[(q, n, k)] = max(d, claims.get((q, n, k), 0))
tsv = os.path.join(ROOT, "results", "improved.tsv")
if os.path.exists(tsv):
    for r in csv.DictReader(open(tsv), delimiter="\t"):
        key = (int(r["q"]), int(r["n"]), int(r["k"]))
        claims[key] = max(int(r["d"]), claims.get(key, 0))

for q in (2, 3, 4, 5, 7, 8, 9):
    B = {}
    for l in open(os.path.join(ROOT, "data", "bounds", f"q{q}.txt")):
        n, k, lo, hi = map(int, l.split())
        B[(n, k)] = [lo, hi]
    table = {key: v[0] for key, v in B.items()}
    raised = 0
    for (qq, n, k), d in claims.items():
        if qq == q and (n, k) in B and B[(n, k)][0] < d <= B[(n, k)][1]:
            B[(n, k)][0] = d
    changed = True
    while changed:
        changed = False
        for (n, k), (d, hi) in list(B.items()):
            steps = [(n - 1, k, d - 1), (n - 1, k - 1, d), (n + 1, k, d), (n, k - 1, d)]
            if q == 2 and d % 2 == 1:
                steps.append((n + 1, k, d + 1))
            for (n2, k2, d2) in steps:
                if (n2, k2) in B and B[(n2, k2)][0] < d2 <= B[(n2, k2)][1]:
                    B[(n2, k2)][0] = d2
                    changed = True
    with open(os.path.join(ROOT, "data", "frontier", f"q{q}.txt"), "w") as fh:
        for (n, k), (lo, hi) in sorted(B.items()):
            fh.write(f"{n} {k} {lo} {hi}\n")
            raised += lo > table[(n, k)]
    print(f"q={q}: {raised} of {len(B)} entries raised")
