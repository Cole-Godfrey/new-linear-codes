#!/usr/bin/env python3
"""rerun the local search where an earlier run came close.

usage: again.py Q OUT LOG... [options]
reads the RES and CODE lines of earlier sweep logs, keeps every (family, number of blocks) whose
best distance is within --slack of the target in --bounds, and runs it again with other seeds
and more time. output has the same format as a sweep log.
"""
import argparse, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ap = argparse.ArgumentParser()
ap.add_argument("q", type=int)
ap.add_argument("out")
ap.add_argument("logs", nargs="+")
ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--time", type=float, default=60)
ap.add_argument("--seeds", default="2,3,4")
ap.add_argument("--slack", type=int, default=0)
ap.add_argument("--kmin", type=int, default=0)
ap.add_argument("--kmax", type=int, default=1000)
ap.add_argument("--maxsize", type=int, default=3000000)
ap.add_argument("--maxdelta", type=int, default=6)
ap.add_argument("--kaux", type=int, default=2)
ap.add_argument("--qt", default=os.path.join(ROOT, "build", "qt"))
ap.add_argument("--bounds", default=os.path.join(ROOT, "data", "frontier"))
ap.add_argument("--cache", default="")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()

bounds = os.path.join(a.bounds, f"q{a.q}.txt")
lb = {}
for l in open(bounds):
    n, k, lo, hi = map(int, l.split())
    lb[(n, k)] = lo

close = {}  # (k, family, blocks) -> (how close it came, number of classes)
for log in a.logs:
    for l in open(log, errors="replace"):
        if not l.startswith(("RES", "CODE")):
            continue
        f = dict(x.split("=", 1) for x in l.split()[1:] if "=" in x)
        if int(f.get("q", 0)) != a.q or "ell" not in f:
            continue
        if l.startswith("RES") and f.get("mode") != "local":
            continue
        if l.startswith("CODE") and not f.get("how", "").startswith("local"):
            continue
        n, k = int(f["n"]), int(f["k"])
        d = int(f["best"] if l.startswith("RES") else f["d"])
        ell = int(f["ell"]) - (f.get("how") == "local+scan")
        if (n, k) in lb and d >= lb[(n, k)] - a.slack and ell >= 2 and a.kmin <= k <= a.kmax:
            key = (k, f["fam"], ell)
            gap = d - lb[(n, k)]
            if key not in close or gap > close[key][0]:
                close[key] = (gap, int(f.get("classes", 0)))

donefile = a.out + ".done"
done = set(l.strip() for l in open(donefile)) if os.path.exists(donefile) else set()
# closest first, small class groups first
order = sorted(close, key=lambda key: (-close[key][0], close[key][1], key))
tasks = [(k, fam, ell, s) for s in a.seeds.split(",") for (k, fam, ell) in order
         if f"{k} {fam} {ell} {s}" not in done]
print(f"{len(close)} close runs, {len(tasks)} tasks", file=sys.stderr, flush=True)
if a.dry:
    sys.exit(0)

def run(t):
    k, fam, ell, s = t
    cmd = [a.qt, "search", "--q", str(a.q), "--fam", fam, "--ells", str(ell), "--time", str(a.time), "--seed", s,
           "--bounds", bounds, "--minexcess", "1", "--verbose", "0", "--exh3", "5000", "--maxsize", str(a.maxsize),
           "--maxdelta", str(a.maxdelta), "--drivers", "2", "--kaux", str(a.kaux), "--partial", "3",
           "--maxdesigns", "0"]
    if a.cache:
        cmd += ["--cache", a.cache]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return f"{k} {fam} {ell} {s}", r.stdout, r.returncode

t0 = time.time()
n = 0
with open(a.out, "a") as fh, open(donefile, "a") as dh, ThreadPoolExecutor(a.jobs) as ex:
    for key, res, rc in ex.map(run, tasks):
        n += 1
        fh.write(res)
        fh.flush()
        if rc == 0:
            dh.write(key + "\n")
            dh.flush()
        for line in res.splitlines():
            if line.startswith("CODE"):
                print(line[:170], flush=True)
        if n % 20 == 0:
            print(f"[{n}/{len(tasks)}] {time.time() - t0:.0f}s", file=sys.stderr, flush=True)
print("finished", file=sys.stderr, flush=True)
