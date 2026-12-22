"""Convert MIT-BIH records (.dat + .hea + .atr) to CSV files the ECG app can read.

    pip install wfdb pandas
    python make_csv.py 103                          # files are in the current folder
    python make_csv.py 103 200 --dir path/to/files  # several records, another folder
    python make_csv.py 103 --minutes 10             # longer excerpt (0 = whole record)

Writes rec<record>_360Hz_ecg.csv to the current folder: one column "ecg", lead MLII, in mV.
"""
import argparse
import os
from collections import Counter

import pandas as pd
import wfdb

# MIT-BIH beat symbols grouped into the AAMI classes, as in ecg_model.py
AAMI = {**dict.fromkeys("NLRej", "N"), **dict.fromkeys("AaJS", "S"), **dict.fromkeys("VE", "V"),
        "F": "F", **dict.fromkeys("/fQ", "Q")}


def convert(record, folder, minutes):
    path = os.path.join(folder, record)
    missing = [record + ext for ext in (".dat", ".hea", ".atr") if not os.path.exists(path + ext)]
    if missing:
        raise SystemExit(f"Not found in '{folder}': {', '.join(missing)}")
    header = wfdb.rdheader(path)
    if "MLII" not in header.sig_name:
        raise SystemExit(f"Record {record} has no MLII lead, which the model needs (leads: {header.sig_name}).")
    end = min(header.sig_len, int(minutes * 60 * header.fs)) if minutes > 0 else header.sig_len

    signal = wfdb.rdrecord(path, sampto=end, channel_names=["MLII"]).p_signal[:, 0]
    out = f"rec{record}_{header.fs:g}Hz_ecg.csv"
    pd.DataFrame({"ecg": signal.round(4)}).to_csv(out, index=False)

    symbols = wfdb.rdann(path, "atr", sampto=end).symbol
    beats = Counter(AAMI[s] for s in symbols if s in AAMI)
    print(f"{out}: {end / header.fs / 60:.1f} min, {header.fs:g} Hz, reference beats {dict(beats)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Convert MIT-BIH records to CSV for the ECG app.")
    ap.add_argument("records", nargs="+", help="record numbers, e.g. 103 200")
    ap.add_argument("--dir", default=".", help="folder with the .dat, .hea and .atr files")
    ap.add_argument("--minutes", type=float, default=3, help="length from the start (default 3, 0 = all)")
    args = ap.parse_args()
    for rec in args.records:
        convert(rec, args.dir, args.minutes)
