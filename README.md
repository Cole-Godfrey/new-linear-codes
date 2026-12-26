# new linear codes

linear codes with a larger minimum distance than the best one listed at
[codetables.de](https://www.codetables.de) for the same field, length and dimension.
a code [n,k,d] over gf(q), the field with q elements, has length n, dimension k and minimum
distance d. the table was read on 2026-12-26.

every code in the list was checked by listing all of its codewords, with two programs that
share no code.

## the codes

49 table entries are improved by a code that nobody else has posted. 37 of them by a code in this repo, the other 12 by shortening, puncturing or padding one of those codes or taking a subcode.

| field | n | k | d | table had | upper bound | from |
|---|---|---|---|---|---|---|
| gf(2) | 185 | 19 | 73 | 72 | 81 | search |
| gf(2) | 186 | 19 | 74 | 72 | 82 | search |
| gf(3) | 172 | 11 | 100 | 99 | 107 | search |
| gf(3) | 174 | 12 | 99 | 98 | 107 | search |
| gf(3) | 50 | 13 | 22 | 21 | 25 | search |
| gf(3) | 165 | 13 | 91 | 90 | 100 | search |
| gf(3) | 243 | 13 | 140 | 138 | 151 | search |
| gf(3) | 47 | 14 | 19 | 18 | 22 | search |
| gf(3) | 50 | 14 | 21 | 20 | 24 | search |
| gf(3) | 63 | 14 | 28 | 27 | 33 | search |
| gf(3) | 50 | 15 | 20 | 19 | 24 | search |
| gf(3) | 64 | 15 | 28 | 27 | 33 | search |
| gf(3) | 175 | 15 | 94 | 93 | 105 | puncture of n176 k15 d95 |
| gf(3) | 176 | 15 | 95 | 93 | 105 | search |
| gf(3) | 177 | 15 | 96 | 94 | 106 | search |
| gf(3) | 178 | 15 | 96 | 95 | 107 | search |
| gf(4) | 82 | 9 | 51 | 50 | 55 | puncture+shorten of n84 k10 d52 |
| gf(4) | 83 | 9 | 52 | 51 | 56 | shorten of n84 k10 d52 |
| gf(4) | 81 | 10 | 49 | 48 | 54 | puncture+puncture+puncture of n84 k10 d52 |
| gf(4) | 82 | 10 | 50 | 49 | 54 | puncture+puncture of n84 k10 d52 |
| gf(4) | 83 | 10 | 51 | 50 | 55 | puncture of n84 k10 d52 |
| gf(4) | 84 | 10 | 52 | 51 | 56 | search |
| gf(4) | 146 | 10 | 95 | 93 | 102 | puncture of n147 k10 d96 |
| gf(4) | 147 | 10 | 96 | 94 | 103 | search |
| gf(4) | 148 | 10 | 96 | 94 | 103 | search |
| gf(4) | 214 | 10 | 143 | 141 | 153 | search |
| gf(4) | 215 | 10 | 144 | 142 | 153 | search |
| gf(4) | 136 | 11 | 85 | 84 | 93 | search |
| gf(4) | 155 | 11 | 99 | 97 | 107 | search |
| gf(4) | 156 | 11 | 100 | 98 | 108 | search |
| gf(4) | 141 | 12 | 87 | 86 | 96 | search |
| gf(4) | 142 | 12 | 88 | 87 | 97 | search |
| gf(4) | 173 | 12 | 109 | 108 | 119 | puncture+puncture of n175 k12 d111 |
| gf(4) | 174 | 12 | 110 | 109 | 120 | puncture of n175 k12 d111 |
| gf(4) | 175 | 12 | 111 | 110 | 121 | search |
| gf(4) | 176 | 12 | 112 | 110 | 121 | search |
| gf(4) | 177 | 12 | 112 | 111 | 122 | search |
| gf(4) | 50 | 14 | 23 | 22 | 28 | search |
| gf(4) | 61 | 14 | 30 | 29 | 36 | shorten of n62 k15 d30 |
| gf(4) | 147 | 14 | 87 | 86 | 98 | search |
| gf(4) | 148 | 14 | 88 | 87 | 99 | search |
| gf(4) | 61 | 15 | 29 | 28 | 35 | puncture of n62 k15 d30 |
| gf(4) | 62 | 15 | 30 | 29 | 35 | search |
| gf(4) | 71 | 15 | 35 | 34 | 42 | search |
| gf(4) | 72 | 15 | 35 | 34 | 43 | search |
| gf(4) | 73 | 15 | 36 | 35 | 43 | search |
| gf(8) | 29 | 7 | 19 | 18 | 21 | puncture of n30 k7 d20 |
| gf(8) | 30 | 7 | 20 | 19 | 21 | search |
| gf(8) | 128 | 10 | 94 | 93 | 104 | search |

the search improved 323 entries in all. for the other 274 someone else had already posted a code at least as good, so they are left out here. `results/improved.tsv` has all of them, and its last column names the earlier source.

what "new" means here: not in the table at codetables.de, and not in any public list of new
codes i could find. 2026 brought many such lists, on arxiv, zenodo and github, and most of
their codes are not in the table yet. `data/known_extra.txt` has the entries of about 45 of
them, each with its source, and the entries that follow from those by combining two codes
(`scripts/combine.py`).

two things could not be checked. the table has a backlog of submissions that are not public,
and chen's database of quasi-twisted codes was offline.

## files

each code has a generator matrix in `results/codes/`. the first line of a file is `q n k`, and
the k rows of n numbers follow. `results/codes/index.json` says how each code is built and how
many codewords of minimum weight it has. `results/check.magma` has all codes as magma input,
each followed by a call to `MinimumDistance`. `results/new_codes.magma` has only the codes
of the list above.

for q = 4, 8 and 9 a field element is written as a number. its digits in base 2 (base 3 for
q = 9) are the coefficients of a polynomial in w, lowest power first, so over gf(4) the number
2 is w and 3 is w+1. here w is a root of w^2+w+1 for q = 4, of w^3+w+1 for q = 8 and of
w^2+2w+2 for q = 9.

## checking a code

```
mkdir -p build
c++ -O3 -std=c++17 -pthread -o build/mindist src/mindist.cpp
build/mindist results/codes/q4_n84_k10_d52.txt
```

this lists every codeword and prints the minimum distance and the weight distribution.
`scripts/verify_galois.py` does the same in python, with the galois library doing the field
arithmetic.

## how the search works

take the space V = gf(q^d1) x ... x gf(q^dr), which has dimension k = d1+...+dr over gf(q), and
the map A that multiplies the i-th coordinate by a fixed element a_i. pick a point u in V. up to
scalar multiples the points u, Au, A^2 u, ... repeat after some number m of steps. use these m
points as columns of a generator matrix and call that a block. a code is a few blocks side by
side. these are quasi-twisted codes, written in a way that makes the weights easy to tabulate.

a codeword is a linear map from V to gf(q), evaluated on the columns. its weight on one block
depends only on the class of the map in a finite abelian group, and choosing another starting
point u shifts that class. so one weight table per choice of the d_i and a_i is enough, and the
weight table of a code with several blocks is a sum of shifted copies of it. this gives the
exact minimum distance of every candidate without building a matrix.

the search fixes all blocks but one and asks for which shifts of the last block every codeword
reaches a target weight. a few passes over the table answer that for all shifts at once. codes
with two blocks are searched completely this way, and codes with three blocks too when the
group is small. for more blocks a tabu search moves one block at a time. two special cases
with many blocks are also searched completely: blocks at equal steps 0, s, 2s, ..., and all
sets of blocks inside a small cyclic subgroup. both are codes of a larger cyclic group with
some cosets left out.

two additions account for most lengths in the list. the first is short blocks: when u is zero
in some coordinates, its orbit can be shorter than m. the second is construction x: when the
light codewords are the ones that are nonzero on a few chosen coordinates, a short optimal code
on those coordinates is appended as extra columns.

part of the binary codes use the construction of li, li and sun (arxiv 2612.07669). the blocks
of a code as above are sorted into a few classes. vectors are added that are constant on every
block and depend only on its class. some blocks are left out, and a few extra coordinates are
appended, each the sum of some of the added vectors. their paper proves the distances of one
family by hand. here codes of this kind are searched by computer: every choice of the added
vectors, every set of classes, every set of blocks left out of one class, and for each code
the shortest set of extra coordinates that lifts exactly the codewords that need it. this
found their codes again and a few more, of which [185,19,73] and [186,19,74] are in the
list above.
`scripts/labels.py` runs this search.

## running it

```
mkdir -p build
c++ -O3 -std=c++17 -o build/qt src/qt.cpp
scripts/fetch_tables.sh                            # table pages from codetables.de -> data/bounds
python3 scripts/sweep.py 4 10 11 out.log --ells 1,2 --nolocal 1 --kaux 4 --maxdelta 12
python3 scripts/collect.py out.log                 # rebuild every hit and check it again
python3 scripts/derive.py                          # list the improved table entries
python3 scripts/frontier.py                        # data/frontier: the table plus codes known elsewhere
```

the sweep line searches all codes with one or two blocks over gf(4) of dimension 10 and 11.
with `--bounds data/frontier` a sweep only reports codes that beat everything in
`data/known_extra.txt` as well.

two built-in tests guard the weight tables. `build/qt selftest --q 5 --fam 3:4,1:0` compares
the scan with a direct evaluation of every shift, here for gf(125) x gf(5) with a = (w^4, 1).
`build/qt export --verbose 2` with a code's description compares the predicted weight
distribution with a full enumeration.
