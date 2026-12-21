"""Shared code for the ECG arrhythmia project: preprocessing, beat segmentation,
RR-interval features and the PyTorch models.

Used by both the Colab notebook (training) and app.py (Streamlit demo), so the
app preprocesses ECG exactly like the training pipeline did.

Architecture of the residual network follows the idea of Kachuee et al. (2018),
"ECG Heartbeat Classification: A Deep Transferable Representation", re-implemented here.
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from scipy.signal import butter, filtfilt, resample_poly

FS = 360                      # MIT-BIH sampling rate (Hz)
PRE = int(0.25 * FS)          # 90 samples before the R peak
POST = int(0.45 * FS)         # 162 samples after the R peak
WIN = PRE + POST              # 252 samples per beat
CLASSES = ["N", "S", "V", "F"]  # AAMI classes used (Q is almost absent once paced records are removed)

# ANSI/AAMI EC57 mapping of MIT-BIH beat symbols
AAMI_MAP = {
    "N": "N", "L": "N", "R": "N", "e": "N", "j": "N",
    "A": "S", "a": "S", "J": "S", "S": "S",
    "V": "V", "E": "V",
    "F": "F",
    "/": "Q", "f": "Q", "Q": "Q",
}
BEAT_SYMBOLS = set(AAMI_MAP.keys())


# ----------------------------------------------------------------------------- preprocessing
def bandpass(sig, fs=FS, lo=0.5, hi=40.0, order=3):
    """0.5-40 Hz Butterworth band-pass (zero phase): removes baseline wander and mains noise."""
    b, a = butter(order, [lo / (fs / 2), hi / (fs / 2)], btype="band")
    return filtfilt(b, a, sig)


def to_360(sig, fs):
    """Resample any signal to 360 Hz so it matches the training data."""
    fs = int(round(fs))
    if fs == FS:
        return np.asarray(sig, dtype=np.float64)
    g = np.gcd(FS, fs)
    return resample_poly(sig, FS // g, fs // g)


def rr_features(rpeaks, fs=FS, local_n=10):
    """Four RR features per beat, normalised by the record's mean RR (per-patient normalisation):
    [previous RR, next RR, local mean RR of last `local_n` beats, previous RR / local mean RR]."""
    r = np.asarray(rpeaks, dtype=np.float64) / fs
    rr = np.diff(r)
    n = len(r)
    pre = np.empty(n); post = np.empty(n)
    pre[1:] = rr; pre[0] = rr[0] if len(rr) else 1.0
    post[:-1] = rr; post[-1] = rr[-1] if len(rr) else 1.0
    local = np.array([pre[max(0, i - local_n + 1): i + 1].mean() for i in range(n)])
    mean_rr = rr.mean() if len(rr) else 1.0
    feats = np.stack([pre / mean_rr, post / mean_rr, local / mean_rr, pre / local], axis=1)
    return feats.astype(np.float32)


def segment_beats(sig, rpeaks):
    """Cut a WIN-sample window around each R peak and z-score each beat.
    Returns (beats [n, WIN], keep_mask) - beats too close to the record edges are dropped."""
    rpeaks = np.asarray(rpeaks)
    keep = (rpeaks - PRE >= 0) & (rpeaks + POST <= len(sig))
    idx = rpeaks[keep]
    beats = np.stack([sig[p - PRE: p + POST] for p in idx]) if len(idx) else np.zeros((0, WIN))
    mu = beats.mean(axis=1, keepdims=True)
    sd = beats.std(axis=1, keepdims=True) + 1e-6
    return ((beats - mu) / sd).astype(np.float32), keep


def detect_rpeaks(sig, fs=FS):
    """R-peak detector for the app (no cardiologist annotations there).
    Uses wfdb's XQRS detector, then snaps each detection to the nearest local maximum."""
    import wfdb.processing as wp
    xq = wp.XQRS(sig=sig, fs=fs)
    xq.detect(verbose=False)
    peaks = np.asarray(xq.qrs_inds, dtype=int)
    if len(peaks) == 0:
        return peaks
    # polarity-agnostic correction within +-50 ms
    radius = int(0.05 * fs)
    out = []
    for p in peaks:
        lo, hi = max(0, p - radius), min(len(sig), p + radius)
        seg = sig[lo:hi]
        out.append(lo + int(np.argmax(np.abs(seg - np.median(seg)))))
    return np.unique(np.asarray(out, dtype=int))


