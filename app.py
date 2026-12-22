"""ECG beat screening assistant (Streamlit).

Run (from this folder):  streamlit run app.py
Needs ecg_model.py and ecg_outputs/best_model.pt next to this file
(ecg_outputs/samples/ holds example records exported by the notebook).
Earlier interfaces are kept as app_old.py and app_v2.py; the model, preprocessing
and predictions are exactly the same in all three.

Decision support for ECG triage, not a diagnosis: every flagged beat must be reviewed by a clinician.
"""
import glob
import html
import io
import json
import os

import numpy as np
import pandas as pd
import streamlit as st
import torch

from ecg_model import CLASSES, FS, load_checkpoint, predict, prepare_signal

try:
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    HAS_PLOTLY = True
except ImportError:          # falls back to static matplotlib charts
    import matplotlib.pyplot as plt
    HAS_PLOTLY = False

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("ECG_OUT") or next(
    (d for d in [os.path.join(HERE, "ecg_outputs"), HERE, "ecg_outputs"] if os.path.exists(os.path.join(d, "best_model.pt"))),
    "ecg_outputs")
MODEL_PATH = os.path.join(OUT_DIR, "best_model.pt")

INK, MUTED, LINE, ACCENT = "#111827", "#6b7280", "#e7e9ee", "#5b6cf0"
COLORS = {"N": "#9ca3af", "S": "#5b6cf0", "V": "#e5484d", "F": "#f59e0b"}
FULL = {"N": "Normal / bundle branch", "S": "Supraventricular ectopic",
        "V": "Ventricular ectopic", "F": "Fusion"}
PLAIN = {"N": "normal-looking beat",
         "S": "early beat starting above the ventricles (e.g. atrial ectopic)",
         "V": "early beat starting in the ventricles (PVC-like)",
         "F": "fusion of a normal and a ventricular beat"}
SENSITIVITY = {"Fewer alarms": 0.3, "Balanced": 0.5, "Catch more": 0.7}  # P(N) threshold

st.set_page_config(page_title="ECG screening assistant", page_icon="🫀", layout="wide",
                   initial_sidebar_state="collapsed")

