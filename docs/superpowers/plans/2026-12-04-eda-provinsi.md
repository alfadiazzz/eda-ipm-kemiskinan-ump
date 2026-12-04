# EDA Antar Provinsi Indonesia — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Repo portofolio yang menjawab "apakah provinsi ber-IPM tinggi juga berkemiskinan rendah dan ber-UMP (riil) tinggi, dan siapa yang menyimpang", lewat notebook + dashboard Streamlit.

**Architecture:** File BPS mentah di `data/raw/` → `src/clean.py` membangun satu panel bersih `data/processed/panel.csv` (provinsi × tahun) → notebook dan `app.py` sama-sama hanya membaca panel itu. Logika yang bisa salah (parsing angka, nama provinsi, Papua, rasio, outlier) ada di `src/` dan dites dengan pytest.

**Tech Stack:** Python 3.11+, pandas, plotly (+ kaleido untuk PNG), streamlit, jupyter/nbconvert, pytest.

**Spec:** `docs/superpowers/specs/2026-12-04-eda-provinsi-design.md`

## Global Constraints

- Tanpa API key. Repo bisa dijalankan ulang setelah clone: `pip install -r requirements.txt` → `python -m src.clean` → notebook / `streamlit run app.py`.
- `data/raw/` tidak pernah diubah oleh kode; `data/processed/` di-commit.
- 34 provinsi (struktur sebelum 2022). Papua Selatan/Tengah/Pegunungan → Papua; Papua Barat Daya → Papua Barat.
- Kemiskinan & garis kemiskinan: angka **Maret**.
- UMP dilabel tahun berlakunya.
- Kolom panel: `provinsi, wilayah, tahun, ipm, miskin_pct, ump, garis_kemiskinan, ump_riil, ump_rasio_gk`.
- `ump_rasio_gk = ump / garis_kemiskinan`; `ump_riil = ump * ihk[tahun_terakhir] / ihk[tahun]` (IHK nasional).
- Rentang: 10 tahun terakhir yang lengkap untuk kelima tabel.
- Konten Bahasa Indonesia; nama kolom snake_case Indonesia.

## Review Focus

1. Variasi nama provinsi di file BPS ("DKI JAKARTA", "Kep. Bangka Belitung", "DI Yogyakarta", "Prov. …") → semua terpetakan ke 34 nama kanonik; nama tak dikenal → `ValueError`, bukan baris hilang diam-diam. (Task 2)
2. Sel BPS berisi "-", "…", "", atau angka berformat "1.234,56" → `NaN` / float yang benar, tidak pernah 0. (Task 2)
3. Baris total "INDONESIA" di tabel BPS tidak masuk panel provinsi. (Task 2)
4. Tahun sebelum 2022 untuk Papua/Papua Barat tidak diubah oleh penggabungan Papua. (Task 2)
5. Provinsi dengan nilai kosong di satu tahun tetap ada di panel (nilai `NaN`, rasio `NaN`); notebook melaporkan jumlahnya, bukan membuang diam-diam. (Task 2, Task 3)

---

### Task 1: Scaffold repo + data mentah

**Files:**
- Create: `requirements.txt`, `.gitignore`, `data/raw/SUMBER.md`, `data/raw/*` (5 tabel BPS + GeoJSON), `src/__init__.py`

**Interfaces:**
- Produces: file mentah di `data/raw/`; `SUMBER.md` berisi, per file: judul tabel BPS, URL, tanggal unduh, catatan format.

- [ ] **Step 1:** `git init`; buat `requirements.txt` (pandas, plotly, kaleido, streamlit, jupyter, nbconvert, pytest) dan `.gitignore` (venv, `__pycache__`, `.ipynb_checkpoints`).
- [ ] **Step 2:** Coba unduh otomatis 5 tabel dari bps.go.id (IPM per provinsi, % penduduk miskin per provinsi, UMP per provinsi, garis kemiskinan per provinsi, IHK/inflasi nasional tahunan). Jika situs menolak unduhan otomatis: **berhenti dan minta user mengunduh manual**, beri daftar judul tabel + URL; jangan scraping lewat cara lain.
- [ ] **Step 3:** Jika BPS tidak menerbitkan angka IPM/kemiskinan untuk wilayah Papua/Papua Barat lama setelah 2022, tambahkan tabel **jumlah penduduk per provinsi** (dipakai untuk rata-rata tertimbang). Catat di `SUMBER.md`.
- [ ] **Step 4:** Unduh GeoJSON 34 provinsi dari sumber terbuka; catat sumber + lisensi di `SUMBER.md`. Cek: `python -c "import json;print(len(json.load(open('data/raw/provinsi.geojson'))['features']))"` → `34`.
- [ ] **Step 5:** Commit `chore: scaffold repo dan data mentah BPS`.

