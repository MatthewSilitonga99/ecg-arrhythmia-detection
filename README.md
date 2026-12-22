# ECG Arrhythmia Detection with a 1D ResNet and RR-Interval Features

How to run the notebook and the app.

## 1. Notebook (Colab)
1. Upload `ECG_Arrhythmia_Colab.ipynb` to Colab (File > Upload notebook).
2. Runtime > Change runtime type > T4 GPU.
3. The data must be at `/content/mitdb/mit-bih-arrhythmia-database-1.0.0` (or `/content/mitdb-1.0.0.zip`; the notebook unzips it). Note: files in /content are deleted when the Colab runtime resets, so re-upload/unzip if needed.
4. Runtime > Run all. Training: 4 runs x 3 seeds. If it is too slow, set `SEEDS = [0]` in the Configuration cell.
5. Section 13 starts the Streamlit app and prints an `https://...trycloudflare.com` link. Stop that cell when done; the last cell downloads `ecg_outputs.zip` (model, CSV results, figures, examples, app).

## 1b. Retrain and export only the final model (E2)
The final model is E2 (ResNet-1D + RR features, unweighted loss), seed 2.
1. In the Configuration cell set `RETRAIN_FINAL_ONLY = True`.
2. Runtime > Run all (about 30 min on a T4). Only E2 seed 2 is trained.
3. The last cell downloads `ecg_outputs_final.zip`: `best_model.pt` (E2), `results.json`, `errors_per_record.csv`, `robustness_noise.csv`, `figures/confusion_matrix.png`, error figures, samples and the app.
Keep the first `ecg_outputs.zip`: its CSVs hold the 3-seed comparison of all four runs.

## App online (Streamlit Community Cloud)
1. Sign in at https://share.streamlit.io with GitHub and click **Create app**, then **Yup, I have an app**.
2. Repository `MatthewSilitonga99/ecg-arrhythmia-detection`, branch `main`, main file path `app.py`.
3. In **Advanced settings** choose Python 3.12, leave Secrets empty, then **Save** and **Deploy**.

`requirements.txt` installs the CPU-only build of torch to keep the install small. The free tier puts an app
to sleep after 12 hours without visitors; anyone can wake it from the page. Uploaded CSVs are sent to
Streamlit's servers in the United States, so do not upload identifiable patient data.

## 2. App on your own computer (optional)
The app (`app.py`) runs locally in your browser. It needs `app.py`, `ecg_model.py` and the
`ecg_outputs` folder (with `best_model.pt` and `samples/`) in the same folder.
The `.streamlit/config.toml` file sets the app's colours; keep it next to `app.py`.

Windows (Command Prompt or PowerShell, Python 3.11+):

    git clone https://github.com/MatthewSilitonga99/ecg-arrhythmia-detection.git
    cd ecg-arrhythmia-detection
    py -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

On Windows you can also double-click `run_app.bat`, which does the setup and starts the app.

macOS / Linux: same, with `python3 -m venv .venv` and `source .venv/bin/activate`.
The browser opens at http://localhost:8501. Stop it with Ctrl+C in the terminal.
If PowerShell blocks `activate`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or skip the venv lines.
`plotly` is optional: without it the app falls back to static charts.

## 3. Fill the report
Every [RESULT] in the report comes from the files in ecg_outputs (named in each section).

## Data credit
The recordings in `ecg_outputs/samples/` are excerpts from the
[MIT-BIH Arrhythmia Database](https://physionet.org/content/mitdb/1.0.0/) (PhysioNet).
