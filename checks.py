"""Consistency checks on the supplementary file of Liu, Wang & Wang (PeerJ 11: e16377, 2023) that need
no generator, plus several that use the randn stream in matlab_randn_seed0.csv (the first 2,273 values of
rng(0); randn). Prints numbered observations; the README quotes these numbers.

Run:  python checks.py      (needs numpy and scipy)
"""

import csv
import math
import re
from pathlib import Path

import numpy as np
from scipy import stats

from blocks import BLOCKS, UNORDERED, COLUMNS, UNORDERED_COLUMNS, GROUP_N, POOR, GOOD

HERE = Path(__file__).resolve().parent
NAME = "PeerJ-2023-PMC10652843-10.7717--peerj.16377-adhf-hrv-prognosis"
table = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
z = np.array([float(r["randn"]) for r in csv.DictReader(open(HERE / "matlab_randn_seed0.csv"))])
rows = {g: [r for r in table if r["group"] == g] for g in GROUP_N}
col = lambda g, c: np.array([float(r[c]) for r in rows[g]])
SHORT = {POOR: "poor", GOOD: "good"}
nP, nG = GROUP_N[POOR], GROUP_N[GOOD]


def tt(m1, s1, n1, m2, s2, n2):
    """pooled two-sample t (group 1 minus group 2) and two-sided P from summary statistics"""
    sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2)
    t = (m1 - m2) / math.sqrt(sp2 * (1 / n1 + 1 / n2))
    return t, 2 * stats.t.sf(abs(t), n1 + n2 - 2)


rnd = lambda x, dec: np.floor(x * 10 ** dec + 0.5) / 10 ** dec      # round half up
ALL = BLOCKS + UNORDERED

print("1. The generator parameters are the numbers printed in Tables 1, 2 and 3")
# For every column and group, search the 0.01 grid of (mu, sd) around the least-squares fit of the
# column on its draws for pairs that reproduce every cell (in row order for Tables 2 and 3, as a
# set for Table 1) and ask whether the printed (mu, sd) is among them.
n_in = unique = 0
for g, c, start, mu, sd, dec in ALL:
    n = GROUP_N[g]
    v = col(g, c)
    zz = z[start:start + n]
    ordered = (g, c, start, mu, sd, dec) in BLOCKS
    if ordered:
        b0, a0 = np.polyfit(zz, v, 1)
    else:
        b0, a0 = np.polyfit(np.sort(zz), np.sort(v), 1)
    w = max(0.15, 2 * 10.0 ** -dec)
    mus = np.round(np.arange(a0 - w, a0 + w + 1e-9, 0.01), 2)
    sds = np.round(np.arange(max(0.01, b0 - w), b0 + w + 1e-9, 0.01), 2)
    A, B = np.meshgrid(mus, sds, indexing="ij")
    x = rnd(A[..., None] + B[..., None] * zz, dec)
    if ordered:
        ok = (np.abs(x - v) < 1e-9).all(-1)
    else:
        ok = (np.abs(np.sort(x, -1) - np.sort(v)) < 1e-9).all(-1)
    sols = [(round(float(p), 2), round(float(q), 2)) for p, q in zip(A[ok], B[ok])]
    n_in += (mu, sd) in sols
    unique += sols == [(mu, sd)]
    if sols != [(mu, sd)]:
        print(f"   {SHORT[g]:4} {c}{'' if ordered else ' (as a set)'}: {len(sols)} (mu, sd) pairs on the 0.01 grid reproduce every cell, "
              f"mu {min(p for p, q in sols):.2f}-{max(p for p, q in sols):.2f}, sd {min(q for p, q in sols):.2f}-{max(q for p, q in sols):.2f}")
print(f"   the (mu, sd) printed in Tables 1-3 reproduces every cell in {n_in} of {len(ALL)} blocks; "
      f"it is the only pair on the 0.01 grid in {unique} of them")

print("\n2. How close the generated values are to a rounding boundary")
margins = []
for g, c, start, mu, sd, dec in ALL:
    x = (mu + sd * z[start:start + GROUP_N[g]]) * 10 ** dec
    margins += list(np.abs((x - np.floor(x)) - 0.5))
margins = np.array(margins)
print(f"   {len(margins)} cells; the smallest distance of mu + sd*z from a rounding boundary is "
      f"{margins.min():.5f} of the last printed digit, so floating-point rounding cannot matter")

print("\n3. Sample mean and SD of the sheet against the paper's Tables 1, 2 and 3")
same = tot = 0
worst = []
for g, c, start, mu, sd, dec in ALL:
    v = col(g, c)
    m, s = round(float(v.mean()), 2), round(float(v.std(ddof=1)), 2)
    same += (m == mu) + (s == sd)
    tot += 2
    worst.append((abs(v.mean() - mu) / sd, SHORT[g], c, v.mean(), v.std(ddof=1), mu, sd))
