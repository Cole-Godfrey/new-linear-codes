#!/usr/bin/env python3
"""write the list of improved table entries (results/improved.tsv) into the readme."""
import csv, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "improved.tsv")), delimiter="\t"))
total = len(rows)
rows = [r for r in rows if not r["note"]]
rows.sort(key=lambda r: (int(r["q"]), int(r["k"]), int(r["n"])))
direct = sum(1 for r in rows if r["how"] == "direct")
out = [f"{len(rows)} table entries are improved by a code that nobody else has posted. {direct} of them by a "
       f"code in this repo, the other {len(rows) - direct} by shortening, puncturing or padding one of those "
       "codes or taking a subcode.", "",
       "| field | n | k | d | table had | upper bound | from |", "|---|---|---|---|---|---|---|"]
for r in rows:
    how = "search" if r["how"] == "direct" else f"{r['how']} of {r['from'].split('_', 1)[1].replace('_', ' ')}"
    out.append(f"| gf({r['q']}) | {r['n']} | {r['k']} | {r['d']} | {r['table_lower']} | {r['table_upper']} | {how} |")
out += ["", f"the search improved {total} entries in all. for the other {total - len(rows)} someone else had already "
        "posted a code at least as good, so they are left out here. `results/improved.tsv` has all of them, and "
        "its last column names the earlier source."]
path = os.path.join(ROOT, "README.md")
s = open(path).read()
a = s.index("## the codes\n") + len("## the codes\n")
b = s.index('what "new" means here')
open(path, "w").write(s[:a] + "\n" + "\n".join(out) + "\n\n" + s[b:])
print(out[0])
