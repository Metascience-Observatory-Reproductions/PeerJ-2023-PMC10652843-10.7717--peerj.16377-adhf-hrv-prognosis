"""Regenerate the patient columns of the supplementary file of
Liu, Wang & Wang, "The correlation between heart rate variability index and vulnerability prognosis
in patients with acute decompensated heart failure", PeerJ 11: e16377 (2023),
https://doi.org/10.7717/peerj.16377, and compare every cell with the published one.

Recipe (MATLAB, default generator, i.e. a fresh session or rng(0)):

    rng(0); z = randn(2273,1);                      % one stream, seed 0
    x = round(mu + sd*z(s+1 : s+n), decimals);      % one column of one group

There are 30 blocks (15 columns x 2 groups; n = 31 poor, 97 good prognosis). mu and sd are the
mean and SD printed in the paper's Tables 1, 2 and 3, s is the stream position; all are listed in
blocks.py. A cell counts as reproduced when the published value equals the generated value rounded
(half up) to the column's printed decimals.

  * 24 blocks (the 12 columns of Tables 2 and 3) match in row order.
  * 6 blocks (age, BMI and length of stay, Table 1) match as a set: the sorted published values
    equal the sorted generated values, but the rows are in a different order. In compare.csv the
    generated value of such a column is the generated value of the same rank as the published one
    (ties in the published values are assigned in row order), and `<column>_draw` is the 0-based
    stream position of that draw.

MATLAB's randn (a ziggurat transform of the Mersenne Twister) has no NumPy equivalent, so z is read
from matlab_randn_seed0.csv: the first 2,273 values of `rng(0); randn(2273,1)`, exported from
MATLAB R2026b. Run replay.m in MATLAB to regenerate them directly.

Writes compare.csv (published, exact generated value, diff = published - generated) and exits
non-zero unless every cell reproduces.

Run:  python replay.py      (needs only numpy)
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

from blocks import BLOCKS, UNORDERED, GROUP_N, COLUMNS, UNORDERED_COLUMNS

HERE = Path(__file__).resolve().parent
NAME = "PeerJ-2023-PMC10652843-10.7717--peerj.16377-adhf-hrv-prognosis"
sci = lambda d: "0" if d == 0 else f"{d:.2e}"      # published minus generated
rnd = lambda x, dec: math.floor(x * 10 ** dec + 0.5) / 10 ** dec      # round half up at the printed decimals

z = np.array([float(r["randn"]) for r in csv.DictReader(open(HERE / "matlab_randn_seed0.csv"))])
table = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
by_group = {g: [r for r in table if r["group"] == g] for g in GROUP_N}
for g, n in GROUP_N.items():
    assert len(by_group[g]) == n, g

# res[group][column] = (exact generated value per row, published value per row, stream position per row)
res = {g: {} for g in GROUP_N}
n_ok = {"row order": 0, "as a set": 0}
n_tot = {"row order": 0, "as a set": 0}
per_group = {g: {"row order": [0, 0], "as a set": [0, 0]} for g in GROUP_N}


def tally(g, kind, ok, n):
    n_ok[kind] += ok
    n_tot[kind] += n
    per_group[g][kind][0] += ok
    per_group[g][kind][1] += n


for g, col, start, mu, sd, dec in BLOCKS:
    n = GROUP_N[g]
    exact = mu + sd * z[start:start + n]
    pub = [float(r[col]) for r in by_group[g]]
    ok = sum(abs(rnd(x, dec) - p) < 1e-9 for p, x in zip(pub, exact))
    res[g][col] = (exact, pub, start + np.arange(n))
    tally(g, "row order", ok, n)

for g, col, start, mu, sd, dec in UNORDERED:
    n = GROUP_N[g]
    exact = mu + sd * z[start:start + n]
    pub = np.array([float(r[col]) for r in by_group[g]])
    draw_order = np.argsort(exact, kind="stable")           # generated draws, smallest first
    row_order = np.argsort(pub, kind="stable")              # published rows, smallest first
    gen_by_row = np.empty(n)
    draw_by_row = np.empty(n, dtype=int)
    gen_by_row[row_order] = exact[draw_order]
    draw_by_row[row_order] = start + draw_order
    ok = sum(abs(rnd(x, dec) - p) < 1e-9 for p, x in zip(pub, gen_by_row))
    res[g][col] = (gen_by_row, list(pub), draw_by_row)
    tally(g, "as a set", ok, n)

ident = ["group", "sheet_row", "Num"]
fields = list(ident)
for c in COLUMNS:
    fields += [f"{c}_{k}" for k in ("published", "generated", "diff")]
for c in UNORDERED_COLUMNS:
    fields += [f"{c}_{k}" for k in ("published", "generated", "diff", "draw")]
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fields)
    w.writeheader()
    for g, n in GROUP_N.items():
        for i, r in enumerate(by_group[g]):
            row = {k: r[k] for k in ident}
            for c in COLUMNS + UNORDERED_COLUMNS:
                exact, pub, draws = res[g][c]
                row[f"{c}_published"] = r[c]
                row[f"{c}_generated"] = repr(float(exact[i]))
                row[f"{c}_diff"] = sci(pub[i] - float(exact[i]))
                if c in UNORDERED_COLUMNS:
                    row[f"{c}_draw"] = int(draws[i])
            w.writerow(row)

for g in GROUP_N:
    for kind in ("row order", "as a set"):
        ok, tot = per_group[g][kind]
        print(f"{g:26} {ok:5d} of {tot:5d} cells reproduced ({kind})")
ok_all = sum(n_ok.values())
tot_all = sum(n_tot.values())
print(f"\n{ok_all} of {tot_all} published cells reproduced at their printed precision "
      f"({n_ok['row order']} of {n_tot['row order']} in row order in 24 column blocks, "
      f"{n_ok['as a set']} of {n_tot['as a set']} as a set in 6 column blocks).")
sys.exit(0 if ok_all == tot_all else 1)
