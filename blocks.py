"""The column blocks: one per column and group, each `round(mu + sd * z[start:start+n], decimals)`.

z is MATLAB's rng(0); z = randn(2273,1) (0-based stream positions). mu and sd are the numbers printed
in the paper's Table 1, 2 and 3 (mean +- SD) for the poor and good prognosis group; `decimals` is
the number of decimals the workbook shows in the column.

BLOCKS (24): Table 2 and 3 columns, equal to the generated values in row order.
UNORDERED (6): Table 1 columns (age, BMI, length of stay), equal to the generated values as a set but
in a different row order.
"""

GROUP_N = {"the poor prognosis group": 31, "the good prognosis group": 97}

# column: (decimals, poor start, poor mu, poor sd, good start, good mu, good sd)
_COLS = [
    ("Total Cholesterol（mmol/L）", 1, 124, 4.21, 0.56, 1012, 3.97, 0.74),
    ("Triglycerides（mmol/L）", 1, 155, 1.29, 0.45, 1109, 1.32, 0.51),
    ("Blood Urea Nitrogen", 1, 186, 11.25, 2.94, 1206, 10.19, 3.32),
    ("LVEDd（cm）", 2, 279, 5.72, 0.89, 1303, 5.65, 0.77),
    ("LVPWT（cm）", 2, 248, 0.93, 0.06, 1400, 0.91, 0.08),
    ("LVEF（%）", 2, 310, 45.24, 11.23, 1497, 46.61, 11.57),
    ("SDNN（ms）", 1, 341, 139.59, 26.22, 1594, 115.65, 30.54),
    ("SDANN（ms）", 1, 372, 118.15, 16.82, 1691, 103.63, 15.16),
    ("PNN50（%）", 1, 403, 9.65, 1.15, 1788, 10.49, 1.62),
    ("HF（ms2）", 1, 434, 125.41, 25.87, 1982, 132.54, 11.65),
    ("LF（ms2）", 1, 465, 449.52, 12.57, 2079, 401.39, 21.57),
    ("LF/HF", 1, 496, 1.89, 0.41, 2176, 1.09, 0.33),
]

POOR, GOOD = "the poor prognosis group", "the good prognosis group"
COLUMNS = [c[0] for c in _COLS]
# (group, column, start, mu, sd, decimals)
BLOCKS = []
for name, dec, ps, pm, psd, gs, gm, gsd in _COLS:
    BLOCKS.append((POOR, name, ps, pm, psd, dec))
for name, dec, ps, pm, psd, gs, gm, gsd in _COLS:
    BLOCKS.append((GOOD, name, gs, gm, gsd, dec))

# Table 1 columns: (column, decimals, poor start, poor mu, poor sd, good start, good mu, good sd)
_T1 = [
    ("Age", 0, 31, 71.27, 10.68, 527, 67.65, 9.84),
    ("BMI (kg/m²)", 2, 62, 22.38, 1.64, 624, 22.19, 1.72),
    ("Length of hospital stay", 0, 93, 14.12, 2.59, 915, 18.89, 4.56),
]
UNORDERED_COLUMNS = [c[0] for c in _T1]
UNORDERED = []
for name, dec, ps, pm, psd, gs, gm, gsd in _T1:
    UNORDERED.append((POOR, name, ps, pm, psd, dec))
for name, dec, ps, pm, psd, gs, gm, gsd in _T1:
    UNORDERED.append((GOOD, name, gs, gm, gsd, dec))
