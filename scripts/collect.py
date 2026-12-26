#!/usr/bin/env python3
"""collect search hits, rebuild each code as a generator matrix and re-check it.

usage: collect.py LOG [LOG...] [--threads N]

for every (q, n, k) the best hit is exported with `qt export` and its minimum distance is
recomputed by `mindist`, which only reads the matrix. verified codes go to results/codes/.
"""
import argparse, os, re, subprocess, sys, json

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ap = argparse.ArgumentParser()
ap.add_argument("logs", nargs="+")
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--qt", default=os.path.join(ROOT, "build", "qt"))
ap.add_argument("--mindist", default=os.path.join(ROOT, "build", "mindist"))
ap.add_argument("--out", default=os.path.join(ROOT, "results", "codes"))
ap.add_argument("--maxwords", type=float, default=3e10)
a = ap.parse_args()

def bounds(q):
    b = {}
    for l in open(os.path.join(ROOT, "data", "bounds", f"q{q}.txt")):
        n, k, lo, hi = map(int, l.split())
        b[(n, k)] = (lo, hi)
    return b

hits = {}
for path in a.logs:
    for line in open(path, errors="replace"):
        if not line.startswith("CODE"):
            continue
        f = dict(x.split("=", 1) for x in line.split()[1:])
        q, n, k, d = int(f["q"]), int(f["n"]), int(f["k"]), int(f["d"])
        if n < k:
            continue
        key = (q, n, k)
        # prefer larger d, then fewer extra columns
        if "auxmask" not in f:
            f["auxmask"] = str(1 << int(f["auxcomp"])) if int(f["auxcomp"]) >= 0 else "0"
        rank = (d, -int(f["auxlen"]))
        if key not in hits or rank > hits[key][0]:
            hits[key] = (rank, f)

os.makedirs(a.out, exist_ok=True)
index_path = os.path.join(a.out, "index.json")
index = json.load(open(index_path)) if os.path.exists(index_path) else {}
B = {}
for (q, n, k) in sorted(hits):
    f = hits[(q, n, k)][1]
    d = int(f["d"])
    if q not in B:
        B[q] = bounds(q)
    lo, hi = B[q][(n, k)]
    name = f"q{q}_n{n}_k{k}_d{d}"
    if name in index and index[name].get("verified"):
        continue
    if d <= lo:
        continue
    if float(q) ** k > a.maxwords:
        print(f"skip {name}: too many codewords for a full listing", flush=True)
        continue
    path = os.path.join(a.out, name + ".txt")
    cmd = [a.qt, "export", "--q", str(q), "--fam", f["fam"], "--slots", f["slots"],
           "--auxmask", f["auxmask"], "--auxlen", f["auxlen"], "--auxdelta", f["delta"],
           "--out", path, "--verbose", "1"]
    if f.get("auxf", "-") != "-":
        # extra coordinates given one by one, each the sum of a set of degree 1 components
        cmd += ["--auxf", f["auxf"]]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"export failed {name}: {r.stderr.strip()}", flush=True)
        continue
    r = subprocess.run([a.mindist, path, str(a.threads)], capture_output=True, text=True)
    m = re.search(r"q=(\d+) n=(\d+) k=(\d+) d=(\d+)", r.stdout)
    if not m:
        print(f"check failed {name}: {r.stdout.strip()} {r.stderr.strip()}", flush=True)
        continue
    dq, dn, dk, dd = map(int, m.groups())
    ok = (dq, dn, dk, dd) == (q, n, k, d)
    w = re.search(r"weights:(.*)", r.stdout).group(1).split()
    index[name] = {"q": q, "n": n, "k": k, "d": d, "table_lower": lo, "table_upper": hi,
                   "family": f["fam"], "block": int(f["m"]), "blocks": int(f["ell"]),
                   "shifts": f["slots"], "aux_mask": int(f["auxmask"]), "aux_length": int(f["auxlen"]),
                   "aux_distance": int(f["delta"]), "aux_sums": f.get("auxf", "-"),
                   "min_weight_words": int(w[0].split(":")[1]), "verified": ok, "checked_d": dd}
    print(f"{'ok ' if ok else 'BAD'} [{n},{k},{d}] over GF({q}), table {lo}-{hi}, checked d={dd}", flush=True)
    if not ok:
        os.rename(path, path + ".bad")
    json.dump(index, open(index_path, "w"), indent=1, sort_keys=True)
# keep one code per (q, n, k): the one with the largest distance
top = {}
for name, v in index.items():
    if v["verified"]:
        key = (v["q"], v["n"], v["k"])
        if key not in top or v["d"] > index[top[key]]["d"]:
            top[key] = name
for name in [x for x, v in index.items() if v["verified"] and top[(v["q"], v["n"], v["k"])] != x]:
    del index[name]
    path = os.path.join(a.out, name + ".txt")
    if os.path.exists(path):
        os.remove(path)
json.dump(index, open(index_path, "w"), indent=1, sort_keys=True)
good = [v for v in index.values() if v["verified"]]
print(f"{len(good)} verified codes above the table")
