#!/usr/bin/env python3
"""write the verified codes as one magma file that rebuilds each code and prints its minimum distance.

usage: to_magma.py [OUT] [--new]
--new keeps only the codes behind entries that nobody else has posted (empty note in improved.tsv).
field elements in the matrix files are numbers 0..q-1: the number with base-p digits c0, c1, ...
stands for c0 + c1*w + c2*w^2 + ..., where w is a root of the polynomial below.
"""
import csv, json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
POLY = {4: "w^2 + w + 1", 8: "w^3 + w + 1", 9: "w^2 + 2*w + 2"}
P = {2: 2, 3: 3, 4: 2, 5: 5, 7: 7, 8: 2, 9: 3}
index = json.load(open(os.path.join(ROOT, "results", "codes", "index.json")))
args = [x for x in sys.argv[1:] if x != "--new"]
out = args[0] if args else os.path.join(ROOT, "results", "check.magma")
if "--new" in sys.argv:
    rows = csv.DictReader(open(os.path.join(ROOT, "results", "improved.tsv")), delimiter="\t")
    keep = set(r["from"] for r in rows if not r["note"])
    index = {name: v for name, v in index.items() if name in keep}

def elem(x, q):
    p = P[q]
    if q == p:
        return str(x)
    terms, i = [], 0
    while x:
        c = x % p
        if c and i == 0:
            terms.append(str(c))
        elif c:
            t = "w" if i == 1 else f"w^{i}"
            terms.append(t if c == 1 else f"{c}*{t}")
        x //= p
        i += 1
    return "+".join(terms) if terms else "0"

with open(out, "w") as fh:
    fh.write("// each block rebuilds one code and prints its claimed and computed minimum distance\n")
    for name, v in sorted(index.items(), key=lambda kv: (kv[1]["q"], kv[1]["k"], kv[1]["n"])):
        if not v["verified"]:
            continue
        q, n, k, d = v["q"], v["n"], v["k"], v["d"]
        rows = [l.split() for l in open(os.path.join(ROOT, "results", "codes", name + ".txt"))][1:]
        fh.write(f"K<w> := GF({q});\n")
        if q in POLY:
            fh.write(f"assert {POLY[q]} eq 0;\n")
        fh.write(f"C := LinearCode<K, {n} |\n")
        fh.write(",\n".join("[" + ",".join(elem(int(x), q) for x in r) + "]" for r in rows))
        fh.write(f">;\nprint \"[{n},{k},{d}] over GF({q}), table had {v['table_lower']}:\", Dimension(C), MinimumDistance(C);\n\n")
print("wrote", out)