### Task 2: `src/clean.py` — panel bersih

**Files:**
- Create: `src/clean.py`, `tests/test_clean.py`, `data/processed/panel.csv`

**Interfaces:**
- Consumes: file di `data/raw/` (Task 1).
- Produces:
  - `baca_angka(s: pd.Series) -> pd.Series` (float, `NaN` untuk kosong/"-"/"…")
  - `normalisasi_provinsi(nama: str) -> str | None` (nama kanonik; `None` untuk "INDONESIA"; `ValueError` untuk tak dikenal)
  - `PROVINSI: dict[str, str]` — 34 nama kanonik → wilayah (`Sumatera, Jawa, Kalimantan, Sulawesi, Bali–Nusa Tenggara, Maluku–Papua`)
  - `gabung_papua(df: pd.DataFrame, kolom: str, cara: Literal["induk", "tertimbang"], penduduk: pd.DataFrame | None = None) -> pd.DataFrame`
  - `hitung_turunan(panel: pd.DataFrame, ihk: pd.Series) -> pd.DataFrame` (menambah `ump_riil`, `ump_rasio_gk`)
  - `bangun_panel(raw_dir: Path) -> pd.DataFrame` (kolom sesuai Global Constraints, 34 × n_tahun baris)
  - CLI: `python -m src.clean` menulis `data/processed/panel.csv`

- [ ] **Step 1: Tes gagal** di `tests/test_clean.py`:

```python
def test_baca_angka():
    s = pd.Series(["1.234,56", "72,5", "-", "…", "", None])
    out = baca_angka(s)
    assert out.iloc[0] == 1234.56 and out.iloc[1] == 72.5
    assert out.iloc[2:].isna().all()

@pytest.mark.parametrize("raw,exp", [
    ("DKI JAKARTA", "DKI Jakarta"), ("Kep. Bangka Belitung", "Kepulauan Bangka Belitung"),
    ("DI Yogyakarta", "DI Yogyakarta"), ("Prov. Jawa Barat", "Jawa Barat"),
    ("Papua Selatan", "Papua"), ("Papua Barat Daya", "Papua Barat")])
def test_normalisasi_provinsi(raw, exp):
    assert normalisasi_provinsi(raw) == exp

def test_indonesia_dibuang():
    assert normalisasi_provinsi("INDONESIA") is None

def test_provinsi_tak_dikenal():
    with pytest.raises(ValueError):
        normalisasi_provinsi("Atlantis")

def test_provinsi_ada_34():
    assert len(PROVINSI) == 34

def test_gabung_papua_tidak_ubah_sebelum_2022():
    df = pd.DataFrame({"provinsi": ["Papua"], "tahun": [2020], "ump": [3.5e6]})
    assert gabung_papua(df, "ump", "induk").equals(df)

def test_gabung_papua_tertimbang():
    df = pd.DataFrame({"provinsi": ["Papua", "Papua Selatan"], "tahun": [2023]*2, "miskin_pct": [30.0, 10.0]})
    pend = pd.DataFrame({"provinsi": ["Papua", "Papua Selatan"], "tahun": [2023]*2, "penduduk": [3, 1]})
    out = gabung_papua(df, "miskin_pct", "tertimbang", pend)
    assert out.loc[out.provinsi == "Papua", "miskin_pct"].item() == 25.0

def test_hitung_turunan():
    panel = pd.DataFrame({"tahun": [2015, 2024], "ump": [2e6, 3e6], "garis_kemiskinan": [5e5, 6e5]})
    ihk = pd.Series({2015: 100.0, 2024: 125.0})
    out = hitung_turunan(panel, ihk)
    assert out.ump_rasio_gk.tolist() == [4.0, 5.0]
    assert out.ump_riil.tolist() == [2.5e6, 3e6]

def test_rasio_nan_jika_kosong():
    panel = pd.DataFrame({"tahun": [2024], "ump": [3e6], "garis_kemiskinan": [float("nan")]})
    assert hitung_turunan(panel, pd.Series({2024: 100.0})).ump_rasio_gk.isna().all()
```

