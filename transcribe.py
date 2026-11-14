"""Transcribe the two data sheets of the paper's supplementary file into the repo CSV.

Reads sources/peerj-11-16377-s001.xlsx (the paper's "Supplemental Information 1 Raw Data", an open
access file from PeerJ / PMC; not committed) and writes one CSV with the paper's own column names.
`group` is the sheet name and `sheet_row` the row in that sheet (row 1 is the header).
Needs openpyxl. The CSV is committed, so replay.py and checks.py do not need this script.
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
NAME = "PeerJ-2023-PMC10652843-10.7717--peerj.16377-adhf-hrv-prognosis"
SHEETS = ["the poor prognosis group", "the good prognosis group"]

wb = openpyxl.load_workbook(HERE / "sources" / "peerj-11-16377-s001.xlsx", data_only=True)
header = None
out = []
for sn in SHEETS:
    rows = list(wb[sn].iter_rows(values_only=True))
    if header is None:
        header = list(rows[0])
    assert list(rows[0]) == header, sn
    for i, r in enumerate(rows[1:], start=2):
        out.append([sn, i] + ["" if v is None else v for v in r])
with open(HERE / f"{NAME}.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["group", "sheet_row"] + header)
    w.writerows(out)
print(f"{len(out)} patient rows; sheets without data in the workbook: "
      f"{[s for s in wb.sheetnames if s not in SHEETS]}")