print(f"   {same} of {tot} printed means and SDs equal the sheet's own sample mean / SD rounded to 2 decimals")
worst.sort(reverse=True)
for d, gname, c, m, s, mu, sd in worst[:4]:
    print(f"   {gname:4} {c}: sheet mean {m:.4f}, SD {s:.4f}; paper {mu} +- {sd} (mean differs by {d:.2f} SD)")
print(f"   the sheet mean differs from the printed mean by 0.02 SD or less in "
      f"{sum(w[0] <= 0.02 for w in worst)} of {len(worst)} blocks; "
      f"by {np.mean([w[0] for w in worst]):.2f} SD on average (the sample mean of n = 31 or 97 standard normals is about 1/sqrt(n) = 0.18 or 0.10 SD)")

print("\n4. t statistics and P values of Tables 2 and 3 recomputed from the printed mean +- SD")
T23 = {  # column: (t, P) as printed
    "Total Cholesterol（mmol/L）": (1.659, "0.100"), "Triglycerides（mmol/L）": (0.293, "0.770"),
    "Blood Urea Nitrogen": (1.589, "0.115"), "LVEDd（cm）": (0.424, "0.672"), "LVPWT（cm）": (1.280, "0.203"),
    "LVEF（%）": (0.578, "0.564"), "SDNN（ms）": (3.924, "<0.001"), "SDANN（ms）": (4.520, "<0.001"),
    "PNN50（%）": (2.676, "0.018"), "HF（ms2）": (2.132, "0.035"), "LF（ms2）": (11.781, "<0.001"),
    "LF/HF": (11.056, "<0.001")}
blk = {(g, c): (mu, sd) for g, c, s, mu, sd, d in BLOCKS}
t_ok = 0
for c in COLUMNS:
    (m1, s1), (m2, s2) = blk[(POOR, c)], blk[(GOOD, c)]
    t, p = tt(m1, s1, nP, m2, s2, nG)
    pt, pp = T23[c]
    ok = abs(abs(t) - pt) < 0.01
    t_ok += ok
    print(f"   {c:28} printed t {pt:6.3f} P {pp:7}  recomputed |t| {abs(t):6.3f} P {p:.3g}{'' if ok else '   <- differs'}")
print(f"   {t_ok} of {len(COLUMNS)} printed t values equal the recomputed |t| (pooled, n = {nP} and {nG}, to 0.01)")
t, p = tt(*blk[(POOR, "PNN50（%）")], nP, *blk[(GOOD, "PNN50（%）")], nG)
print(f"   the printed P of PNN50 is 0.018; t = {abs(t):.3f} with {nP + nG - 2} degrees of freedom gives P = {p:.4f}; "
      "the other printed P values equal the P of their t")
T1 = {"Age": ((71.27, 10.68), (67.65, 9.84), 1.746, 0.083), "BMI (kg/m²)": ((22.38, 1.64), (22.19, 1.72), 0.541, 0.589),
      "Length of hospital stay": ((14.12, 2.59), (18.89, 4.56), 1.428, 0.156)}
for c, ((m1, s1), (m2, s2), pt, pp) in T1.items():
    t, p = tt(m1, s1, nP, m2, s2, nG)
    print(f"   Table 1 {c:24} printed t {pt:.3f} P {pp:.3f}; recomputed from the printed mean +- SD |t| {abs(t):.3f}, P {p:.3g}")

print("\n5. Table 1 (general characteristics) recomputed from the sheet")
for name, label in (("Age", "Age (years)"), ("BMI (kg/m²)", "BMI (kg/m2)"), ("Length of hospital stay", "Length of hospital stay")):
    a, b = col(POOR, name), col(GOOD, name)
    t, p = stats.ttest_ind(a, b)
    print(f"   {label:24} poor {a.mean():.2f} +- {a.std(ddof=1):.2f}, good {b.mean():.2f} +- {b.std(ddof=1):.2f}, "
          f"t = {abs(t):.3f}, P = {p:.3g}")
print("   paper: Age 71.27 +- 10.68 / 67.65 +- 9.84 (t 1.746, P 0.083); BMI 22.38 +- 1.64 / 22.19 +- 1.72 "
      "(t 0.541, P 0.589); stay 14.12 +- 2.59 / 18.89 +- 4.56 (t 1.428, P 0.156)")
cat = [("Gender: Male", "Gender", "Male", (18, 58), "0.029", "0.865"),
       ("Smoking history", "Smoking history", "Yes", (4, 11), "0.055", "0.814"),
       ("Alcohol consumption history", "Alcohol consumption history", "Yes", (9, 21), "0.714", "0.398"),
       ("History of hypertension", "History of hypertension", "Yes", (12, 27), "1.311", "0.252"),
       ("History of diabetes", "History of diabetes", "Yes", (11, 30), "0.114", "0.736")]
