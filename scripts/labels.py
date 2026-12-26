#!/usr/bin/env python3
"""label search over binary base families.

a base family is a set of components with orbit length M. it is cut into s blocks of length M/s,
the blocks fall into h classes, and v block-constant vectors (labels) are added. one task is one
choice of (family, v, s, h). finished tasks are listed in OUT.done so a restart skips them.

usage: labels.py M KMIN KMAX OUT [options]     (KMIN..KMAX is the dimension without the labels)
"""
import argparse, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ap = argparse.ArgumentParser()
ap.add_argument("m", type=int)
ap.add_argument("kmin", type=int)
ap.add_argument("kmax", type=int)
ap.add_argument("out")
ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--time", type=float, default=300)
ap.add_argument("--vmin", type=int, default=1)
ap.add_argument("--vmax", type=int, default=3)
ap.add_argument("--maxr", type=int, default=3)
ap.add_argument("--maxh", type=int, default=30)
ap.add_argument("--minblock", type=int, default=3)
ap.add_argument("--maxsize", type=float, default=3e7)
ap.add_argument("--nmin", type=int, default=100)
ap.add_argument("--paths", type=int, default=3)
ap.add_argument("--enum", type=int, default=18)
ap.add_argument("--slack", type=int, default=2)
ap.add_argument("--pre", type=int, default=0)
ap.add_argument("--prelevel", type=int, default=0)
ap.add_argument("--cache", default="")
ap.add_argument("--dry", type=int, default=0)
ap.add_argument("--qt", default=os.path.join(ROOT, "build", "qt"))
ap.add_argument("--bounds", default=os.path.join(ROOT, "data", "bounds", "q2.txt"))
a = ap.parse_args()

donefile = a.out + ".done"
done = set(l.strip() for l in open(donefile)) if os.path.exists(donefile) else set()
divs = [d for d in range(1, a.m + 1) if a.m % d == 0]
tasks = []
for k in range(a.kmin, a.kmax + 1):
    out = subprocess.run([a.qt, "enum", "--q", "2", "--k", str(k), "--mmin", str(a.m), "--mmax", str(a.m),
                          "--maxr", str(a.maxr), "--maxfam", "100000"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        f = dict(x.split("=") for x in line.split()[1:])
        classes = int(f["classes"])
        for s in divs:
            if a.m // s < a.minblock:
                continue
            for h in divs:
                if s % h or h > a.maxh or h < 2:
                    continue
                for v in range(a.vmin, a.vmax + 1):
                    if v >= h:
                        continue
                    # table entries touched per pass, roughly
                    size = classes * s * 2 ** v
                    if size > a.maxsize:
                        continue
                    key = f"{f['fam']} v{v} s{s} h{h}"
                    if key not in done:
                        tasks.append((size, f["fam"], v, s, h, key))
tasks.sort()
print(f"{len(tasks)} tasks", file=sys.stderr, flush=True)
if a.dry:
    sys.exit(0)

n = 0
t0 = time.time()
with open(a.out, "a") as fh, open(donefile, "a") as dh:
    def run(t):
        _, fam, v, s, h, key = t
        cmd = [a.qt, "search", "--q", "2", "--fam", fam + ",1:0" * v, "--sub", str(s), "--period", str(h),
               "--prog", "5", "--time", str(a.time), "--bounds", a.bounds, "--minexcess", "1", "--verbose", "0",
               "--nmin", str(a.nmin), "--paths", str(a.paths), "--enum", str(a.enum), "--slack", str(a.slack), "--pre", str(a.pre), "--prelevel", str(a.prelevel)]
        if a.cache:
            os.makedirs(a.cache, exist_ok=True)
            cmd += ["--cache", a.cache]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return key, r.stdout, r.returncode, r.stderr
    failed = 0
    with ThreadPoolExecutor(a.jobs) as ex:
        for key, res, rc, err in ex.map(run, tasks):
            n += 1
            fh.write(res)
            fh.flush()
            if rc != 0:
                failed += 1
                print(f"failed ({rc}): {key}: {err.strip()[:200]}", file=sys.stderr, flush=True)
                if failed >= 20:
                    print("too many failed runs, stopping", file=sys.stderr, flush=True)
                    os._exit(1)
                continue
            dh.write(key + "\n")
            dh.flush()
            for line in res.splitlines():
                if line.startswith("CODE"):
                    print(line[:130], flush=True)
            if n % 20 == 0:
                print(f"[{n}/{len(tasks)}] {time.time() - t0:.0f}s", file=sys.stderr, flush=True)
print("sweep finished", file=sys.stderr, flush=True)
