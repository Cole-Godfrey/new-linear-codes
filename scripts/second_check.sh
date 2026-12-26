#!/bin/bash
# run the galois-library check on every stored code that has no line yet in results/second_check.txt
cd "$(dirname "$0")/.."
touch results/second_check.txt
for f in results/codes/*.txt; do
  grep -q "^$f:" results/second_check.txt && continue
  uv run --quiet --with galois --with numpy python scripts/verify_galois.py "$f" >> results/second_check.txt 2>/dev/null
done
python3 -I - <<'PY'
import json, re
idx = json.load(open("results/codes/index.json"))
seen = {}
for l in open("results/second_check.txt"):
    m = re.match(r"results/codes/(\S+)\.txt: q=(\d+) n=(\d+) k=(\d+) d=(\d+) words of that weight=(\d+)", l)
    if m:
        seen[m.group(1)] = (int(m.group(5)), int(m.group(6)))
bad = [n for n, v in idx.items() if n in seen and (seen[n][0] != v["d"] or seen[n][1] != v["min_weight_words"])]
print(f"second check: {sum(1 for n in idx if n in seen)} of {len(idx)} codes done, {len(bad)} disagree", bad)
PY
