#!/usr/bin/env python3
"""parse bulk bounds tables from codetables.de into plain text: n k lower upper"""
import re, sys, os

def parse(path):
    s = open(path, encoding="latin-1").read()
    out = {}
    for n, k, v in re.findall(r'title="n=(\d+), k=(\d+)"[^>]*>([0-9\-]+)</A>', s):
        n, k = int(n), int(k)
        if "-" in v:
            lo, hi = v.split("-")
            out[(n, k)] = (int(lo), int(hi))
        else:
            out[(n, k)] = (int(v), int(v))
    return out

if __name__ == "__main__":
    raw, dst = sys.argv[1], sys.argv[2]
    for f in sorted(os.listdir(raw)):
        m = re.fullmatch(r"q(\d+)\.html", f)
        if not m:
            continue
        q = int(m.group(1))
        b = parse(os.path.join(raw, f))
        with open(os.path.join(dst, f"q{q}.txt"), "w") as fh:
            for (n, k) in sorted(b):
                lo, hi = b[(n, k)]
                fh.write(f"{n} {k} {lo} {hi}\n")
        gaps = [hi - lo for lo, hi in b.values()]
        print(f"q={q}: {len(b)} entries, open {sum(g > 0 for g in gaps)}, max gap {max(gaps)}")
