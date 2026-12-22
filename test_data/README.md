# Data uji / Test data

[Bahasa Indonesia](#bahasa-indonesia) · [English](#english) · [Sitasi / Citation](#sitasi--citation)

## Bahasa Indonesia

Folder ini berisi 22 rekaman EKG asli yang siap diunggah ke aplikasi: semua record data uji (DS2), satu CSV per
record. Semuanya potongan 3 menit pertama dari MIT-BIH Arrhythmia Database (PhysioNet): sadapan MLII, satuan mV,
**360 Hz**, satu kolom bernama `ecg` (64.800 baris). Rekaman ini **tidak dipakai untuk melatih model**.

### Pilih cepat

| Mau contoh apa? | Record |
|---|---|
| Normal, hasil hijau | `103`, `121`, `234` |
| Abnormal, hasil merah | `200`, `233`, `221` |
| Alarm palsu (sebenarnya normal, tetapi ditandai) | `123`, `117`, `111` |
| Terlewat (ada detak abnormal, tetapi hasil hijau) | `105` |

### Isi file

N, S, V, F adalah jumlah detak menurut anotasi dokter di database: N = normal / bundle branch,
S = supraventrikular, V = ventrikular, F = fusi. "Hasil" dan "Ditandai" berasal dari aplikasi pada Alert level
**Balanced**. "Alarm palsu" adalah detak yang ditandai aplikasi padahal labelnya N. Hijau = tidak ada detak
ditandai, kuning = ada detak yang perlu dilihat atau rata-rata detak jantung di luar 50-100 bpm, merah = 10% detak atau lebih ditandai, atau ada 3 detak V
berturut-turut. Tabel yang sama ada di [`INDEX.csv`](INDEX.csv).

| Record (klik untuk membuka) | Detak | N | S | V | F | Hasil | Ditandai | Alarm palsu | Catatan |
|---|---|---|---|---|---|---|---|---|---|
| [`100`](rec100_360Hz_ecg.csv) | 223 | 222 | 1 | 0 | 0 | 🟢 Hijau | 0 | 0 | Hampir semua normal, 1 detak S **terlewat** |
| [`103`](rec103_360Hz_ecg.csv) | 212 | 212 | 0 | 0 | 0 | 🟢 Hijau | 0 | 0 | Normal, cocok untuk percobaan pertama |
| [`105`](rec105_360Hz_ecg.csv) | 250 | 242 | 0 | 8 | 0 | 🟢 Hijau | 0 | 0 | **Terlewat**: hijau, padahal ada 8 detak V |
| [`111`](rec111_360Hz_ecg.csv) | 207 | 207 | 0 | 0 | 0 | 🟡 Kuning | 2 (2 V) | 2 | **Alarm palsu** (left bundle branch block) |
| [`113`](rec113_360Hz_ecg.csv) | 174 | 173 | 1 | 0 | 0 | 🟢 Hijau | 0 | 0 | Hampir semua normal, 1 detak S **terlewat** |
| [`117`](rec117_360Hz_ecg.csv) | 150 | 150 | 0 | 0 | 0 | 🟡 Kuning | 4 (4 V) | 4 | **Alarm palsu**: semua detak sebenarnya N |
| [`121`](rec121_360Hz_ecg.csv) | 182 | 182 | 0 | 0 | 0 | 🟢 Hijau | 0 | 0 | Normal |
| [`123`](rec123_360Hz_ecg.csv) | 149 | 149 | 0 | 0 | 0 | 🔴 Merah | 34 (34 S) | 34 | **Alarm palsu** paling jelas: semua detak sebenarnya N |
| [`200`](rec200_360Hz_ecg.csv) | 253 | 175 | 0 | 78 | 0 | 🔴 Merah | 76 (76 V) | 0 | Banyak detak ventrikular, terdeteksi dengan baik |
| [`202`](rec202_360Hz_ecg.csv) | 159 | 158 | 0 | 1 | 0 | 🟡 Kuning | 1 (1 V) | 0 | 1 detak V, terdeteksi. Pasien sama dengan record validasi 201 |
| [`210`](rec210_360Hz_ecg.csv) | 268 | 247 | 0 | 20 | 1 | 🟡 Kuning | 14 (14 V) | 0 | Fibrilasi atrium dengan detak V, sebagian **terlewat** |
| [`212`](rec212_360Hz_ecg.csv) | 277 | 277 | 0 | 0 | 0 | 🟡 Kuning | 2 (2 V) | 2 | **Alarm palsu** (right bundle branch block) |
| [`213`](rec213_360Hz_ecg.csv) | 331 | 281 | 1 | 9 | 40 | 🟡 Kuning | 7 (7 V) | 0 | Banyak detak fusi (F), hampir semua **terlewat** |
| [`214`](rec214_360Hz_ecg.csv) | 230 | 207 | 0 | 23 | 0 | 🔴 Merah | 41 (39 V, 2 F) | 20 | Ada detak V, dan sebagian tanda adalah alarm palsu |
| [`219`](rec219_360Hz_ecg.csv) | 228 | 217 | 0 | 10 | 1 | 🟡 Kuning | 8 (8 V) | 0 | Fibrilasi atrium dengan beberapa detak V |
| [`221`](rec221_360Hz_ecg.csv) | 241 | 197 | 0 | 44 | 0 | 🔴 Merah | 48 (40 V, 6 S, 2 F) | 8 | Fibrilasi atrium dengan detak V |
| [`222`](rec222_360Hz_ecg.csv) | 221 | 221 | 0 | 0 | 0 | 🟢 Hijau | 0 | 0 | Normal pada 3 menit pertama |
| [`228`](rec228_360Hz_ecg.csv) | 210 | 166 | 0 | 44 | 0 | 🔴 Merah | 36 (35 V, 1 F) | 6 | Sebagian detak V **terlewat** |
| [`231`](rec231_360Hz_ecg.csv) | 167 | 164 | 1 | 2 | 0 | 🟡 Kuning | 1 (1 V) | 0 | Blok AV derajat 2, sebagian detak abnormal **terlewat** |
| [`232`](rec232_360Hz_ecg.csv) | 175 | 49 | 126 | 0 | 0 | 🔴 Merah | 59 (59 V) | 8 | Banyak detak S, tetapi aplikasi menyebutnya V |
| [`233`](rec233_360Hz_ecg.csv) | 313 | 219 | 3 | 90 | 1 | 🔴 Merah | 84 (84 V) | 0 | Banyak detak ventrikular, terdeteksi dengan baik |
| [`234`](rec234_360Hz_ecg.csv) | 278 | 278 | 0 | 0 | 0 | 🟢 Hijau | 0 | 0 | Normal |

Aplikasi ini alat bantu, bukan diagnosis.

### Cara mencoba di aplikasi

1. Unduh salah satu CSV di atas: klik nomor recordnya di tabel, lalu klik tombol **Download raw file**.
2. Buka aplikasi. Pada **Source**, pilih **Upload CSV**.
3. Unggah file CSV tadi.
4. Biarkan **Sampling rate (Hz)** di **360** dan kosongkan **Column**.
5. Hasilnya muncul otomatis.

### Membuat CSV sendiri dari PhysioNet

Langkah ini hanya perlu kalau mau potongan yang lebih panjang dari 3 menit.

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

This folder holds 22 real ECG recordings, ready to upload to the app: every record of the test split (DS2), one CSV
each. Each is the first 3 minutes of a record in the MIT-BIH Arrhythmia Database (PhysioNet): lead MLII, in mV,
**360 Hz**, one column named `ecg` (64,800 rows). The model was **not trained on them**.

### Quick picks

| Example of | Record |
|---|---|
| Normal, green verdict | `103`, `121`, `234` |
| Abnormal, red verdict | `200`, `233`, `221` |
| False alarm (really normal, but flagged) | `123`, `117`, `111` |
| Missed (has abnormal beats, but green verdict) | `105` |

### Files

N, S, V and F are beat counts from the database's own annotations: N = normal / bundle branch,
S = supraventricular, V = ventricular, F = fusion. "Verdict" and "Flagged" come from the app at the **Balanced**
alert level. "False alarms" are flagged beats whose label is N. Green = nothing flagged, amber = some beats to
review or mean heart rate outside 50-100 bpm, red = 10% of beats or more flagged, or 3 V beats in a row. The same table is in [`INDEX.csv`](INDEX.csv)
(notes in Indonesian).

| Record (click to open) | Beats | N | S | V | F | Verdict | Flagged | False alarms | Note |
|---|---|---|---|---|---|---|---|---|---|
| [`100`](rec100_360Hz_ecg.csv) | 223 | 222 | 1 | 0 | 0 | 🟢 Green | 0 | 0 | Almost all normal, 1 S beat **missed** |
| [`103`](rec103_360Hz_ecg.csv) | 212 | 212 | 0 | 0 | 0 | 🟢 Green | 0 | 0 | Normal, a good first try |
| [`105`](rec105_360Hz_ecg.csv) | 250 | 242 | 0 | 8 | 0 | 🟢 Green | 0 | 0 | **Missed**: green although it has 8 V beats |
| [`111`](rec111_360Hz_ecg.csv) | 207 | 207 | 0 | 0 | 0 | 🟡 Amber | 2 (2 V) | 2 | **False alarms** (left bundle branch block) |
| [`113`](rec113_360Hz_ecg.csv) | 174 | 173 | 1 | 0 | 0 | 🟢 Green | 0 | 0 | Almost all normal, 1 S beat **missed** |
| [`117`](rec117_360Hz_ecg.csv) | 150 | 150 | 0 | 0 | 0 | 🟡 Amber | 4 (4 V) | 4 | **False alarms**: every beat is really N |
| [`121`](rec121_360Hz_ecg.csv) | 182 | 182 | 0 | 0 | 0 | 🟢 Green | 0 | 0 | Normal |
| [`123`](rec123_360Hz_ecg.csv) | 149 | 149 | 0 | 0 | 0 | 🔴 Red | 34 (34 S) | 34 | Clearest **false alarms**: every beat is really N |
| [`200`](rec200_360Hz_ecg.csv) | 253 | 175 | 0 | 78 | 0 | 🔴 Red | 76 (76 V) | 0 | Many ventricular beats, detected well |
| [`202`](rec202_360Hz_ecg.csv) | 159 | 158 | 0 | 1 | 0 | 🟡 Amber | 1 (1 V) | 0 | 1 V beat, detected. Same patient as validation record 201 |
| [`210`](rec210_360Hz_ecg.csv) | 268 | 247 | 0 | 20 | 1 | 🟡 Amber | 14 (14 V) | 0 | Atrial fibrillation with V beats, some **missed** |
| [`212`](rec212_360Hz_ecg.csv) | 277 | 277 | 0 | 0 | 0 | 🟡 Amber | 2 (2 V) | 2 | **False alarms** (right bundle branch block) |
| [`213`](rec213_360Hz_ecg.csv) | 331 | 281 | 1 | 9 | 40 | 🟡 Amber | 7 (7 V) | 0 | Many fusion (F) beats, almost all **missed** |
| [`214`](rec214_360Hz_ecg.csv) | 230 | 207 | 0 | 23 | 0 | 🔴 Red | 41 (39 V, 2 F) | 20 | Has V beats, and some flags are false alarms |
| [`219`](rec219_360Hz_ecg.csv) | 228 | 217 | 0 | 10 | 1 | 🟡 Amber | 8 (8 V) | 0 | Atrial fibrillation with some V beats |
| [`221`](rec221_360Hz_ecg.csv) | 241 | 197 | 0 | 44 | 0 | 🔴 Red | 48 (40 V, 6 S, 2 F) | 8 | Atrial fibrillation with V beats |
| [`222`](rec222_360Hz_ecg.csv) | 221 | 221 | 0 | 0 | 0 | 🟢 Green | 0 | 0 | Normal in the first 3 minutes |
| [`228`](rec228_360Hz_ecg.csv) | 210 | 166 | 0 | 44 | 0 | 🔴 Red | 36 (35 V, 1 F) | 6 | Some V beats are **missed** |
| [`231`](rec231_360Hz_ecg.csv) | 167 | 164 | 1 | 2 | 0 | 🟡 Amber | 1 (1 V) | 0 | Second-degree AV block, some abnormal beats **missed** |
| [`232`](rec232_360Hz_ecg.csv) | 175 | 49 | 126 | 0 | 0 | 🔴 Red | 59 (59 V) | 8 | Many S beats, but the app calls them V |
| [`233`](rec233_360Hz_ecg.csv) | 313 | 219 | 3 | 90 | 1 | 🔴 Red | 84 (84 V) | 0 | Many ventricular beats, detected well |
| [`234`](rec234_360Hz_ecg.csv) | 278 | 278 | 0 | 0 | 0 | 🟢 Green | 0 | 0 | Normal |

The app is decision support, not a diagnosis.

### Try them in the app

1. Download a CSV: click its record number in the table, then **Download raw file**.
2. Open the app and set **Source** to **Upload CSV**.
3. Upload the file. Keep **Sampling rate (Hz)** at **360** and leave **Column** empty.

### Make your own CSV

Only needed for an excerpt longer than 3 minutes.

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
