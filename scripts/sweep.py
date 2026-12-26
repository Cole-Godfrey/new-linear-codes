#!/usr/bin/env python3
"""run the search over every family for one field and a range of dimensions.

usage: sweep.py Q KMIN KMAX OUT [options]
finished families are listed in OUT.done so a restart skips them.
"""
import argparse, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("q", type=int)
ap.add_argument("kmin", type=int)
ap.add_argument("kmax", type=int)
ap.add_argument("out")
ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--time", type=float, default=60)
ap.add_argument("--maxr", type=int, default=4)
ap.add_argument("--ells", default="1,2,3")
ap.add_argument("--exh3", type=int, default=400000)
ap.add_argument("--maxsize", type=int, default=3000000)
ap.add_argument("--mmin", type=int, default=2)
ap.add_argument("--mmax", type=int, default=0)
ap.add_argument("--maxfam", type=int, default=100000)
ap.add_argument("--minexcess", type=int, default=1)
ap.add_argument("--nolocal", type=int, default=0)
ap.add_argument("--rep", type=int, default=0)
ap.add_argument("--minr", type=int, default=1)
ap.add_argument("--minsize", type=int, default=0)
ap.add_argument("--drivers", type=int, default=1)
ap.add_argument("--kaux", type=int, default=2)
ap.add_argument("--cache", default="")
ap.add_argument("--partial", type=int, default=0)
ap.add_argument("--maxdesigns", type=int, default=300)
ap.add_argument("--prog", type=int, default=0)
ap.add_argument("--extfull", type=int, default=0)
ap.add_argument("--kauxfree", type=int, default=2)
ap.add_argument("--maxord", type=int, default=16)
ap.add_argument("--nmin", type=int, default=0)
ap.add_argument("--minsub", type=int, default=4)
ap.add_argument("--labels", type=int, default=0)
ap.add_argument("--reponly", type=int, default=0)
ap.add_argument("--famx", type=float, default=4)
ap.add_argument("--maxdelta", type=int, default=4)
ap.add_argument("--qt", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "qt"))
ap.add_argument("--bounds", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "bounds"))
a = ap.parse_args()

bounds = os.path.join(a.bounds, f"q{a.q}.txt")
nmax = max(int(l.split()[0]) for l in open(bounds))
ells = [int(x) for x in a.ells.split(",")]
donefile = a.out + ".done"
done = set(l.strip() for l in open(donefile)) if os.path.exists(donefile) else set()

tasks = []
for k in range(a.kmin, a.kmax + 1):
    out = subprocess.run([a.qt, "enum", "--q", str(a.q), "--k", str(k), "--mmin", str(a.mmin),
                          "--mmax", str(a.mmax or nmax), "--maxr", str(a.maxr), "--maxfam", str(a.maxfam), "--rep", str(a.rep), "--minr", str(a.minr)],
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        f = dict(x.split("=") for x in line.split()[1:])
        m, classes = int(f["m"]), int(f["classes"])
        if classes > a.maxsize or classes < a.minsize:
            continue
        if a.reponly:
            # only families in which some component appears twice
            comps = f["fam"].split(",")
            if len(set(comps)) == len(comps):
                continue
        if a.prog == 4:
            # one task per power s of the family: blocks of length m/s inside one orbit of the family
            for s in range(a.minsub, m + 1):
                if m % s == 0 and a.minsize <= classes * s <= a.maxsize:
                    key = f"{k} {f['fam']} sub{s}"
                    if key not in done:
                        tasks.append((classes * s, k, [s], f["fam"], key))
            continue
        use = [e for e in ells if e * m <= nmax]
        key = f"{k} {f['fam']} {','.join(map(str, use))}"
        if use and key not in done:
            tasks.append((classes, k, use, f["fam"], key))
tasks.sort()
print(f"{len(tasks)} tasks", file=sys.stderr, flush=True)

n = 0
t0 = time.time()
with open(a.out, "a") as fh, open(donefile, "a") as dh:
    def run(t):
        _, k, use, fam, key = t
        cmd = [a.qt, "search", "--q", str(a.q), "--fam", fam, "--ells", ",".join(map(str, use)), "--time", str(a.time),
               "--bounds", bounds, "--minexcess", str(a.minexcess), "--verbose", "0", "--exh3", str(a.exh3),
               "--maxsize", str(a.maxsize), "--nolocal", str(a.nolocal), "--maxdelta", str(a.maxdelta), "--drivers", str(a.drivers), "--kaux", str(a.kaux), "--partial", str(a.partial), "--maxdesigns", str(a.maxdesigns), "--prog", str(a.prog), "--extfull", str(a.extfull), "--kauxfree", str(a.kauxfree), "--maxord", str(a.maxord), "--famx", str(a.famx)]
        if a.cache:
            os.makedirs(a.cache, exist_ok=True)
            cmd += ["--cache", a.cache]
        if a.prog == 4:
            cmd += ["--sub", str(use[0]), "--nmin", str(a.nmin), "--labels", str(a.labels)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return key, r.stdout, r.returncode, r.stderr
    failed = 0
    with ThreadPoolExecutor(a.jobs) as ex:
        for key, res, rc, err in ex.map(run, tasks):
            n += 1
            fh.write(res)
            fh.flush()
            if rc != 0:
                # a failed run is not marked as done, so the next sweep tries it again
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
                    print(line[:170], flush=True)
            if n % 50 == 0:
                print(f"[{n}/{len(tasks)}] {time.time() - t0:.0f}s", file=sys.stderr, flush=True)
print("sweep finished", file=sys.stderr, flush=True)
