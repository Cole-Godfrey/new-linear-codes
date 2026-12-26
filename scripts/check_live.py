#!/usr/bin/env python3
"""compare results/improved.tsv with the live entry pages at codetables.de.

each entry page is fetched once and kept in data/raw/entries. prints the entries whose live
lower bound differs from the one the search used.
"""
import csv, os, re, subprocess, time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
dst = os.path.join(ROOT, "data", "raw", "entries")
os.makedirs(dst, exist_ok=True)
rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "improved.tsv")), delimiter="\t"))
diff = same = 0
for r in rows:
    q, n, k = r["q"], r["n"], r["k"]
    path = os.path.join(dst, f"e_{q}_{n}_{k}.html")
    if not os.path.exists(path) or os.path.getsize(path) < 500:
        subprocess.run(["curl", "-s", "-m", "60", "-A", "Mozilla/5.0", "-o", path,
                        f"https://www.codetables.de/BKLC/BKLC.php?q={q}&n={n}&k={k}"])
        time.sleep(1.5)
    s = open(path, errors="replace").read()
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))
    m = re.search(r"lower bound:\s*(\d+)\s*upper bound:\s*(\d+)", t)
    if not m:
        print(f"could not read the page for q={q} n={n} k={k}")
        diff += 1
        continue
    lo, hi = int(m.group(1)), int(m.group(2))
    if lo != int(r["table_lower"]) or hi != int(r["table_upper"]):
        print(f"q={q} [{n},{k}]: live {lo}-{hi}, used {r['table_lower']}-{r['table_upper']}, ours {r['d']}")
        diff += 1
    else:
        same += 1
print(f"{same} entries agree with the live table, {diff} differ")
