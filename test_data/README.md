# Data uji / Test data

[Bahasa Indonesia](#bahasa-indonesia) · [English](#english) · [Sitasi / Citation](#sitasi--citation)

## Bahasa Indonesia

Folder ini berisi 6 rekaman EKG asli yang siap diunggah ke aplikasi. Semuanya potongan 3 menit pertama dari
MIT-BIH Arrhythmia Database (PhysioNet): sadapan MLII, satuan mV, **360 Hz**, satu kolom bernama `ecg`
(64.800 baris). Semua record berasal dari data uji (DS2), jadi **tidak dipakai untuk melatih model**.

### Isi file

"Label dokter" adalah anotasi asli dari database. "Hasil aplikasi" adalah jumlah detak yang ditandai pada
Alert level **Balanced**. N = normal / bundle branch, S = supraventrikular, V = ventrikular, F = fusi.

| File | Record | Label dokter | Hasil aplikasi | Catatan |
|---|---|---|---|---|
| `rec103_360Hz_ecg.csv` | 103 | 212 N | 0 ditandai | Normal, cocok untuk percobaan pertama |
| `rec123_360Hz_ecg.csv` | 123 | 149 N | 34 ditandai (S) | Contoh **alarm palsu**: semua detak sebenarnya N |
| `rec200_360Hz_ecg.csv` | 200 | 175 N, 78 V | 76 ditandai (V) | Banyak detak ventrikular |
| `rec214_360Hz_ecg.csv` | 214 | 207 N, 23 V | 41 ditandai (39 V, 2 F) | Ada detak V, dan sebagian tanda adalah alarm palsu |
| `rec221_360Hz_ecg.csv` | 221 | 197 N, 44 V | 48 ditandai (40 V, 6 S, 2 F) | Fibrilasi atrium dengan detak V |
| `rec228_360Hz_ecg.csv` | 228 | 166 N, 44 V | 36 ditandai (35 V, 1 F) | Sebagian detak V **terlewat** |

Aplikasi ini alat bantu, bukan diagnosis.

### Cara mencoba di aplikasi

1. Unduh salah satu CSV di atas: klik nama filenya di GitHub, lalu klik tombol **Download raw file**.
2. Buka aplikasi. Pada **Source**, pilih **Upload CSV**.
3. Unggah file CSV tadi.
4. Biarkan **Sampling rate (Hz)** di **360** dan kosongkan **Column**.
5. Hasilnya muncul otomatis.

### Membuat CSV sendiri dari PhysioNet

**1. Pilih record.** Pakai record yang tidak dipakai untuk melatih atau memilih model:

`100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234`

Record 202 berasal dari orang yang sama dengan record validasi 201, jadi sebaiknya pilih yang lain.

**2. Unduh 3 file untuk record itu.** Buka <https://physionet.org/content/mitdb/1.0.0/>, gulir ke bagian
**Files**, lalu unduh tiga file dengan nomor yang sama. Contoh untuk record 103:

| File | Isi |
|---|---|
| [`103.dat`](https://physionet.org/files/mitdb/1.0.0/103.dat?download) | Sinyal EKG |
| [`103.hea`](https://physionet.org/files/mitdb/1.0.0/103.hea?download) | Keterangan: sampling rate, nama sadapan, satuan |
| [`103.atr`](https://physionet.org/files/mitdb/1.0.0/103.atr?download) | Label detak dari dokter |

File lain tidak perlu diunduh. Kalau mau semua record sekaligus, unduh
[ZIP lengkapnya](https://physionet.org/content/mitdb/get-zip/1.0.0/) (73,5 MB) lalu ekstrak.
Jangan ubah nama file-nya.

**3. Taruh ketiga file di folder yang sama** dengan [`make_csv.py`](make_csv.py).

**4. Pasang Python**, lalu buka terminal di folder itu dan jalankan (di Windows, pakai `py` sebagai ganti
`python`):

    python -m pip install wfdb pandas
    python make_csv.py 103

Hasilnya `rec103_360Hz_ecg.csv`, berisi 3 menit pertama. Pilihan lain:

    python make_csv.py 103 200 --dir folder/hasil/ekstrak    # beberapa record, folder lain
    python make_csv.py 103 --minutes 10                      # 10 menit pertama (0 = seluruh rekaman)

**5. Unggah CSV itu** ke aplikasi seperti langkah di atas. File `.dat`, `.hea`, dan `.atr` tidak bisa diunggah
langsung.

## English

This folder holds 6 real ECG recordings, ready to upload to the app. Each is the first 3 minutes of a record in the
MIT-BIH Arrhythmia Database (PhysioNet): lead MLII, in mV, **360 Hz**, one column named `ecg` (64,800 rows).
All records are from the test split (DS2), so the model was **not trained on them**.

### Files

"Reference" is the database's own annotation. "App result" is the number of beats flagged at the **Balanced**
alert level. N = normal / bundle branch, S = supraventricular, V = ventricular, F = fusion.

| File | Record | Reference | App result | Note |
|---|---|---|---|---|
| `rec103_360Hz_ecg.csv` | 103 | 212 N | 0 flagged | Normal, a good first try |
| `rec123_360Hz_ecg.csv` | 123 | 149 N | 34 flagged (S) | **False alarms**: every beat is really N |
| `rec200_360Hz_ecg.csv` | 200 | 175 N, 78 V | 76 flagged (V) | Many ventricular beats |
| `rec214_360Hz_ecg.csv` | 214 | 207 N, 23 V | 41 flagged (39 V, 2 F) | Has V beats, and some flags are false alarms |
| `rec221_360Hz_ecg.csv` | 221 | 197 N, 44 V | 48 flagged (40 V, 6 S, 2 F) | Atrial fibrillation with V beats |
| `rec228_360Hz_ecg.csv` | 228 | 166 N, 44 V | 36 flagged (35 V, 1 F) | Some V beats are **missed** |

The app is decision support, not a diagnosis.

### Try them in the app

1. Download a CSV: click its name on GitHub, then **Download raw file**.
2. Open the app and set **Source** to **Upload CSV**.
3. Upload the file. Keep **Sampling rate (Hz)** at **360** and leave **Column** empty.

### Make your own CSV

1. Pick a test record: `100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234`.
   Record 202 is the same person as validation record 201, so prefer another one.
2. From the **Files** section of <https://physionet.org/content/mitdb/1.0.0/>, download that record's `.dat`
   (signal), `.hea` (header) and `.atr` (beat labels), or the
   [full ZIP](https://physionet.org/content/mitdb/get-zip/1.0.0/) (73.5 MB). Keep the file names.
3. Put them next to [`make_csv.py`](make_csv.py) and run (on Windows use `py` instead of `python`):

       python -m pip install wfdb pandas
       python make_csv.py 103

4. Upload the resulting `rec103_360Hz_ecg.csv`. The app cannot read `.dat`, `.hea` or `.atr` directly.

## Sitasi / Citation

Kalau memakai data ini, cantumkan sumber berikut. / If you use this data, please cite:

- Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. *IEEE Engineering in Medicine and Biology*
  20(3):45-50 (May-June 2001). PMID: 11446209.
- MIT-BIH Arrhythmia Database, version 1.0.0. PhysioNet. <https://doi.org/10.13026/C2F305>
- Goldberger AL, Amaral LAN, Glass L, Hausdorff JM, Ivanov PCh, Mark RG, Mietus JE, Moody GB, Peng C-K,
  Stanley HE. PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex
  physiologic signals. *Circulation* 101(23):e215-e220 (2000).
- PhysioNet's page now asks for this as its standard citation: Pollard T, et al. PhysioNet as a global platform
  for biomedical research. *Nature Health* (2026). <https://doi.org/10.1038/s44360-026-00096-z>

**Lisensi / License:** data di folder ini adalah potongan dari MIT-BIH Arrhythmia Database, yang tersedia di bawah
[Open Data Commons Attribution License v1.0](https://opendatacommons.org/licenses/by/1-0/). Data boleh dipakai dan
dibagikan selama sumbernya disebutkan. / The CSVs are excerpts of the MIT-BIH Arrhythmia Database, available under
that license: you may use and share the data as long as you credit the source. Changes made here: first 3 minutes,
lead MLII only, converted to CSV.
