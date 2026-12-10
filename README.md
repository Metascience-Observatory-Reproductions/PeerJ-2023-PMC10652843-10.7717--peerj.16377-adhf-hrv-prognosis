# Reproducing data in "The correlation between heart rate variability index and vulnerability prognosis in patients with acute decompensated heart failure" with a random number generator

**Summary**

- 1,920 values in the paper's supplementary file ("Supplemental Information 1 Raw Data": 128 patients, two sheets) are reproduced exactly: 1,536 cells (12 laboratory, echocardiographic and HRV columns × 128 patients) in row order, and 384 cells (age, BMI and length of stay) as a set of values in a different row order.
- Recipe: MATLAB's default generator, `rng(0); z = randn(2273,1)`, one stream. Each column is `round(mu + sd*z(block))`, with `mu` and `sd` the mean and SD that the paper prints in its Tables 1–3 for that group.
- The paper presents the sheet as the "raw data" of "the clinical records of 128 patients". It does not mention simulated or generated values.
- The printed means and SDs are the generator's parameters, not statistics of the sheet: the sheet's own means and SDs differ from them, while the printed t values follow from the printed means and SDs.

## Paper

Hongbo Liu, Xiaotong Wang, Xiaowei Wang. "The correlation between heart rate variability index and vulnerability prognosis in patients with acute decompensated heart failure". *PeerJ* 11: e16377 (2023). DOI: [10.7717/peerj.16377](https://doi.org/10.7717/peerj.16377). Europe PMC: [PMC10652843](https://europepmc.org/article/PMC/PMC10652843).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`peerj-11-16377-s001.xlsx` has two data sheets, "the poor prognosis group" (31 patients) and "the good prognosis group" (97), each with 22 columns: `Num`, age, gender, BMI, smoking, alcohol, hypertension, diabetes, medication, length of hospital stay, total cholesterol, triglycerides, blood urea nitrogen, LVEDd, LVPWT, LVEF, SDNN, SDANN, PNN50, HF, LF and LF/HF. The repo CSV transcribes both sheets, with the paper's column names.

What the paper says (Methods, Study subjects): "A retrospective analysis was performed on the clinical records of 128 patients diagnosed with ADHF". Data collection: "Patient clinical data were collected, including (1) general information: age, gender, body mass index (BMI), smoking history". Statistical methods: "Continuous variables that exhibited a normal distribution were presented as mean values along with their corresponding standard deviations". Table 1 is "Comparison of general characteristics between two groups."; Data availability: "The raw data is available in the Supplemental File". The paper names SPSS 23.0 for the statistics; it does not mention MATLAB or generated values.

## Finding

```matlab
% MATLAB: the default generator (Mersenne Twister, seed 0), one stream of 2,273 normal draws.
% (GNU Octave runs this, but its randn is a different algorithm and gives other numbers.)
rng(0);  z = randn(2273, 1);
blk = @(s, n) z(s+1 : s+n);                % s = 0-based position in the stream
rnd = @(x, d) round(x * 10^d) / 10^d;      % round to d decimals

% Poor prognosis group, n = 31, draws 0-526 (draws 0-30 and 217-247 match no column).
% Table 1 columns: the sheet holds the same values in another row order.
poor.age   = rnd(71.27  + 10.68*blk(31, 31),  0);
poor.bmi   = rnd(22.38  +  1.64*blk(62, 31),  2);
poor.stay  = rnd(14.12  +  2.59*blk(93, 31),  0);
% Table 2 and 3 columns: equal to the sheet in row order.
poor.chol  = rnd(4.21   +  0.56*blk(124, 31), 1);
poor.tg    = rnd(1.29   +  0.45*blk(155, 31), 1);
poor.bun   = rnd(11.25  +  2.94*blk(186, 31), 1);
poor.lvpwt = rnd(0.93   +  0.06*blk(248, 31), 2);
poor.lvedd = rnd(5.72   +  0.89*blk(279, 31), 2);
poor.lvef  = rnd(45.24  + 11.23*blk(310, 31), 2);
poor.sdnn  = rnd(139.59 + 26.22*blk(341, 31), 1);
poor.sdann = rnd(118.15 + 16.82*blk(372, 31), 1);
poor.pnn50 = rnd(9.65   +  1.15*blk(403, 31), 1);
poor.hf    = rnd(125.41 + 25.87*blk(434, 31), 1);
poor.lf    = rnd(449.52 + 12.57*blk(465, 31), 1);
poor.lfhf  = rnd(1.89   +  0.41*blk(496, 31), 1);

% Good prognosis group, n = 97, draws 527-2272 (721-914 and 1885-1981 match no column).
good.age   = rnd(67.65  +  9.84*blk(527, 97),  0);
good.bmi   = rnd(22.19  +  1.72*blk(624, 97),  2);
good.stay  = rnd(18.89  +  4.56*blk(915, 97),  0);
good.chol  = rnd(3.97   +  0.74*blk(1012, 97), 1);
good.tg    = rnd(1.32   +  0.51*blk(1109, 97), 1);
good.bun   = rnd(10.19  +  3.32*blk(1206, 97), 1);
good.lvedd = rnd(5.65   +  0.77*blk(1303, 97), 2);
good.lvpwt = rnd(0.91   +  0.08*blk(1400, 97), 2);
good.lvef  = rnd(46.61  + 11.57*blk(1497, 97), 2);
good.sdnn  = rnd(115.65 + 30.54*blk(1594, 97), 1);
good.sdann = rnd(103.63 + 15.16*blk(1691, 97), 1);
good.pnn50 = rnd(10.49  +  1.62*blk(1788, 97), 1);
good.hf    = rnd(132.54 + 11.65*blk(1982, 97), 1);
good.lf    = rnd(401.39 + 21.57*blk(2079, 97), 1);
good.lfhf  = rnd(1.09   +  0.33*blk(2176, 97), 1);
```

- 30 column blocks: 15 columns × 2 groups, 31 draws for the poor and 97 for the good group. The 24 blocks of Tables 2 and 3 equal the sheet column cell by cell. The 6 blocks of Table 1 (age, BMI, length of stay) equal the sheet column only after sorting both; the rows are in another order, and `compare.csv` pairs each published value with the generated value of the same rank (`<column>_draw` gives its stream position).
- Values are normal draws with the printed mean and SD, rounded to the printed decimals (1 decimal for cholesterol, triglycerides, urea nitrogen and the HRV columns; 2 for LVEDd, LVPWT, LVEF and BMI; 0 for age and stay).
- The blocks are consecutive in one stream: the poor group fills draws 0–526 (17 blocks of 31), the good group draws 527–2272 (18 blocks of 97), so one program drew the poor group first. Five blocks belong to no column.
- The paper does not say these values were simulated.

Replay (`python replay.py`) prints:

```
1920 of 1920 published cells reproduced at their printed precision (1536 of 1536 in row order in 24 column blocks, 384 of 384 as a set in 6 column blocks).
```

## Published vs generated values

Row-order columns (first two and last patient of each group; generated values rounded as printed). All cells are in `compare.csv`.

<table>
<tr><th rowspan="2">group</th><th rowspan="2">sheet row</th><th colspan="2">Total cholesterol (mmol/L)</th><th colspan="2">LVEF (%)</th><th colspan="2">SDNN (ms)</th><th colspan="2">LF/HF</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>poor</td><td>2</td><td>3.9</td><td>3.9</td><td>55.32</td><td>55.32</td><td>132.9</td><td>132.9</td><td>1.6</td><td>1.6</td></tr>
<tr><td>poor</td><td>3</td><td>4.1</td><td>4.1</td><td>43.76</td><td>43.76</td><td>143.9</td><td>143.9</td><td>1.2</td><td>1.2</td></tr>
<tr><td>poor</td><td>32</td><td>4.8</td><td>4.8</td><td>29.54</td><td>29.54</td><td>144.6</td><td>144.6</td><td>2.8</td><td>2.8</td></tr>
<tr><td>good</td><td>2</td><td>2.1</td><td>2.1</td><td>43.91</td><td>43.91</td><td>104.3</td><td>104.3</td><td>1.4</td><td>1.4</td></tr>
<tr><td>good</td><td>3</td><td>4.3</td><td>4.3</td><td>51.28</td><td>51.28</td><td>108.9</td><td>108.9</td><td>1.2</td><td>1.2</td></tr>
<tr><td>good</td><td>98</td><td>3</td><td>3</td><td>28.41</td><td>28.41</td><td>89.6</td><td>89.6</td><td>1.7</td><td>1.7</td></tr>
</table>

Order-free columns, sorted by published value (two smallest and the largest). `draw` is the 0-based stream position.

<table>
<tr><th rowspan="2">group, column</th><th rowspan="2">rank</th><th colspan="2">published</th><th colspan="2">generated</th></tr><tr><th>value</th><th>sheet row</th><th>value</th><th>draw</th></tr>
<tr><td>poor, BMI</td><td>1/31</td><td>19.93</td><td>15</td><td>19.93</td><td>66</td></tr>
<tr><td>poor, BMI</td><td>2/31</td><td>20.05</td><td>19</td><td>20.05</td><td>76</td></tr>
<tr><td>poor, BMI</td><td>31/31</td><td>26.23</td><td>11</td><td>26.23</td><td>69</td></tr>
<tr><td>good, age</td><td>1/97</td><td>46</td><td>18</td><td>46</td><td>576</td></tr>
<tr><td>good, age</td><td>2/97</td><td>52</td><td>7</td><td>52</td><td>583</td></tr>
<tr><td>good, age</td><td>97/97</td><td>88</td><td>39</td><td>88</td><td>619</td></tr>
</table>

## Supporting observations

`python checks.py` prints these (also saved in `checks_output.txt`).

1. The printed (mu, sd) of Tables 1–3 reproduces every cell in all 30 blocks. On a 0.01 grid around the fitted values it is the only pair that does so in 23 blocks; in the other 7 a few neighbouring pairs also fit (2 to 7 pairs in five blocks; 309 for poor age and 49 for poor stay, where integer rounding constrains less).
2. The generated values lie at least 0.00008 of the last printed digit from a rounding boundary, so floating-point rounding does not matter.
3. The sheet's own mean and SD equal the printed ones in only 7 of 60 cases. The largest gaps are good blood urea nitrogen (sheet mean 11.29, printed 10.19) and poor total cholesterol (4.04 against 4.21).
4. Table 2 and 3 t values are exactly those of the printed mean ± SD (12 of 12, pooled t-test, n = 31 and 97), and so are Table 1's age and BMI (t 1.746 and 0.541). Table 1's length-of-stay t of 1.428 is not: 14.12 ± 2.59 against 18.89 ± 4.56 gives t = 5.536. The sheet's own stay values give t = 6.018.
5. Computed from the sheet, age is 69.48 ± 10.94 and 69.20 ± 8.44 (printed 71.27 ± 10.68 and 67.65 ± 9.84), BMI 22.51 and 21.89 (printed 22.38 and 22.19), stay 14.19 and 19.56 (printed 14.12 and 18.89). The counts for gender, smoking, alcohol, hypertension, diabetes and the seven medications equal Table 1; the diabetes χ² is 0.224 from those counts (printed 0.114).
6. `LF/HF` is not LF divided by HF within a patient: the per-patient ratio averages 3.94 (poor) and 2.99 (good), against column means of 1.89 and 1.08, and none of the 128 patients has the column within 0.05 of their ratio.
7. For age, BMI and stay, the printed (mu, sd) gives the sheet's set of values at one start position only, out of 2,243 (poor) or 2,177 (good) possible starts.
8. The sheet order of age, BMI and stay is unrelated to the draw order (Spearman −0.21 to +0.30 poor, −0.18 to +0.04 good); no sort key taken from the randn stream or from NumPy's seed-5489 uniform stream gives the BMI order (0 of about 64,000 candidates per group, check 12).
9. Table 4's t values are not coefficient ÷ standard error (for SDNN 1.458 ÷ 0.227 = 6.42, printed t 2.318). Table 5's sensitivities and specificities are not multiples of 1/31 and 1/97 (SDNN sensitivity 86.67; nearest 87.10), and AUCs from the sheet differ from the printed ones (SDNN 0.761 against 0.818; LF/HF 0.909 against 0.787).

## Not explained

- Five stream blocks match no column: draws 0–30 and 217–247 (poor), 721–817, 818–914 and 1885–1981 (good). Their largest correlation with any column of the sheet in row order is 0.33 (check 11). They could be columns that were drawn and not published, or draws that were discarded.
- The row order of age, BMI and length of stay (checks 8 and 12).
- `Num` (1, 2, 3, …), the categorical columns and the medication text are not generated by this recipe; their counts equal Table 1.
- Table 1's stay t and diabetes χ², and Tables 4 and 5, do not follow from the printed numbers or the sheet (checks 4, 5, 9).

## Open checks

- Does `replay.m` run in MATLAB? It generates `randn` itself and compares it with `matlab_randn_seed0.csv`; in this write-up it was run in Octave only, where the CSV is read.
- No earlier version (thesis, preprint) by the authors was searched for.

## Technical notes

- MATLAB's `rng(0)` is the Mersenne Twister initialised with 5489; `randn` applies a ziggurat transform that NumPy does not implement. `matlab_randn_seed0.csv` holds the first 2,273 values of `rng(0); randn(2273,1)`, exported with R2026b by the screening tool's export script. `replay.py` needs only NumPy and this file; Octave's own `randn` differs, so `replay.m` reads the CSV there.
- Block layout (0-based block index within the group; block k starts at k × 31 for the poor group and at 527 + k × 97 for the good group). Poor: 0 none, 1 age, 2 BMI, 3 stay, 4 total cholesterol, 5 triglycerides, 6 urea nitrogen, 7 none, 8 LVPWT, 9 LVEDd, 10 LVEF, 11 SDNN, 12 SDANN, 13 PNN50, 14 HF, 15 LF, 16 LF/HF. Good: 0 age, 1 BMI, 2–3 none, 4 stay, 5 total cholesterol, 6 triglycerides, 7 urea nitrogen, 8 LVEDd, 9 LVPWT, 10 LVEF, 11 SDNN, 12 SDANN, 13 PNN50, 14 none, 15 HF, 16 LF, 17 LF/HF.
- Rounding is half up at the printed decimals. The screen listed seed 0 for the poor group and seed 5489 for the good group's BMI; these are the same stream (identical in the export).
- `screen/` holds the `rngdetect screen` runs on the age, BMI, stay and `Num` columns of each group (CPU, main index); each reports BMI as an order-free match (`kind: sorted`) and nothing else.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'Total Cholesterol（mmol/L）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1012–1108 | — of 97 |
| F1B2 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'Triglycerides（mmol/L）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1109–1205 | — of 97 |
| F1B3 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'Blood Urea Nitrogen' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1206–1302 | — of 97 |
| F1B4 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'LVEDd（cm）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1303–1399 | — of 97 |
| F1B5 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'LVPWT（cm）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1400–1496 | — of 97 |
| F1B6 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'LVEF（%）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1497–1593 | — of 97 |
| F1B7 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'SDNN（ms）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1594–1690 | — of 97 |
| F1B8 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'SDANN（ms）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1691–1787 | — of 97 |
| F1B9 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'PNN50（%）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1788–1884 | — of 97 |
| F1B10 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'HF（ms2）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1982–2078 | — of 97 |
| F1B11 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'LF（ms2）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2079–2175 | — of 97 |
| F1B12 | peerj-11-16377-s001.xlsx [the good prognosis group], column 'LF/HF' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2176–2272 | — of 97 |
| F2B1 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'Total Cholesterol（mmol/L）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 124–154 | — of 31 |
| F2B2 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'Triglycerides（mmol/L）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 155–185 | — of 31 |
| F2B3 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'Blood Urea Nitrogen' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 186–216 | — of 31 |
| F2B4 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'LVEDd（cm）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 279–309 | — of 31 |
| F2B5 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'LVPWT（cm）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 248–278 | — of 31 |
| F2B6 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'LVEF（%）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 310–340 | — of 31 |
| F2B7 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'SDNN（ms）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 341–371 | — of 31 |
| F2B8 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'SDANN（ms）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 372–402 | — of 31 |
| F2B9 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'PNN50（%）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 403–433 | — of 31 |
| F2B10 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'HF（ms2）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 434–464 | — of 31 |
| F2B11 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'LF（ms2）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 465–495 | — of 31 |
| F2B12 | peerj-11-16377-s001.xlsx [the poor prognosis group], column 'LF/HF' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 496–526 | — of 31 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `PeerJ-2023-PMC10652843-10.7717--peerj.16377-adhf-hrv-prognosis.csv` | both sheets of the supplementary file, transcribed |
| `transcribe.py` | builds the CSV from `sources/peerj-11-16377-s001.xlsx` (not committed; needs openpyxl) |
| `blocks.py` | stream position, mean, SD and decimals of each of the 30 blocks |
| `replay.py` | regenerates the cells with NumPy and compares them; writes `compare.csv` |
| `replay.m` | the same in MATLAB or GNU Octave |
| `matlab_randn_seed0.csv` | first 2,273 values of MATLAB `rng(0); randn` |
| `compare.csv` | published, generated, diff for each cell |
| `checks.py`, `checks_output.txt` | the supporting observations and their output |
| `screen/` | `rngdetect screen` runs on the columns the recipe leaves out |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Additional Information and Declarations, Funding). "The authors received no funding for this work."
