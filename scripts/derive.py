#!/usr/bin/env python3
"""list every table entry improved by the verified codes, directly or by standard steps.

steps used: puncture [n-1,k,d-1], shorten [n-1,k-1,d], pad [n+1,k,d], subcode [n,k-1,d],
and for binary codes with odd d a parity bit [n+1,k,d+1].
writes results/improved.tsv
"""
import json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
index = json.load(open(os.path.join(ROOT, "results", "codes", "index.json")))
known = {}  # improvements published elsewhere but missing from the table: (q,n,k) -> (d, source)
kpath = os.path.join(ROOT, "data", "known_extra.txt")
if os.path.exists(kpath):
    for l in open(kpath):
        if l.strip() and not l.startswith("#"):
            q, n, k, d, src = l.split(None, 4)
            known[(int(q), int(n), int(k))] = (int(d), src.strip())

rows = []
for q in sorted(set(v["q"] for v in index.values())):
    B = {}
    for l in open(os.path.join(ROOT, "data", "bounds", f"q{q}.txt")):
        n, k, lo, hi = map(int, l.split())
        B[(n, k)] = (lo, hi)
    nmax = max(n for n, _ in B)
    best = {}
    for name, v in index.items():
        if v["q"] == q and v["verified"]:
            key = (v["n"], v["k"])
            if key not in best or v["d"] > best[key][0]:
                best[key] = (v["d"], name, "direct")
    changed = True
    while changed:
        changed = False
        for (n, k), (d, name, how) in list(best.items()):
            steps = [(n - 1, k, d - 1, "puncture"), (n - 1, k - 1, d, "shorten"),
                     (n + 1, k, d, "pad"), (n, k - 1, d, "subcode")]
            if q == 2 and d % 2 == 1:
                steps.append((n + 1, k, d + 1, "parity bit"))
            for (n2, k2, d2, step) in steps:
                if (n2, k2) not in B or d2 < 1 or n2 > nmax:
                    continue
                if (n2, k2) not in best or best[(n2, k2)][0] < d2:
                    h = step if how == "direct" else how + "+" + step
                    best[(n2, k2)] = (d2, name, h)
                    changed = True
    # what follows from codes published elsewhere by the same steps
    kb = {(n, k): (d, src) for (qq, n, k), (d, src) in known.items() if qq == q}
    changed = True
    while changed:
        changed = False
        for (n, k), (d, src) in list(kb.items()):
            ksteps = [(n - 1, k, d - 1), (n - 1, k - 1, d), (n + 1, k, d), (n, k - 1, d)]
            if q == 2 and d % 2 == 1:
                ksteps.append((n + 1, k, d + 1))
            for (n2, k2, d2) in ksteps:
                if (n2, k2) not in B or d2 < 1 or n2 > nmax:
                    continue
                if (n2, k2) not in kb or kb[(n2, k2)][0] < d2:
                    kb[(n2, k2)] = (d2, src)
                    changed = True
    for (n, k), (d, name, how) in sorted(best.items()):
        lo, hi = B[(n, k)]
        if d > lo:
            kn = kb.get((n, k))
            note = "" if not kn or kn[0] < d else f"known: {kn[1]}"
            rows.append((q, n, k, d, lo, hi, name, how, note))

with open(os.path.join(ROOT, "results", "improved.tsv"), "w") as fh:
    fh.write("q\tn\tk\td\ttable_lower\ttable_upper\tfrom\thow\tnote\n")
    for r in rows:
        fh.write("\t".join(map(str, r)) + "\n")
direct = sum(1 for r in rows if r[7] == "direct")
new = sum(1 for r in rows if not r[8])
print(f"{len(rows)} table entries improved ({direct} direct), {new} not known elsewhere")
for r in rows:
    print(*r, sep="\t")