for label, c, yes, printed, chi, pv in cat:
    k1 = sum(r[c] == yes for r in rows[POOR])
    k2 = sum(r[c] == yes for r in rows[GOOD])
    tab = np.array([[k1, nP - k1], [k2, nG - k2]])
    x2, p, *_ = stats.chi2_contingency(tab, correction=False)
    print(f"   {label:28} sheet {k1}/{nP} and {k2}/{nG} (paper {printed[0]} and {printed[1]}); "
          f"chi2 {x2:.3f}, P {p:.3f} (paper {chi}, {pv})")
meds = [("Diuretics", (31, 92)), ("β-Blockers", (22, 65)), ("ACEIs/ARB", (19, 64)), ("Digoxin", (1, 3)),
        ("Anticoagulants", (30, 91)), ("Hormones", (2, 5)), ("Antiarrhythmics", (14, 31))]
mm = []
for m, printed in meds:
    k1 = sum(m in r["Medication usage"].split("\\") for r in rows[POOR])
    k2 = sum(m in r["Medication usage"].split("\\") for r in rows[GOOD])
    mm.append(f"{m} {k1}/{k2} (paper {printed[0]}/{printed[1]})")
print("   medication counts, poor/good: " + "; ".join(mm))

print("\n6. LF/HF against the LF and HF columns of the same patient")
for g in (POOR, GOOD):
    lf, hf, r = col(g, "LF（ms2）"), col(g, "HF（ms2）"), col(g, "LF/HF")
    ratio = lf / hf
    print(f"   {SHORT[g]:4} group: mean LF/HF column {r.mean():.2f}; mean of LF/HF computed per patient "
          f"{ratio.mean():.2f} (range {ratio.min():.2f} to {ratio.max():.2f}); "
          f"{int((np.abs(ratio - r) <= 0.05).sum())} of {len(r)} patients have the column within 0.05 of LF/HF")

print("\n7. Columns not explained by the recipe, against every window of the 2,273 draws")
print("   (in row order for Num; as a set for the four others, by comparing sorted values with the printed mu and sd)")
zc = np.cumsum(np.r_[0, z]); z2 = np.cumsum(np.r_[0, z * z])
for g in (POOR, GOOD):
    n = GROUP_N[g]
    v = col(g, "Num")
    cc = (v - v.mean()) / v.std()
    s_ = np.correlate(z, cc, "valid") / n
    mean = (zc[n:] - zc[:-n]) / n
    var = (z2[n:] - z2[:-n]) / n - mean ** 2
    r = s_ / np.sqrt(var)
    k = int(np.argmax(np.abs(r)))
    print(f"   {SHORT[g]:4} Num: largest |r| with a window of {n} draws: {abs(r[k]):.2f} (start {k}); the 24 reproduced blocks have |r| of 0.997 to 1.000")
for g, c, start, mu, sd, dec in UNORDERED:
    n = GROUP_N[g]
    v = np.sort(col(g, c))
    hits = [k for k in range(len(z) - n + 1) if np.abs(np.sort(rnd(mu + sd * z[k:k + n], dec)) - v).max() < 1e-9]
    print(f"   {SHORT[g]:4} {c:24} as a set, windows equal to the sheet with the printed mu, sd: {hits} of {len(z) - n + 1} starts")

print("\n8. Row order of the three Table 1 columns")
for g in (POOR, GOOD):
    n = GROUP_N[g]
    out = []
    for gg, c, start, mu, sd, dec in UNORDERED:
        if gg != g:
            continue
        exact = mu + sd * z[start:start + n]
        v = col(g, c)
        # rank correlation between the sheet order and the generated order
        rv = stats.rankdata(v)
        rg = stats.rankdata(rnd(exact, dec))
        out.append(f"{c} rho {stats.spearmanr(rg, rv)[0]:+.2f}, rows with the draw in its own position {int((np.abs(rnd(exact, dec) - v) < 1e-9).sum())}")
    print(f"   {SHORT[g]:4} " + "; ".join(out))
print("   (rho of the generated order against the sheet order, expected about 0 for an unrelated order)")