- [ ] **Step 2:** `pytest tests/test_clean.py -v` → FAIL (import error).
- [ ] **Step 3:** Implementasi fungsi-fungsi di atas. Pembaca per tabel (`_baca_ipm`, dst., privat) ditulis setelah melihat format file asli; masing-masing mengembalikan long format `provinsi, tahun, <kolom>`. `bangun_panel` menggabung kelimanya dengan outer join pada `provinsi, tahun`, lalu memotong ke 10 tahun terakhir yang lengkap.
- [ ] **Step 4:** `pytest -v` → PASS.
- [ ] **Step 5:** Tambah `test_bangun_panel_data_asli`: `panel = bangun_panel(Path("data/raw"))` → `panel.provinsi.nunique() == 34`, `panel.tahun.nunique() == 10`, tidak ada duplikat `(provinsi, tahun)`, `panel.ipm.between(40, 90).all()` untuk nilai non-NaN. Jalankan → PASS.
- [ ] **Step 6:** `python -m src.clean` → `data/processed/panel.csv` terbentuk. Commit `feat: bangun panel bersih provinsi × tahun`.

### Task 3: Notebook analisis + gambar README

**Files:**
- Create: `src/analisis.py`, `tests/test_analisis.py`, `notebooks/analisis.ipynb`, `images/*.png`

**Interfaces:**
- Consumes: `data/processed/panel.csv`, `PROVINSI` (Task 2).
- Produces: `outlier(panel: pd.DataFrame, x: str, y: str, tahun: int, n: int = 5) -> pd.DataFrame` — kolom `provinsi, x, y, prediksi, residual`, diurutkan `|residual|` menurun, dari regresi linear OLS `y ~ x` pada tahun itu (NaN dibuang).

- [ ] **Step 1: Tes gagal**: data sintetis 6 provinsi dengan `y = 2x` kecuali satu provinsi `y = 2x + 10` → `outlier(..., n=1).provinsi.item()` adalah provinsi itu dan `residual > 0`.
- [ ] **Step 2:** `pytest tests/test_analisis.py -v` → FAIL; implementasi (`numpy.polyfit` derajat 1); → PASS.
- [ ] **Step 3:** Tulis notebook dengan bagian sesuai spec §"Isi analisis" 1–7. Bagian 1 mencetak jumlah sel `NaN` per kolom/tahun. Bagian 4 memakai `outlier` untuk `ipm` vs `miskin_pct` dan `ipm` vs `ump_rasio_gk`, dan membahas tiap provinsi teratas dalam markdown. Bagian 6: peta choropleth plotly dengan GeoJSON dari Task 1. Grafik utama disimpan ke `images/` lewat `fig.write_image`.
- [ ] **Step 4:** `jupyter nbconvert --to notebook --execute --inplace notebooks/analisis.ipynb` → selesai tanpa error; `images/` berisi ≥ 4 PNG.
- [ ] **Step 5:** Commit `feat: notebook analisis dan grafik`.

### Task 4: Dashboard Streamlit

**Files:**
- Create: `app.py`, `tests/test_app.py`

**Interfaces:**
- Consumes: `data/processed/panel.csv`, `data/raw/provinsi.geojson`.

- [ ] **Step 1: Tes gagal** (`streamlit.testing.v1.AppTest`): `at = AppTest.from_file("app.py").run()` → `not at.exception`; ada selectbox tahun dan selectbox variabel (pilihan: `ipm, miskin_pct, ump, ump_riil, ump_rasio_gk`); mengganti tahun lalu `.run()` → tetap tanpa exception.
- [ ] **Step 2:** `pytest tests/test_app.py -v` → FAIL.
- [ ] **Step 3:** Implementasi sesuai spec §"Dashboard": peta choropleth, scatter dua variabel, tabel peringkat, pilih provinsi → tren 10 tahun. Data dibaca dengan `st.cache_data`.
- [ ] **Step 4:** `pytest -v` → PASS. Jalankan `streamlit run app.py` dan cek di browser.
- [ ] **Step 5:** Commit `feat: dashboard streamlit`.

### Task 5: README

**Files:**
- Create: `README.md`

- [ ] **Step 1:** README berisi (urutan ini): pertanyaan utama → 3–5 poin temuan (dari notebook) → 3–4 gambar `images/` → metodologi singkat (sumber, 34 provinsi, Maret, rasio UMP/GK, UMP riil) → keterbatasan (dari spec) → cara menjalankan → langkah deploy Streamlit Community Cloud → sumber data & lisensi GeoJSON.
- [ ] **Step 2:** Verifikasi dari clone bersih: `git clone . /tmp/cek && cd /tmp/cek && pip install -r requirements.txt && python -m src.clean && pytest -q` → semua PASS, `panel.csv` identik (`git diff --exit-code`).
- [ ] **Step 3:** Commit `docs: README`.
