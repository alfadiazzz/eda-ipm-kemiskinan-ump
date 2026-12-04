# IPM, Kemiskinan, dan Upah Minimum: 34 Provinsi Indonesia (2015–2024)

> **Pertanyaan:** Apakah provinsi dengan IPM tinggi juga punya kemiskinan rendah dan upah minimum tinggi, dan provinsi mana yang menyimpang dari pola itu?

**▶ [Buka dashboard interaktif](https://eda-ipm-kemiskinan-ump-w2n7afd2pueuwe3ewowz7f.streamlit.app/)**

Analisis data eksploratif (EDA) dengan data BPS. Isinya: [notebook analisis](notebooks/analisis.ipynb) dan [dashboard Streamlit](app.py) interaktif.

## Temuan utama

1. **IPM tinggi sejalan dengan kemiskinan rendah** (r = −0,68, tahun 2024). Penyimpangan terbesar ada di **DI Yogyakarta**. IPM-nya tertinggi kedua di Indonesia (81,6), tapi kemiskinannya 10,8%, padahal garis tren memperkirakan sekitar 2%. **Papua** juga tetap lebih miskin daripada yang diperkirakan dari IPM-nya yang sudah rendah.
2. **IPM tidak sejalan dengan upah minimum relatif terhadap biaya hidup** (r = −0,07). Lima dari enam provinsi **Sulawesi** menetapkan UMP 6,2–7,5 kali garis kemiskinan. Angka itu melampaui DKI Jakarta (6,1×). Sebaliknya, **Jawa** punya rata-rata IPM tertinggi tetapi rasio UMP-nya terendah (4,3×).
3. **UMP riil naik sekitar 40% selama 2015–2024**, tapi relatif terhadap garis kemiskinan, UMP **mencapai puncak pada 2020** (5,2×), lalu turun ke 4,6× pada 2024, sedikit di bawah level 2015 (4,7×).

| | |
|---|---|
| ![IPM vs kemiskinan](images/ipm_vs_miskin.png) | ![IPM vs UMP](images/ipm_vs_ump.png) |
| ![Peta rasio UMP](images/peta_rasio_ump.png) | ![Tren rasio UMP](images/tren_rasio_ump.png) |

## Metodologi

- **Sumber:** tabel statistik BPS untuk IPM (metode baru), persentase penduduk miskin, garis kemiskinan, UMP, inflasi bulanan, dan jumlah penduduk. Rincian dan link tiap tabel ada di [`data/raw/SUMBER.md`](data/raw/SUMBER.md).
- **34 provinsi.** Data provinsi pemekaran Papua digabung kembali ke provinsi induknya supaya tren 10 tahun konsisten. Untuk IPM, kemiskinan, dan garis kemiskinan dipakai rata-rata tertimbang jumlah penduduk. Untuk UMP dipakai nilai provinsi induk.
- **Kemiskinan** memakai angka **Maret**, supaya ada satu nilai per tahun.
- **UMP tidak dibandingkan dalam rupiah mentah:**
  - `ump_rasio_gk` = UMP ÷ garis kemiskinan provinsi. Metrik utama ini bisa dibandingkan antar provinsi dan antar tahun.
  - `ump_riil` = UMP dalam rupiah 2024, dikoreksi dengan inflasi nasional.
- Pencarian provinsi yang menyimpang memakai residual regresi linear sederhana pada tahun 2024 ([`src/analisis.py`](src/analisis.py)).

## Keterbatasan

- Garis kemiskinan dihitung **per orang**, sedangkan UMP adalah upah **satu pekerja**. Jadi rasionya hanya untuk membandingkan provinsi satu dengan lainnya, bukan untuk menjawab apakah UMP cukup untuk menghidupi satu keluarga.
- UMP hanya berlaku untuk pekerja formal.
- Analisis ini korelasional, bukan sebab-akibat, dengan ukuran sampel kecil (n = 34).
- **BPS tidak menerbitkan UMP 2017**, dan UMP 2016 untuk Jawa Tengah, DIY, dan Jawa Timur kosong. Sel-sel ini dibiarkan NaN. Nilai UMP Jawa Barat 2014–2016 di tabel BPS juga janggal.
- Bobot penggabungan Papua memakai komposisi penduduk 2025 untuk semua tahun, karena BPS baru menerbitkan penduduk per provinsi pemekaran untuk tahun itu.
- Karena penggabungan itu, garis kemiskinan Papua **naik semu 15% pada 2024** (median provinsi lain hanya 5,7%). Jadi penurunan rasio UMP Papua pada 2024 (dari 5,6× ke 5,1×) sebagian besar adalah efek metode, bukan perubahan nyata.
- Indeks harga dihitung dari inflasi nasional bulanan, bukan IHK per provinsi.

## Cara menjalankan

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.clean          # data/raw → data/processed/panel.csv
pytest                       # 29 tes
streamlit run app.py         # dashboard di http://localhost:8501
```

Notebook dijalankan dari folder `notebooks/`. Notebook ini juga menulis ulang gambar di `images/`. Ekspor PNG butuh Google Chrome atau Chromium terpasang, karena dipakai oleh kaleido.

## Struktur

```
data/raw/         data asli BPS (tidak diubah) + SUMBER.md
data/processed/   panel.csv: provinsi × tahun
src/clean.py      pembersihan: angka BPS, nama provinsi, pemekaran Papua, UMP riil & rasio
src/analisis.py   outlier + pemuat peta
notebooks/        analisis lengkap
app.py            dashboard Streamlit
tests/            pytest
```

## Deploy dashboard (Streamlit Community Cloud, gratis)

1. Push repo ini ke GitHub (bisa publik atau privat).
2. Masuk ke [share.streamlit.io](https://share.streamlit.io) dengan akun GitHub.
3. Pilih **Create app**, lalu isi repo, branch `main`, dan file `app.py`.
4. Pilih **Deploy**. Streamlit Cloud langsung membaca `requirements.txt` dan `data/processed/panel.csv` dari repo.

## Sumber data dan lisensi

- Data statistik: [Badan Pusat Statistik](https://www.bps.go.id) dan [BPS Provinsi Jawa Tengah](https://jateng.bps.go.id) (tabel UMP 2021–2026).
- Batas provinsi: [ans-4175/peta-indonesia-geojson](https://github.com/ans-4175/peta-indonesia-geojson) (MIT), berasal dari Peta Dasar BAKOSURTANAL.
