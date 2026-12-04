# Sumber data mentah

Semua tabel BPS disalin dari tabel statistik di situs BPS pada **4–5 Desember 2026**. Situs BPS menampilkan data satu tahun per halaman, jadi tiap tahun dibaca dari halaman tabelnya lalu disimpan sebagai CSV di sini. Setelah disimpan, jumlah angka dan total semua angka di tiap file dicocokkan dengan halaman sumbernya, dan hasilnya identik.

File di folder ini **tidak diubah oleh kode**. Semua pembersihan ada di `src/clean.py`.

Format: pemisah `;`, desimal koma, ribuan titik (format asli BPS). `-` berarti data tidak tersedia.

| File | Isi | Sumber |
|---|---|---|
| `ipm.csv` | [Metode Baru] Indeks Pembangunan Manusia menurut Provinsi, 2013–2024 | [BPS](https://www.bps.go.id/id/statistics-table/2/NDk0IzI=/-metode-baru--indeks-pembangunan-manusia-menurut-provinsi.html) |
| `miskin_maret.csv` | Persentase Penduduk Miskin (P0), kolom *Jumlah, Semester 1 (Maret)*, 2013–2026 | [BPS](https://www.bps.go.id/id/statistics-table/2/MTkyIzI=/persentase-penduduk-miskin--p0--menurut-provinsi-dan-daerah--persen-.html) |
| `garis_kemiskinan.csv` | Garis Kemiskinan (Rp/kapita/bulan), baris provinsi dari tabel *menurut Kabupaten/Kota*, 2013–2026 | [BPS](https://www.bps.go.id/id/statistics-table/2/NjI0IzI=/garis-kemiskinan-menurut-kabupaten-kota--rupiah-kapita-bulan-.html) |
| `ump_2013_2020_bps.csv` | Upah Minimum Regional/Propinsi (Rp), 2013–2016 dan 2018–2020 (BPS tidak menyediakan 2017) | [BPS](https://www.bps.go.id/id/statistics-table/2/MjIwIzI=/upah-minimum-regional-propinsi.html) |
| `ump_2021_2026_bps_jateng.csv` | UMP per Bulan Menurut Provinsi di Indonesia (Rp), 2021–2026 | [BPS Provinsi Jawa Tengah](https://jateng.bps.go.id/id/statistics-table/2/MjgyNCMy/upah-minimum-provinsi--ump--per-bulan-menurut-provinsi-di-indonesia.html) |
| `inflasi_bulanan_mtm.csv` | Inflasi nasional bulanan (m-to-m, %), 2013–2025 | [BPS](https://www.bps.go.id/id/statistics-table/1/OTE1IzE=/-tingkat-inflasi-harga-konsumen-nasional-tahunan--y-on-y---sup-1--sup---2022-100-.html) |
| `penduduk_2025_papua.csv` | Jumlah penduduk 2025, enam provinsi di Pulau Papua (bobot penggabungan Papua) | [BPS](https://www.bps.go.id/id/statistics-table/2/Mjc4MSMy/jumlah-penduduk-menurut-provinsi-dan-jenis-kelamin.html) |
| `provinsi.geojson` | Batas 34 provinsi (Peta Dasar BAKOSURTANAL 1:250.000) | [ans-4175/peta-indonesia-geojson](https://github.com/ans-4175/peta-indonesia-geojson), lisensi MIT (`provinsi.geojson.LICENSE`) |

## Catatan format dan keanehan data

- **IPM:** Papua dan Papua Barat mulai tahun 2022 sudah berupa wilayah baru setelah pemekaran. Angka provinsi pemekaran tersedia terpisah.
- **Kemiskinan dan garis kemiskinan:** pemekaran Papua baru tercermin mulai tahun 2024.
- **Nama provinsi tidak seragam** antar tabel, misalnya "KEP. RIAU" / "KEPULAUAN RIAU", "DI YOGYAKARTA" / "D I YOGYAKARTA", dan "11 Aceh" (dengan kode wilayah).
- **UMP 2013–2020 (tabel BPS pusat):** tidak ada data tahun 2017. Data 2016 untuk Jawa Tengah, DI Yogyakarta, dan Jawa Timur bertanda "-". Jawa Barat 2016 tercatat 2.250.000, jauh di atas tahun sebelum dan sesudahnya. Jawa Barat 2014–2015 tercatat tepat 1.000.000.
- **UMP 2024 (BPS Jateng):** keempat provinsi baru di Papua tercatat sama dengan UMP Papua.
- **Inflasi:** halaman berjudul "Tahunan (Y-on-Y)", tapi isi tabelnya inflasi bulanan (m-to-m). Kalau dikalikan per tahun, hasilnya sama dengan inflasi tahunan resmi (misalnya 2014: 8,36%; 2024: 1,57%). Kolom 2026 tidak diambil karena belum lengkap dan nilainya tidak konsisten dengan kolom lain.
