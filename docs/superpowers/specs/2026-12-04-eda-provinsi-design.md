# Desain: EDA Antar Provinsi Indonesia (IPM, Kemiskinan, UMP)

Tanggal: 2026-12-04

## Tujuan & alasan

Repo **portofolio** data analytics. Pembacanya rekruter atau hiring manager yang menilai skill analisis dan storytelling dalam beberapa menit. Repo harus:

- menjawab satu pertanyaan yang jelas,
- bisa dipahami dari README tanpa menjalankan apa pun,
- bisa dijalankan ulang oleh siapa pun setelah clone, tanpa akun atau API key.

**Pertanyaan utama:** Apakah provinsi dengan IPM tinggi juga punya kemiskinan rendah dan upah minimum tinggi, dan provinsi mana yang menyimpang dari pola itu?

## Goals

- Data BPS dari tiga tabel, per provinsi, kurang lebih 10 tahun terakhir:
  1. Indeks Pembangunan Manusia (IPM)
  2. Persentase penduduk miskin (BPS merilisnya Maret dan September; dipakai angka **Maret** supaya satu nilai per tahun)
  3. Upah Minimum Provinsi (UMP)
  4. Garis kemiskinan per provinsi (rupiah/kapita/bulan, Maret)
  5. Inflasi/IHK nasional tahunan (untuk deflasi UMP)
- Notebook analisis: bersihkan data → gabungkan → EDA → temuan.
- Dashboard Streamlit interaktif dari data yang sudah bersih.
- README berisi ringkasan temuan, 3–4 grafik utama (PNG), dan cara menjalankan.

## Penyesuaian UMP (keputusan user: disesuaikan, bukan nominal)

- **Metrik utama:** `ump_rasio_gk` = UMP ÷ garis kemiskinan provinsi pada tahun yang sama. Rasio ini bisa dibandingkan antar provinsi (biaya hidup sudah ikut tercermin) dan antar tahun (inflasi sudah ikut tercermin). Analisis korelasi dan outlier memakai metrik ini.
- **Pendukung:** `ump_riil` = UMP dideflasikan dengan IHK nasional (tahun dasar = tahun terakhir), dipakai untuk grafik tren. IHK per provinsi tidak dipakai karena BPS menerbitkannya per kota, bukan per provinsi.
- UMP nominal tetap ada di data dan dashboard sebagai konteks.
- Keterbatasan dicatat: garis kemiskinan adalah per kapita, sedangkan UMP per pekerja, jadi rasionya ukuran relatif, bukan "cukup/tidak cukup untuk satu keluarga".

## Non-goals

- Model ML atau prediksi.
- Update data otomatis atau terjadwal.
- Data level kabupaten/kota.

## Anti-goals (gagal walau "jalan")

- Kumpulan grafik tanpa jawaban atas pertanyaan utama.
- Repo yang tidak bisa dijalankan ulang (butuh key, path lokal, atau data yang tidak ada di repo).
- Dashboard yang menggantikan analisis. Dashboard hanya pelengkap notebook.

## Batasan

- Python. Tanpa API key. Data mentah disimpan di repo.
- **Provinsi:** dianalisis sebagai **34 provinsi** (struktur sebelum pemekaran Papua tahun 2022) supaya tren konsisten. Data provinsi pemekaran (Papua Selatan, Papua Tengah, Papua Pegunungan, Papua Barat Daya) digabung kembali ke provinsi induknya:
  - **UMP:** provinsi baru umumnya memakai UMP yang sama dengan induknya; dipakai nilai induk.
  - **Persentase miskin dan IPM:** tidak bisa dirata-rata begitu saja. Kalau BPS sudah menerbitkan angka untuk wilayah induk lama, angka itu yang dipakai. Kalau tidak ada, dipakai rata-rata tertimbang jumlah penduduk, dan cara ini dicatat di notebook sebagai keterbatasan.
- Data mentah tidak boleh diubah. Semua pembersihan dilakukan lewat kode.

## Pendekatan yang dipertimbangkan

| | Pendekatan | Trade-off |
|---|---|---|
| A | CSV BPS di repo + notebook | Paling sederhana dan bisa dijalankan ulang; tidak interaktif |
| B | BPS WebAPI + notebook | Menunjukkan skill pipeline; butuh API key, sehingga orang lain tidak bisa menjalankan ulang |
| **C (dipilih)** | **A + dashboard Streamlit** | Interaktif dan bisa di-deploy gratis; kira-kira 2× kerja |

**Dipilih C** oleh user. B ditolak karena butuh API key, yang bertentangan dengan syarat bisa dijalankan ulang.

## Struktur repo

```
data/raw/          # file asli dari bps.go.id, tidak diubah
data/processed/    # panel bersih: provinsi × tahun × (ipm, miskin_pct, ump, garis_kemiskinan, ump_riil, ump_rasio_gk)
notebooks/analisis.ipynb
src/clean.py       # raw → processed (dipakai notebook dan app)
app.py             # Streamlit
images/            # PNG grafik untuk README
README.md
requirements.txt
```

## Isi analisis (notebook)

1. Pembersihan: penyeragaman nama provinsi, penggabungan Papua, format angka (BPS memakai koma desimal dan simbol "-" atau "…").
2. Tren nasional dan sebaran antar provinsi per variabel.
3. Korelasi IPM vs kemiskinan dan IPM vs `ump_rasio_gk` (scatter + garis tren, tahun terakhir dan perubahannya).
4. **Outlier:** provinsi yang jauh dari garis tren (residual besar), dibahas satu per satu.
5. Perbandingan wilayah (Jawa, Sumatera, Kalimantan, Sulawesi, Bali–Nusa Tenggara, Maluku–Papua).
6. Peta choropleth per provinsi.
7. Temuan dan keterbatasan.

## Dashboard (app.py)

- Memuat `data/processed/`, bukan menghitung ulang dari data mentah.
- Pilihan tahun dan variabel → peta choropleth + scatter dua variabel + tabel peringkat.
- Klik atau pilih provinsi → tren 10 tahunnya.

## Keputusan builder (sudah diambil, bisa dikoreksi)

- Library: pandas, plotly (dipakai di notebook dan Streamlit supaya grafiknya sama), geopandas tidak dipakai. Peta memakai GeoJSON 34 provinsi dari sumber terbuka; sumber dan lisensinya dicantumkan di README.
- Rentang tahun: 10 tahun terakhir yang tersedia lengkap untuk ketiga variabel.
- UMP diberi label tahun berlakunya, bukan tahun penetapannya (UMP tahun t ditetapkan pada November t-1).
- `data/processed/` ikut di-commit, karena Streamlit Cloud membacanya langsung.
- IPM: dipakai seri BPS terbaru yang konsisten (metode baru, sudah di-backcast). Kalau ada patahan metode di dalam rentang tahun, dicatat di keterbatasan.
- Bahasa konten: Indonesia. Nama kolom di kode: snake_case Indonesia (`ipm`, `miskin_pct`, `ump`).

## Diserahkan ke builder

- Cara mendapatkan file BPS: coba unduh otomatis dari tabel bps.go.id. Kalau tidak bisa, minta user mengunduh manual dengan daftar tabel dan link yang jelas.
- Sumber GeoJSON provinsi yang lisensinya jelas.
- Detail visual grafik.
- Deploy ke Streamlit Community Cloud dilakukan oleh user sendiri (butuh akun GitHub mereka); README memberi langkah-langkahnya.