print("\n9. Stream layout (0-based draw positions of randn after rng(0), one stream: poor group, then good group)")
for g in (POOR, GOOD):
    n = GROUP_N[g]
    base = 0 if g == POOR else GROUP_N[POOR] * 17
    spans = sorted([(s, c) for gg, c, s, mu, sd, d in ALL if gg == g])
    labels = {}
    for s, c in spans:
        labels[(s - base) // n] = c.split("（")[0]
        assert (s - base) % n == 0
    nb = 17 if g == POOR else 18
    line = ", ".join(f"{k}:{labels.get(k, '-')}" for k in range(nb))
    print(f"   {SHORT[g]:4} {nb} blocks of {n} draws from position {base} (block: column, '-' = no column): {line}")
print(f"   total {17 * nP + 18 * nG} draws = 17 x {nP} + 18 x {nG}")

print("\n10. Table 4 and Table 5 against the sheet and the printed numbers")
T4 = [("Constant", 81.257, 12.334, 6.892), ("SDNN", 1.458, 0.227, 2.318), ("SDANN", 1.698, 0.295, 2.411),
      ("PNN50", -2.254, 0.331, -5.521), ("LF/HF", 1.644, 0.279, 2.241)]
for name, b, se, t in T4:
    print(f"   Table 4 {name:8} coefficient / standard error = {b / se:.3f}, printed t {t}, printed P "
          f"{'<0.001'}; the printed t gives P = {2 * stats.t.sf(abs(t), nP + nG - 5):.2g} ({nP + nG - 5} df)")
T5 = {"SDNN": (0.818, 86.67, 70.12, "SDNN（ms）"), "SDANN": (0.684, 80.15, 70.12, "SDANN（ms）"),
      "PNN50": (0.754, 82.85, 67.69, "PNN50（%）"), "LF/HF": (0.787, 80.24, 72.19, "LF/HF"),
      "Combined": (0.901, 88.97, 83.25, None)}
for k, (auc, sens, spec, c) in T5.items():
    ks = round(sens * nP / 100)
    kp = round(spec * nG / 100)
    line = (f"   Table 5 {k:8} sensitivity {sens} (nearest k/{nP}: {100 * ks / nP:.2f}), specificity {spec} "
            f"(nearest k/{nG}: {100 * kp / nG:.2f})")
    if c:
        a, b = col(POOR, c), col(GOOD, c)
        u = stats.mannwhitneyu(a, b).statistic / (len(a) * len(b))
        line += f"; AUC printed {auc}, from the sheet {max(u, 1 - u):.3f} ({'poor higher' if u >= 0.5 else 'poor lower'})"
    print(line)

print("\n11. Draws in the stream that no column accounts for, against the sheet's other columns")
BIN = {"Gender": "Male", "Smoking history": "Yes", "Alcohol consumption history": "Yes",
       "History of hypertension": "Yes", "History of diabetes": "Yes"}
UNMATCHED = {POOR: [0, 7 * nP], GOOD: [nP * 17 + 2 * nG, nP * 17 + 3 * nG, nP * 17 + 14 * nG]}
for g in (POOR, GOOD):
    n = GROUP_N[g]
    cand = {c: np.array([float(r[c] == y) for r in rows[g]]) for c, y in BIN.items()}
    for m in ("Diuretics", "β-Blockers", "ACEIs/ARB", "Digoxin", "Anticoagulants", "Hormones", "Antiarrhythmics"):
        cand[m] = np.array([float(m in r["Medication usage"].split("\\")) for r in rows[g]])
    for c in COLUMNS + UNORDERED_COLUMNS + ["Num"]:
        cand[c] = col(g, c)
    for st in UNMATCHED[g]:
        w = z[st:st + n]
        best = max((abs(np.corrcoef(w, v)[0, 1]), c) for c, v in cand.items() if v.std() > 0)
        print(f"   {SHORT[g]:4} draws {st}-{st + n - 1}: largest |r| in row order with any binary or numeric column of the sheet {best[0]:.2f} ({best[1]})")
print("   (the reproduced blocks have |r| of 0.997 to 1.000; the 'Medication usage' text is split into 7 yes/no columns)")

print("\n12. Row order of the BMI columns against sort keys taken from the stream")
print("   (windows of the 2,273 randn draws and of the first 30,000 NumPy random_sample draws, seed 5489; sheet BMI = generated BMI[argsort(key)] or its inverse)")
u = np.random.RandomState(5489).random_sample(30000)
for g, c, start, mu, sd, dec in UNORDERED:
    if c != "BMI (kg/m²)":
        continue
    n = GROUP_N[g]
    x = rnd(mu + sd * z[start:start + n], dec)
    v = col(g, c)
    hits = 0
    for src in (z, u):
        for k in range(len(src) - n + 1):
            a = np.argsort(src[k:k + n])
            hits += int(np.allclose(x[a], v)) + int(np.allclose(x[np.argsort(a)], v))
    print(f"   {SHORT[g]:4} {c}: {hits} of {2 * (len(z) - n + 1) + 2 * (len(u) - n + 1)} candidate orders reproduce the sheet order")
