% Regenerate the laboratory, echocardiographic and HRV columns of the supplementary file of
% Liu, Wang & Wang, "The correlation between heart rate variability index and vulnerability prognosis
% in patients with acute decompensated heart failure", PeerJ 11: e16377 (2023), and compare every
% cell with the published value. Runs in MATLAB and in GNU Octave.
%
% Recipe: rng(0) (the default generator), z = randn(2273,1), then for each column block
% x = round(mu + sd*z(s+1 : s+n), decimals), with s, mu, sd and decimals from the tables below (the
% same as blocks.py); n = 31 for the poor and 97 for the good prognosis group. mu and sd are the
% mean and SD printed in the paper's Tables 1, 2 and 3. The 24 blocks of Tables 2 and 3 equal the
% published column in row order; the 6 blocks of Table 1 (age, BMI, length of stay) equal it as a
% set: the sorted published values equal the sorted generated values.
% Octave's randn uses a different transform from MATLAB's, so under Octave the randn values are read
% from matlab_randn_seed0.csv (exported from MATLAB R2026b); in MATLAB they are generated and
% compared with that file.

e = dlmread('matlab_randn_seed0.csv', ',', 1, 0);
if exist('OCTAVE_VERSION', 'builtin')
  z = e(:, 2);
  printf('Octave: randn values read from matlab_randn_seed0.csv\n');
else
  rng(0);
  z = randn(2273, 1);
  printf('MATLAB randn equals matlab_randn_seed0.csv: %d\n', isequal(z, e(:, 2)));
end

% stream start (0-based), mu, sd, decimals; 12 columns of the poor group (n = 31), then of the good group (n = 97)
B = [
 124,4.21,0.56,1;   % poor group, Total Cholesterol（mmol/L）
 155,1.29,0.45,1;   % poor group, Triglycerides（mmol/L）
 186,11.25,2.94,1;   % poor group, Blood Urea Nitrogen
 279,5.72,0.89,2;   % poor group, LVEDd（cm）
 248,0.93,0.06,2;   % poor group, LVPWT（cm）
 310,45.24,11.23,2;   % poor group, LVEF（%）
 341,139.59,26.22,1;   % poor group, SDNN（ms）
 372,118.15,16.82,1;   % poor group, SDANN（ms）
 403,9.65,1.15,1;   % poor group, PNN50（%）
 434,125.41,25.87,1;   % poor group, HF（ms2）
 465,449.52,12.57,1;   % poor group, LF（ms2）
 496,1.89,0.41,1;   % poor group, LF/HF
 1012,3.97,0.74,1;   % good group, Total Cholesterol（mmol/L）
 1109,1.32,0.51,1;   % good group, Triglycerides（mmol/L）
 1206,10.19,3.32,1;   % good group, Blood Urea Nitrogen
 1303,5.65,0.77,2;   % good group, LVEDd（cm）
 1400,0.91,0.08,2;   % good group, LVPWT（cm）
 1497,46.61,11.57,2;   % good group, LVEF（%）
 1594,115.65,30.54,1;   % good group, SDNN（ms）
 1691,103.63,15.16,1;   % good group, SDANN（ms）
 1788,10.49,1.62,1;   % good group, PNN50（%）
 1982,132.54,11.65,1;   % good group, HF（ms2）
 2079,401.39,21.57,1;   % good group, LF（ms2）
 2176,1.09,0.33,1;   % good group, LF/HF
];

% published values: the CSV lists the poor group (31 rows) and then the good group (97 rows);
% the 12 columns of interest are fields 13 to 24
fid = fopen('PeerJ-2023-PMC10652843-10.7717--peerj.16377-adhf-hrv-prognosis.csv', 'r');
fgetl(fid);
pub = nan(97, 24);
for g = 1:2
  n = 31; if g == 2, n = 97; end
  for i = 1:n
    f = strsplit(fgetl(fid), ',');
    for c = 1:12
      pub(i, (g-1)*12 + c) = str2double(f{12 + c});
    end
  end
end
fclose(fid);

% Table 1 columns (age, BMI, length of stay): stream start (0-based), mu, sd, decimals, field in the CSV;
% the poor group (n = 31) first, then the good group (n = 97)
U = [
 31,71.27,10.68,0,4;   % poor group, Age
 62,22.38,1.64,2,6;    % poor group, BMI
 93,14.12,2.59,0,12;   % poor group, Length of hospital stay
 527,67.65,9.84,0,4;   % good group, Age
 624,22.19,1.72,2,6;   % good group, BMI
 915,18.89,4.56,0,12;  % good group, Length of hospital stay
];
fid = fopen('PeerJ-2023-PMC10652843-10.7717--peerj.16377-adhf-hrv-prognosis.csv', 'r');
fgetl(fid);
pubU = nan(97, 6);
for g = 1:2
  n = 31; if g == 2, n = 97; end
  for i = 1:n
    f = strsplit(fgetl(fid), ',');
    for c = 1:3
      pubU(i, (g-1)*3 + c) = str2double(f{U((g-1)*3 + c, 5)});
    end
  end
end
fclose(fid);

ok = 0; total = 0; okU = 0; totalU = 0;
for b = 1:size(B, 1)
  n = 31; if b > 12, n = 97; end
  x = B(b, 2) + B(b, 3)*z(B(b, 1) + (1:n));
  r = floor(x*10^B(b, 4) + 0.5)/10^B(b, 4);        % round half up at the printed decimals
  good = abs(r - pub(1:n, b)) < 1e-9;
  ok = ok + sum(good);
  total = total + n;
end
for b = 1:size(U, 1)
  n = 31; if b > 3, n = 97; end
  x = U(b, 2) + U(b, 3)*z(U(b, 1) + (1:n));
  r = floor(x*10^U(b, 4) + 0.5)/10^U(b, 4);
  good = abs(sort(r) - sort(pubU(1:n, b))) < 1e-9;  % same set of values, different row order
  okU = okU + sum(good);
  totalU = totalU + n;
end
printf('\n%d of %d published cells reproduced at their printed precision (%d of %d in row order in 24 column blocks, %d of %d as a set in 6 column blocks).\n', ...
       ok + okU, total + totalU, ok, total, okU, totalU);
