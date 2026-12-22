"""Score the final model on the 22 DS2 test records.

    python evaluate.py path/to/mit-bih-arrhythmia-database-1.0.0

Prints two results: beats cut at the cardiologists' R peaks (as in training and the report),
and beats found by the app's automatic detector (the pipeline a user actually gets).
"""
import os
import sys

import numpy as np
import wfdb
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

from ecg_model import (AAMI_MAP, BEAT_SYMBOLS, CLASSES, bandpass, load_checkpoint, predict,
                       prepare_signal, rr_features, segment_beats)

DS2 = [100, 103, 105, 111, 113, 117, 121, 123, 200, 202, 210,
       212, 213, 214, 219, 221, 222, 228, 231, 232, 233, 234]
TOLERANCE = 54  # samples (150 ms at 360 Hz): how far a detected beat may be from the annotated one
HERE = os.path.dirname(os.path.abspath(__file__))


def report(title, y, p):
    cm = confusion_matrix(y, p, labels=range(len(CLASSES)))
    print(f"\n{title}\nmacro-F1 {f1_score(y, p, average='macro'):.3f}  accuracy {accuracy_score(y, p):.3f}")
    print("rows: cardiologist, columns: model", CLASSES)
    print(cm)
    for i, c in enumerate(CLASSES):
        print(f"{c}: sensitivity {cm[i, i] / cm[i].sum():.3f}  +P {cm[i, i] / max(1, cm[:, i].sum()):.3f}")


def main(data):
    model, _ = load_checkpoint(os.path.join(HERE, "ecg_outputs", "best_model.pt"), "cpu")
    y_ann, p_ann, y_det, p_det = [], [], [], []
    missed = 0
    for rec in DS2:
        r = wfdb.rdrecord(os.path.join(data, str(rec)))
        a = wfdb.rdann(os.path.join(data, str(rec)), "atr")
        raw = r.p_signal[:, r.sig_name.index("MLII")]
        is_beat = np.isin(a.symbol, list(BEAT_SYMBOLS))
        peaks = np.asarray(a.sample)[is_beat]
        labels = np.array([AAMI_MAP[s] for s in np.asarray(a.symbol)[is_beat]])
        rr = rr_features(peaks, r.fs)
        beats, keep = segment_beats(bandpass(raw, r.fs), peaks)
        keep_class = np.isin(labels[keep], CLASSES)
        y = np.array([CLASSES.index(c) for c in labels[keep][keep_class]])
        y_ann.append(y)
        p_ann.append(predict(model, beats[keep_class], rr[keep][keep_class], "cpu").argmax(1))

        _, found, beats, rr = prepare_signal(raw, r.fs)
        pred = predict(model, beats, rr, "cpu").argmax(1)
        true_peaks = peaks[keep][keep_class]
        nearest = np.abs(found[None] - true_peaks[:, None]).argmin(1)
        ok = np.abs(found[nearest] - true_peaks) <= TOLERANCE
        missed += int((~ok).sum())
        y_det.append(y[ok])
        p_det.append(pred[nearest[ok]])
    y_ann = np.concatenate(y_ann)
    report("Cardiologists' beat positions", y_ann, np.concatenate(p_ann))
    report("App's automatic beat detector", np.concatenate(y_det), np.concatenate(p_det))
    print(f"beats the detector missed: {missed} of {len(y_ann)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