# ------------------------------------------------------------------ style
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="st-"], .stMarkdown, button, input, textarea {{font-family: 'Inter', system-ui, sans-serif;}}
[data-testid="stIconMaterial"], [data-testid="stExpanderIcon"] {{font-family: 'Material Symbols Rounded' !important;}}
.stApp {{background: #f3f4f7;}}
header[data-testid="stHeader"] {{background: transparent; height: 0;}}
[data-testid="stSidebar"], [data-testid="collapsedControl"] {{display: none;}}
.block-container {{padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1380px;}}
h1, h2, h3, h4 {{color: {INK}; letter-spacing: -0.01em;}}

/* panels: keyed containers */
[class*="st-key-panel"] {{background: #fff; border: 1px solid {LINE}; border-radius: 18px; padding: 18px 20px;}}
.st-key-panel_input {{padding: 14px 18px;}}
.st-key-clear button p {{white-space: nowrap;}}

/* top bar */
.topbar {{display: flex; align-items: center; justify-content: space-between; margin: 0 0 14px 0;}}
.brand {{display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 1.15rem; color: {INK};}}
.logo {{width: 34px; height: 34px; border-radius: 10px; background: {ACCENT}; display: grid; place-items: center;}}
.chip {{display: inline-flex; align-items: center; gap: 6px; border: 1px solid {LINE}; background: #fff;
        border-radius: 999px; padding: 5px 12px; font-size: .78rem; color: {MUTED};}}
.dot {{width: 7px; height: 7px; border-radius: 50%; display: inline-block;}}

/* small labels and tags */
.tag {{display: inline-block; border-radius: 7px; padding: 3px 9px; font-size: .74rem; font-weight: 600; margin-right: 6px;}}
.tag.red {{background: #e5484d; color: #fff;}}
.tag.amber {{background: #f59e0b; color: #fff;}}
.tag.green {{background: #16a34a; color: #fff;}}
.tag.blue {{background: {ACCENT}; color: #fff;}}
.tag.grey {{background: #eef0f3; color: #374151;}}

/* summary panel */
.verdict {{font-size: 1.02rem; font-weight: 600; color: {INK}; margin: 10px 0 6px 0; line-height: 1.35;}}
.reasons {{margin: 0 0 4px 0; padding-left: 18px; color: #374151; font-size: .86rem;}}
.reasons li {{margin-bottom: 4px; font-size: .86rem !important; line-height: 1.45;}}
.stat {{display: flex; justify-content: space-between; padding: 9px 0; border-top: 1px solid {LINE};
        font-size: .88rem; color: {MUTED};}}
.stat b {{color: {INK}; font-weight: 600;}}
.classrow {{display: flex; align-items: center; justify-content: space-between; padding: 6px 0 0 0; font-size: .84rem; color: #374151;}}
.bar {{height: 5px; border-radius: 3px; background: #eef0f3; margin-top: 5px; overflow: hidden;}}
.bar > div {{height: 100%; border-radius: 3px;}}
.note {{font-size: .76rem; color: {MUTED}; line-height: 1.45;}}

/* recording header, styled like a journey */
.journey {{display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: 22px; margin: 10px 0 4px 0;}}
.big {{font-size: 2.0rem; font-weight: 600; color: {INK}; line-height: 1;}}
.sub {{font-size: .8rem; color: {MUTED}; margin-top: 4px;}}
.track {{position: relative; height: 54px;}}
.track .line {{position: absolute; left: 0; right: 0; top: 18px; border-top: 2px dotted #c9cdd6;}}
.track .win {{position: absolute; top: 9px; height: 20px; background: rgba(91,108,240,.12); border-radius: 6px;
              border: 1px solid rgba(91,108,240,.35);}}
.track .ev {{position: absolute; top: 13px; width: 10px; height: 10px; border-radius: 50%; transform: translateX(-5px);
             border: 2px solid #fff; box-shadow: 0 0 0 1px rgba(0,0,0,.06);}}
.track .end {{position: absolute; top: 12px; width: 12px; height: 12px; border-radius: 50%; background: {ACCENT};}}
.track .tick {{position: absolute; top: 32px; font-size: .7rem; color: {MUTED}; transform: translateX(-50%);}}
.section-title {{font-size: 1.05rem; font-weight: 600; color: {INK}; margin: 0;}}
.disclaimer {{display: flex; gap: 10px; align-items: flex-start; font-size: .8rem; color: #4b5563;
              background: #fff; border: 1px solid {LINE}; border-radius: 12px; padding: 10px 14px; margin-bottom: 14px;}}
</style>
""", unsafe_allow_html=True)

LOGO = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M3 12h4l2-5 4 10 2-5h6"/></svg>')
INFO = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#6b7280" stroke-width="2" '
        'style="flex:none;margin-top:1px"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>')


def tag(text, kind="grey"):
    return f'<span class="tag {kind}">{html.escape(str(text))}</span>'


def mmss(s):
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


@st.cache_resource
def get_model():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model, ck = load_checkpoint(MODEL_PATH, dev)
    return model, ck, dev


@st.cache_data
def load_results():
    p = os.path.join(OUT_DIR, "results.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return None


@st.cache_data
def sample_info(path):
    """Friendly label for an example record, from its cardiologist annotations."""
    rec = os.path.basename(path).split("_")[0].replace("rec", "")
    ann = path.replace("_ecg.csv", "_ann.csv")
    if os.path.exists(ann):
        vc = pd.read_csv(ann)["aami"].value_counts()
        parts = [f"{int(vc[c])} {c}" for c in CLASSES if c != "N" and vc.get(c, 0) > 0]
        return f"Record {rec}  ·  ref: {', '.join(parts) if parts else 'all N'}"
    return f"Record {rec}"


@st.cache_data(show_spinner=False)
def analyse(raw, fs, use_rr):
    """Same pipeline as before: resample, filter, detect beats, classify."""
    sig, rpk, beats, rr = prepare_signal(raw, fs)
    if len(beats) == 0:
        return sig, rpk, beats, None
    model, _, device = get_model()
    prob = predict(model, beats, rr if use_rr else np.zeros_like(rr), device)
    return sig, rpk, beats, prob


def longest_run(labels, c):
    best = cur = 0
    for x in labels:
        cur = cur + 1 if x == c else 0
        best = max(best, cur)
    return best


if not os.path.exists(MODEL_PATH):
    st.error(f"Model file not found at {MODEL_PATH}. Run the notebook first, or set ECG_OUT.")
    st.stop()
model, ck, device = get_model()
classes = ck["classes"]

# ------------------------------------------------------------------ top bar
st.markdown(f"""
<div class="topbar">
  <div class="brand"><div class="logo">{LOGO}</div>ECG screening assistant</div>
  <div><span class="chip"><span class="dot" style="background:#16a34a"></span>Model {html.escape(str(ck['name']))}
  · val macro-F1 {ck.get('val_macro_f1', float('nan')):.2f} · {device.upper()}</span></div>
</div>
<div class="disclaimer">{INFO}<div><b>Decision support, not a diagnosis.</b> Every flagged beat needs clinician review,
and a clean result does not rule out arrhythmia. Trained on MIT-BIH (47 patients, lead MLII); it
<b>misses most supraventricular (S) and fusion (F) beats</b>.</div></div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ input bar
samples = sorted(glob.glob(os.path.join(OUT_DIR, "samples", "*_ecg.csv")))
raw, fs, ref, rec_key, rec_name = None, FS, None, None, ""


def clear_all():
    """Back to the empty start page. New widget keys are needed to empty the inputs, the file uploader included."""
    run = st.session_state.get("input_run", 0) + 1
    st.session_state.clear()
    st.session_state["input_run"] = run


run = st.session_state.get("input_run", 0)
with st.container(key="panel_input"):
    c_src, c_rec, c_lvl, c_clr = st.columns([1.05, 2.2, 1.7, 0.6], vertical_alignment="bottom")
    # drawn before the file is read, so it is there even when the file gives an error
    c_clr.button("Clear", key="clear", on_click=clear_all, width="stretch",
                 help="Remove the current recording and results, and start over with a new one.")
    src = c_src.segmented_control("Source", ["Example", "Upload CSV"], default="Example",
                                  key=f"src_{run}") or "Example"
    if src == "Example":
        if not samples:
            c_rec.info("No examples found in ecg_outputs/samples.")
        else:
            names = {sample_info(p): p for p in samples}
            choice = c_rec.selectbox("Record (unseen test patients, 3 min each)", list(names), index=None,
                                     placeholder="Choose a record", key=f"record_{run}")
            if choice is not None:
                pick = names[choice]
                raw = pd.read_csv(pick)["ecg"].to_numpy(float)
                ann_path = pick.replace("_ecg.csv", "_ann.csv")
                if os.path.exists(ann_path):
                    ref = pd.read_csv(ann_path)
                rec_key = pick
                rec_name = "Record " + os.path.basename(pick).split("_")[0].replace("rec", "")
    else:
        with c_rec:
            u1, u2, u3 = st.columns([2.2, 1, 1], vertical_alignment="bottom")
            up = u1.file_uploader("CSV with one ECG column (lead II, mV)", type=["csv", "txt"],
                                  key=f"file_{run}")
            fs = u2.number_input("Sampling rate (Hz)", 50, 2000, FS, key=f"fs_{run}",
                                 help="Samples per second of your recording. It is resampled to 360 Hz.")
            col = u3.text_input("Column", "", placeholder="first column", key=f"col_{run}")
        if up is not None:
            df = pd.read_csv(io.BytesIO(up.getvalue()))
            if col and col not in df.columns:
                st.error(f"Column '{col}' not found. Columns: {', '.join(map(str, df.columns))}")
                st.stop()
            raw = (df[col] if col else df.iloc[:, 0]).to_numpy(float)
            rec_key = f"{up.name}-{fs}-{col}"
            rec_name = up.name
    mode = c_lvl.segmented_control("Alert level", list(SENSITIVITY), default="Balanced", key=f"mode_{run}",
                                   help="Catch more = more beats flagged (higher sensitivity, more false alarms). "
                                        "Fewer alarms = only clear-cut beats flagged.") or "Balanced"

if raw is None:
    with st.container(key="panel_empty"):
        st.markdown('<div class="section-title">No recording selected yet</div>'
                    '<div class="sub" style="font-size:.9rem;margin:8px 0 14px">Choose an example record or upload a CSV '
                    'above to start. The analysis will appear here.</div>', unsafe_allow_html=True)
    st.stop()
if len(raw) < 5 * fs:
    st.error("Please provide at least 5 seconds of ECG.")
    st.stop()
if not np.isfinite(raw).all():
    st.error("The ECG column contains empty or non-numeric values. Please clean the file and try again.")
    st.stop()

thr_key = f"thr_{mode}"
thr = float(st.session_state.get(thr_key, SENSITIVITY[mode]))

# ------------------------------------------------------------------ inference (unchanged logic)
with st.spinner("Filtering, detecting beats and classifying..."):
    sig, rpk, beats, prob = analyse(raw, int(fs), bool(ck["use_rr"]))
if prob is None:
    st.error("No heartbeats detected. Check the sampling rate and the lead.")
    st.stop()
pred = np.array(classes)[prob.argmax(1)]
abnormal_p = 1 - prob[:, classes.index("N")]
flag = prob[:, classes.index("N")] < thr
# when flagged by threshold, show the most likely abnormal class
abn_idx = [i for i, c in enumerate(classes) if c != "N"]
label = np.where(flag, np.array(classes)[np.array(abn_idx)[prob[:, abn_idx].argmax(1)]], "N")

t = rpk / FS
res = pd.DataFrame({"time_s": t.round(2), "predicted": label,
                    "confidence": prob.max(1).round(3), "P_abnormal": abnormal_p.round(3),
                    "prev_RR_s": (np.r_[np.nan, np.diff(rpk)] / FS).round(3)})
for i, c in enumerate(classes):
    res[f"P_{c}"] = prob[:, i].round(3)

dur = len(sig) / FS
hr = 60 * len(rpk) / dur
counts = res["predicted"].value_counts().reindex(classes, fill_value=0)
n_flag = int(flag.sum())
pct_flag = 100 * flag.mean()
v_run = longest_run(label, "V")

# ------------------------------------------------------------------ triage
reasons = []
if v_run >= 3:
    level = "red"
    reasons.append(f"Run of <b>{v_run} ventricular beats</b> in a row.")
if pct_flag >= 10:
    level = "red"
    reasons.append(f"<b>{pct_flag:.0f}%</b> of beats look abnormal (10% or more).")
if not reasons:
    level = "amber" if n_flag > 0 else "green"
for c in classes:
    if c != "N" and counts[c] > 0:
        reasons.append(f"{counts[c]} beat{'s' if counts[c] != 1 else ''} look like {FULL[c].lower()} "
                       f"({PLAIN[c]}).")
if hr < 50 or hr > 100:
    level = "amber" if level == "green" else level
    reasons.append(f"Mean heart rate <b>{hr:.0f} bpm</b> is outside 50 to 100.")
verdict = {"green": "No abnormal beats flagged. Routine review.",
           "amber": "Some beats flagged. Please review them.",
           "red": "Many or repeated abnormal beats. Prioritise clinician review."}[level]
level_tag = {"green": tag("Routine", "green"), "amber": tag("Review", "amber"), "red": tag("Priority", "red")}[level]
if not reasons:
    reasons.append("All beats look normal to the model. It still misses most S and F beats, "
                   "so check the strip if symptoms suggest an arrhythmia.")

# ------------------------------------------------------------------ layout
tab_main, tab_all, tab_about = st.tabs(["Analysis", "All beats", "About the model"])

with tab_main:
    left, right = st.columns([1, 3], gap="medium")

    # ---------------- summary panel (left)
    with left, st.container(key="panel_summary"):
        st.markdown(f'<div class="section-title">Summary</div><div class="verdict">{level_tag}<br>{verdict}</div>'
                    f'<ul class="reasons">{"".join(f"<li>{r}</li>" for r in reasons)}</ul>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="stat">Duration<b>{mmss(dur)} min</b></div>'
            f'<div class="stat">Beats analysed<b>{len(rpk)}</b></div>'
            f'<div class="stat">Mean heart rate<b>{hr:.0f} bpm</b></div>'
            f'<div class="stat">Flagged for review<b>{n_flag} ({pct_flag:.1f}%)</b></div>',
            unsafe_allow_html=True)
        rows = '<div class="stat" style="padding-bottom:0">Beats per class<b></b></div>'
        for c in classes:
            share = counts[c] / max(1, len(res))
            rows += (f'<div class="classrow"><span><span class="dot" style="background:{COLORS[c]};margin-right:8px">'
                     f'</span>{c} · {FULL[c]}</span><b style="color:{INK}">{counts[c]}</b></div>'
                     f'<div class="bar"><div style="width:{100 * share:.1f}%;background:{COLORS[c]}"></div></div>')
        st.markdown(rows, unsafe_allow_html=True)
        st.write("")
        with st.expander("Exact threshold"):
            st.slider("Flag a beat when P(normal) is below", 0.05, 0.95, SENSITIVITY[mode], 0.05, key=thr_key,
                      help="Lower = fewer alarms (higher precision); higher = catch more beats (higher sensitivity).")
        st.markdown(f'<div class="note">Alert level <b>{mode}</b>: a beat is flagged when the model gives it '
                    f'less than a {thr:.0%} chance of being normal.</div>', unsafe_allow_html=True)

    # ---------------- recording panel (right)
    with right:
        if st.session_state.get("rec_key") != rec_key:          # new record: reset the view
            st.session_state["rec_key"] = rec_key
            st.session_state["start"] = 0.0
        win = int(st.session_state.get("win") or 10)
        max_start = float(max(0.0, np.floor((dur - win) * 2) / 2))
        if st.session_state.get("start", 0.0) > max_start:
            st.session_state["start"] = max_start
        start = float(st.session_state.get("start", 0.0))

        with st.container(key="panel_strip"):
            head_l, head_r = st.columns([3, 1], vertical_alignment="center")
            chips = level_tag + tag(f"{n_flag} flagged", "blue" if n_flag else "grey")
            if ref is not None:
                chips += tag("Reference labels available")
            head_l.markdown(chips, unsafe_allow_html=True)
            head_r.markdown(f'<div style="text-align:right;font-size:.85rem;color:{MUTED}">Duration '
                            f'<b style="color:{INK}">{mmss(dur)}</b></div>', unsafe_allow_html=True)

            # journey-style overview: where in the recording the flagged beats are
            evs = "".join(
                f'<div class="ev" title="{c} at {tt:.1f}s" style="left:{100 * tt / dur:.2f}%;background:{COLORS[c]}"></div>'
                for tt, c in zip(t[flag], label[flag]))
            ticks = "".join(f'<div class="tick" style="left:{100 * s / dur:.2f}%">{mmss(s)}</div>'
                            for s in np.linspace(0, dur, 7)[1:-1])
            st.markdown(f"""
<div class="journey">
  <div><div class="big">0:00</div><div class="sub">{html.escape(rec_name)}</div></div>
  <div class="track"><div class="line"></div>
    <div class="win" style="left:{100 * start / dur:.2f}%;width:{100 * min(win, dur) / dur:.2f}%"></div>
    <div class="end" style="left:-6px"></div><div class="end" style="right:-6px"></div>{evs}{ticks}</div>
  <div style="text-align:right"><div class="big">{mmss(dur)}</div><div class="sub">{len(rpk)} beats · {hr:.0f} bpm</div></div>
</div>""", unsafe_allow_html=True)

            n1, n2, n3 = st.columns([1.4, 1.3, 1.3], vertical_alignment="bottom")
            n1.segmented_control("Window", [5, 10, 20, 30, 60], default=10, key="win",
                                 format_func=lambda s: f"{s}s")
            flagged_times = res.loc[flag, "time_s"].tolist()

            def _jump():
                k = st.session_state.get("jump")
                if k is not None and k != "—":
                    st.session_state["start"] = float(min(max_start, max(0.0, np.floor((k - win / 2) * 2) / 2)))

            n2.selectbox("Jump to flagged beat", ["—"] + flagged_times, key="jump", on_change=_jump,
                         format_func=lambda x: x if x == "—" else
                         f"{x:.2f} s · {res.loc[res.time_s == x, 'predicted'].iloc[0]}")
            show_ref = n3.toggle("Cardiologist labels", value=ref is not None, disabled=ref is None,
                                 help="MIT-BIH reference annotations (example records only), for comparison.")
            start = st.slider("Position (seconds)", 0.0, max(max_start, 0.5), step=0.5, key="start",
                              label_visibility="collapsed")
            a, b = int(start * FS), min(len(sig), int((start + win) * FS))
            sel = (rpk >= a) & (rpk < b)
            xs = np.arange(a, b) / FS

            if HAS_PLOTLY:
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=xs, y=sig[a:b], mode="lines", line=dict(color=INK, width=1.3),
                                         name="ECG", hoverinfo="skip", showlegend=False))
                for tt in rpk[sel & flag] / FS:
                    fig.add_vrect(x0=tt - 0.2, x1=tt + 0.3, fillcolor="#e5484d", opacity=0.06, line_width=0)
                for c in classes:
                    m = sel & (label == c)
                    if m.any():
                        fig.add_trace(go.Scatter(
                            x=rpk[m] / FS, y=sig[rpk[m]], mode="markers", name=f"{c} · {FULL[c]}",
                            marker=dict(color=COLORS[c], size=6 if c == "N" else 12,
                                        symbol="circle" if c == "N" else "diamond",
                                        line=dict(color="white", width=1.5)),
                            customdata=np.c_[abnormal_p[m], prob.max(1)[m]],
                            hovertemplate=f"<b>{c}</b> at %{{x:.2f}} s<br>P(abnormal) %{{customdata[0]:.2f}}"
                                          f"<br>confidence %{{customdata[1]:.2f}}<extra></extra>"))
                if show_ref and ref is not None:
                    rm = (ref["sample"] >= a) & (ref["sample"] < b) & (ref["aami"] != "N")
                    for _, r in ref[rm].iterrows():
                        fig.add_annotation(x=r["sample"] / FS, y=sig[min(int(r["sample"]), len(sig) - 1)],
                                           text=f"ref {r['aami']}", showarrow=True, arrowhead=0, ay=-26,
                                           font=dict(color="#7c3aed", size=10), arrowcolor="#c4b5fd")
                fig.update_layout(height=330, margin=dict(l=0, r=0, t=8, b=0), plot_bgcolor="#fff",
                                  paper_bgcolor="rgba(0,0,0,0)", hovermode="closest",
                                  font=dict(family="Inter, sans-serif", color=MUTED, size=11),
                                  legend=dict(orientation="h", y=1.1, x=0, font=dict(size=11)),
                                  xaxis_title=None, yaxis_title="mV")
                fig.update_xaxes(dtick=1.0 if win <= 20 else 5.0, gridcolor="#eceef2", zeroline=False,
                                 ticksuffix="s", minor=dict(dtick=0.2 if win <= 20 else 1.0, showgrid=True,
                                                            gridcolor="#f6f7f9"))
                fig.update_yaxes(dtick=0.5, gridcolor="#eceef2", zeroline=False)
                st.plotly_chart(fig, width="stretch", config={"displaylogo": False})
            else:
                fig, ax = plt.subplots(figsize=(14, 3.4))
                ax.plot(xs, sig[a:b], lw=0.8, color=INK)
                for c in classes:
                    m = sel & (label == c)
                    if m.any():
                        ax.scatter(rpk[m] / FS, sig[rpk[m]], s=40 if c != "N" else 10, color=COLORS[c], label=c, zorder=3)
                if show_ref and ref is not None:
                    rm = (ref["sample"] >= a) & (ref["sample"] < b) & (ref["aami"] != "N")
                    for _, r in ref[rm].iterrows():
                        ax.annotate(r["aami"], (r["sample"] / FS, sig[min(int(r["sample"]), len(sig) - 1)]),
                                    xytext=(0, 12), textcoords="offset points", ha="center", fontsize=8, color="purple")
                ax.grid(color="#eceef2"); ax.set_xlabel("time (s)"); ax.set_ylabel("filtered ECG")
                ax.legend(loc="upper right", ncol=4, fontsize=8)
                st.pyplot(fig)
            st.markdown('<div class="note">The dotted track is the whole recording: each dot is a flagged beat and '
                        'the blue box is the part shown below it. Diamonds mark abnormal beats. Hover for '
                        'probabilities, drag to zoom, double-click to reset.'
                        + (" Purple 'ref' labels are the cardiologists' annotations." if show_ref and ref is not None else "")
                        + '</div>', unsafe_allow_html=True)

        st.write("")
        # ---------------- flagged beats panel
        with st.container(key="panel_flagged"):
            st.markdown(f'<div class="section-title">Flagged beats <span style="color:{MUTED};font-weight:400">'
                        f'· {n_flag}</span></div>', unsafe_allow_html=True)
            if n_flag == 0:
                st.markdown('<div class="note" style="padding:8px 0">No beats were flagged at this alert level. '
                            'Choose "Catch more" to see borderline beats.</div>', unsafe_allow_html=True)
            else:
                flagged = res[flag].sort_values("P_abnormal", ascending=False)
                fl, fr = st.columns([3, 2], gap="medium")
                with fl:
                    st.markdown('<div class="note">Most suspicious first. Select a row to inspect the beat.</div>',
                                unsafe_allow_html=True)
                    ev = st.dataframe(
                        flagged[["time_s", "predicted", "P_abnormal", "confidence", "prev_RR_s"]],
                        hide_index=True, height=340, width="stretch",
                        on_select="rerun", selection_mode="single-row",
                        column_config={
                            "time_s": st.column_config.NumberColumn("Time (s)", format="%.2f"),
                            "predicted": st.column_config.TextColumn("Looks like"),
                            "P_abnormal": st.column_config.ProgressColumn("P(abnormal)", min_value=0.0,
                                                                          max_value=1.0, format="%.2f"),
                            "confidence": st.column_config.ProgressColumn("Confidence", min_value=0.0,
                                                                          max_value=1.0, format="%.2f"),
                            "prev_RR_s": st.column_config.NumberColumn("RR gap (s)", format="%.2f"),
                        })
                rows = ev.selection.rows if ev is not None and hasattr(ev, "selection") else []
                j = int(flagged.index[rows[0]] if rows else flagged.index[0])
                with fr:
                    c = label[j]
                    st.markdown(f'<div style="display:flex;justify-content:space-between;align-items:center">'
                                f'<b style="color:{INK}">Beat at {res.time_s[j]:.2f} s</b>'
                                f'<span class="tag" style="background:{COLORS[c]};color:#fff">{c} · {FULL[c]}</span></div>'
                                f'<div class="note" style="margin-top:4px">Looks like: {PLAIN[c]}. '
                                f'Model confidence {prob.max(1)[j]:.0%}.</div>', unsafe_allow_html=True)
                    if HAS_PLOTLY:
                        f2 = make_subplots(rows=1, cols=2, column_widths=[0.62, 0.38],
                                           subplot_titles=("Beat shape", "Probability"))
                        f2.add_trace(go.Scatter(y=beats[j], mode="lines", line=dict(color=COLORS[c], width=2),
                                                hoverinfo="skip"), 1, 1)
                        f2.add_vline(x=90, line_dash="dot", line_color="#9ca3af", row=1, col=1)
                        f2.add_trace(go.Bar(x=classes, y=prob[j], marker_color=[COLORS[k] for k in classes],
                                            text=[f"{p:.0%}" for p in prob[j]], textposition="outside"), 1, 2)
                        f2.update_xaxes(gridcolor="#eceef2"); f2.update_yaxes(gridcolor="#eceef2")
                        f2.update_yaxes(range=[0, 1.18], row=1, col=2, showticklabels=False)
                        f2.update_xaxes(showticklabels=False, row=1, col=1)
                        f2.update_layout(height=290, showlegend=False, margin=dict(l=0, r=0, t=30, b=0),
                                         plot_bgcolor="#fff", font=dict(family="Inter, sans-serif", color=MUTED, size=11))
                        f2.update_annotations(font=dict(size=12, color=INK))
                        st.plotly_chart(f2, width="stretch", config={"displaylogo": False})
                    else:
                        fig2, ax2 = plt.subplots(1, 2, figsize=(8, 2.8))
                        ax2[0].plot(beats[j], color=COLORS[c]); ax2[0].axvline(90, ls="--", color="grey", lw=0.6)
                        ax2[1].bar(classes, prob[j], color=[COLORS[k] for k in classes]); ax2[1].set_ylim(0, 1)
                        st.pyplot(fig2)
                    st.markdown('<div class="note">Dotted line = detected R peak. Use "Jump to flagged beat" '
                                'above to see it in context.</div>', unsafe_allow_html=True)

with tab_all:
    with st.container(key="panel_all"):
        h1, h2 = st.columns([3, 1], vertical_alignment="center")
        h1.markdown(f'<div class="section-title">Every beat <span style="color:{MUTED};font-weight:400">'
                    f'· {len(res)}</span></div>', unsafe_allow_html=True)
        h2.download_button("Download CSV", res.to_csv(index=False), "ecg_beat_predictions.csv",
                           mime="text/csv", type="primary", width="stretch")
        st.dataframe(res, hide_index=True, height=420, width="stretch",
                     column_config={"P_abnormal": st.column_config.ProgressColumn(
                         "P_abnormal", min_value=0.0, max_value=1.0, format="%.2f")})
    if ref is not None:
        st.write("")
        with st.container(key="panel_ref"):
            st.markdown('<div class="section-title">How the model did on this record</div>'
                        '<div class="note">Compared with the cardiologists\' MIT-BIH labels. '
                        'Rows = reference, columns = app.</div>', unsafe_allow_html=True)
            rs = ref["sample"].to_numpy()
            pos = np.clip(np.searchsorted(rs, rpk), 1, len(rs) - 1)
            near = np.where(np.abs(rs[pos - 1] - rpk) <= np.abs(rs[pos] - rpk), pos - 1, pos)
            ok = np.abs(rs[near] - rpk) <= int(0.15 * FS)
            refl = ref["aami"].to_numpy()[near][ok]
            ct = pd.crosstab(pd.Series(refl, name="Reference"), pd.Series(label[ok], name="App"))
            ct = ct.reindex(index=[c for c in classes + ["Q"] if c in ct.index], columns=classes, fill_value=0)
            st.dataframe(ct, width="content")
            st.markdown(f'<div class="note">{ok.sum()} of {len(rpk)} detected beats matched a reference beat '
                        f'within 150 ms.</div>', unsafe_allow_html=True)

with tab_about:
    r = load_results()
    with st.container(key="panel_about"):
        st.markdown("""
<div class="section-title">What it does</div>
<p style="color:#374151;font-size:.9rem;margin-top:6px">The ECG is filtered (0.5 to 40 Hz), every heartbeat is
detected, and each beat is classified by a 1-D residual neural network that reads the beat's shape plus its
timing (gaps to the previous and next beats). Beats are grouped into the four AAMI classes.</p>
""", unsafe_allow_html=True)
        if r:
            tp = r["test_per_class"]
            perf = pd.DataFrame({
                "Class": [f"{c} · {FULL[c]}" for c in classes],
                "Found (sensitivity)": [tp["Se"][c] for c in classes],
                "Correct when flagged (PPV)": [tp["PPV"][c] for c in classes],
                "Test beats": [int(tp["support"][c]) for c in classes]})
            st.markdown('<div class="section-title" style="margin-top:8px">Performance on 22 unseen patients</div>'
                        '<div class="note">MIT-BIH test set (DS2), inter-patient split.</div>', unsafe_allow_html=True)
            st.dataframe(perf, hide_index=True, width="content", column_config={
                "Found (sensitivity)": st.column_config.ProgressColumn(min_value=0.0, max_value=1.0, format="percent"),
                "Correct when flagged (PPV)": st.column_config.ProgressColumn(min_value=0.0, max_value=1.0,
                                                                              format="percent")})
        st.markdown("""
<div class="section-title" style="margin-top:12px">Known weak spots</div>
<ul class="reasons" style="margin-top:6px">
<li><b>Supraventricular (S) beats are almost always missed</b> (about 3% found). Do not rely on this tool for
atrial ectopics, SVT or atrial fibrillation.</li>
<li><b>Fusion (F) beats are not detected at all.</b></li>
<li><b>Ventricular (V) beats are found most of the time</b> (about 85%), with some false alarms.</li>
<li>Trained on 1970s Holter data from 47 patients, lead MLII. Other leads, devices, paced rhythms or noisy
recordings may give unreliable results.</li>
<li>Heart rate comes from the automatic beat count and can be off when the signal is noisy.</li>
</ul>
<div class="note">Student research prototype for decision support. Not a medical device.</div>
""", unsafe_allow_html=True)