def prepare_signal(raw, fs):
    """Full app-side preprocessing: resample -> filter -> detect R peaks -> beats + RR features."""
    sig = bandpass(to_360(raw, fs))
    rpeaks = detect_rpeaks(sig)
    if len(rpeaks) < 3:
        return sig, rpeaks, np.zeros((0, WIN), np.float32), np.zeros((0, 4), np.float32)
    rr = rr_features(rpeaks)
    beats, keep = segment_beats(sig, rpeaks)
    return sig, rpeaks[keep], beats, rr[keep]


# ----------------------------------------------------------------------------- models
class PlainCNN(nn.Module):
    """Baseline B0: three Conv-BN-ReLU-MaxPool blocks + dense head. Waveform only."""
    def __init__(self, n_classes=4, use_rr=False, ch=32):
        super().__init__()
        self.use_rr = use_rr
        layers, c_in = [], 1
        for c_out in (ch, ch * 2, ch * 2):
            layers += [nn.Conv1d(c_in, c_out, 7, padding=3), nn.BatchNorm1d(c_out), nn.ReLU(),
                       nn.MaxPool1d(2)]
            c_in = c_out
        self.features = nn.Sequential(*layers)
        self.rr = nn.Sequential(nn.Linear(4, 16), nn.ReLU()) if use_rr else None
        self.head = nn.Sequential(nn.Linear(c_in + (16 if use_rr else 0), 32), nn.ReLU(),
                                  nn.Dropout(0.3), nn.Linear(32, n_classes))

    def forward(self, x, rr=None):
        h = self.features(x.unsqueeze(1)).mean(dim=2)   # global average pooling
        if self.use_rr:
            h = torch.cat([h, self.rr(rr)], dim=1)
        return self.head(h)


class ResBlock(nn.Module):
    def __init__(self, ch, k=5):
        super().__init__()
        self.c1 = nn.Conv1d(ch, ch, k, padding=k // 2); self.b1 = nn.BatchNorm1d(ch)
        self.c2 = nn.Conv1d(ch, ch, k, padding=k // 2); self.b2 = nn.BatchNorm1d(ch)
        self.pool = nn.MaxPool1d(5, stride=2, padding=2)

    def forward(self, x):
        h = F.relu(self.b1(self.c1(x)))
        h = self.b2(self.c2(h))
        return self.pool(F.relu(h + x))                 # skip connection


class ResNet1D(nn.Module):
    """Main model: Conv1d stem + 4 residual blocks (+ optional RR-feature branch)."""
    def __init__(self, n_classes=4, use_rr=True, ch=32, n_blocks=4):
        super().__init__()
        self.use_rr = use_rr
        self.stem = nn.Sequential(nn.Conv1d(1, ch, 5, padding=2), nn.BatchNorm1d(ch), nn.ReLU())
        self.blocks = nn.Sequential(*[ResBlock(ch) for _ in range(n_blocks)])
        self.rr = nn.Sequential(nn.Linear(4, 16), nn.ReLU()) if use_rr else None
        self.head = nn.Sequential(nn.Linear(ch + (16 if use_rr else 0), 32), nn.ReLU(),
                                  nn.Dropout(0.3), nn.Linear(32, n_classes))

    def forward(self, x, rr=None):
        h = self.blocks(self.stem(x.unsqueeze(1))).mean(dim=2)
        if self.use_rr:
            h = torch.cat([h, self.rr(rr)], dim=1)
        return self.head(h)


def build_model(arch, use_rr, n_classes=4):
    return {"cnn": PlainCNN, "resnet": ResNet1D}[arch](n_classes=n_classes, use_rr=use_rr)


def load_checkpoint(path, device="cpu"):
    ck = torch.load(path, map_location=device, weights_only=False)
    m = build_model(ck["arch"], ck["use_rr"], len(ck["classes"]))
    m.load_state_dict(ck["state_dict"])
    m.eval().to(device)
    return m, ck


@torch.no_grad()
def predict(model, beats, rr, device="cpu", batch=1024):
    """Softmax probabilities [n, n_classes]."""
    out = []
    for i in range(0, len(beats), batch):
        xb = torch.as_tensor(beats[i:i + batch], device=device)
        rb = torch.as_tensor(rr[i:i + batch], device=device)
        out.append(F.softmax(model(xb, rb), dim=1).cpu().numpy())
    return np.concatenate(out) if out else np.zeros((0, 4), np.float32)
