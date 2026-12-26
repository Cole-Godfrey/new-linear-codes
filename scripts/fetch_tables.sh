#!/bin/bash
# download the bounds tables from codetables.de, one page per field, into data/raw/bklc
cd "$(dirname "$0")/.."
mkdir -p data/raw/bklc data/bounds
for spec in "2 256" "3 243" "4 256" "5 130" "7 100" "8 130" "9 130"; do
  set -- $spec
  curl -s "https://www.codetables.de/BKLC/Tables.php?q=$1&n0=1&n1=$2&k0=1&k1=$2" -o data/raw/bklc/q$1.html
  sleep 2
done
python3 scripts/parse_tables.py data/raw/bklc data/bounds
