"""Bangun panel bersih provinsi × tahun dari tabel BPS mentah di data/raw.

Jalankan: python -m src.clean  → menulis data/processed/panel.csv
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# 34 provinsi (struktur sebelum pemekaran Papua 2022) → wilayah
PROVINSI: dict[str, str] = {
    "Aceh": "Sumatera", "Sumatera Utara": "Sumatera", "Sumatera Barat": "Sumatera",
    "Riau": "Sumatera", "Jambi": "Sumatera", "Sumatera Selatan": "Sumatera",
    "Bengkulu": "Sumatera", "Lampung": "Sumatera", "Kepulauan Bangka Belitung": "Sumatera",
    "Kepulauan Riau": "Sumatera",
    "DKI Jakarta": "Jawa", "Jawa Barat": "Jawa", "Jawa Tengah": "Jawa",
    "DI Yogyakarta": "Jawa", "Jawa Timur": "Jawa", "Banten": "Jawa",
    "Bali": "Bali–Nusa Tenggara", "Nusa Tenggara Barat": "Bali–Nusa Tenggara",
    "Nusa Tenggara Timur": "Bali–Nusa Tenggara",
    "Kalimantan Barat": "Kalimantan", "Kalimantan Tengah": "Kalimantan",
    "Kalimantan Selatan": "Kalimantan", "Kalimantan Timur": "Kalimantan",
    "Kalimantan Utara": "Kalimantan",
    "Sulawesi Utara": "Sulawesi", "Sulawesi Tengah": "Sulawesi", "Sulawesi Selatan": "Sulawesi",
    "Sulawesi Tenggara": "Sulawesi", "Gorontalo": "Sulawesi", "Sulawesi Barat": "Sulawesi",
    "Maluku": "Maluku–Papua", "Maluku Utara": "Maluku–Papua",
    "Papua Barat": "Maluku–Papua", "Papua": "Maluku–Papua",
}

# provinsi hasil pemekaran 2022 → provinsi induk
INDUK_PAPUA: dict[str, str] = {
    "Papua Selatan": "Papua", "Papua Tengah": "Papua", "Papua Pegunungan": "Papua",
    "Papua Barat Daya": "Papua Barat",
}

_ALIAS = {
    "DI ACEH": "ACEH", "NANGGROE ACEH DARUSSALAM": "ACEH",
    "BANGKA BELITUNG": "KEPULAUAN BANGKA BELITUNG",
    "D I YOGYAKARTA": "DI YOGYAKARTA", "DAERAH ISTIMEWA YOGYAKARTA": "DI YOGYAKARTA",
    "NUSATENGGARA BARAT": "NUSA TENGGARA BARAT",
}
_KUNCI = {k.upper(): k for k in [*PROVINSI, *INDUK_PAPUA]}


def baca_angka(s: pd.Series) -> pd.Series:
    """Angka format BPS ('1.234,56', '-', '…') → float; kosong jadi NaN, tidak pernah 0."""
    teks = s.astype("string").str.strip()
    teks = teks.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(teks, errors="coerce").astype(float)


def normalisasi_provinsi(nama: str, gabung: bool = True) -> str | None:
    """Nama provinsi BPS apa pun → nama kanonik. None untuk baris total INDONESIA.

    gabung=True memetakan provinsi pemekaran Papua ke induknya.
    """
    t = re.sub(r"^\d+\s+", "", str(nama).strip())          # kode wilayah "11 Aceh"
    t = re.sub(r"^PROV(INSI)?\.?\s+", "", t.upper())
    t = re.sub(r"^KEP\.?\s+", "KEPULAUAN ", t)
    t = re.sub(r"\s+", " ", t.replace(".", " ")).strip()
    t = _ALIAS.get(t, t)
    if t == "INDONESIA":
        return None
    if t not in _KUNCI:
        raise ValueError(f"provinsi tidak dikenal: {nama!r}")
    kanonik = _KUNCI[t]
    return INDUK_PAPUA.get(kanonik, kanonik) if gabung else kanonik


def gabung_papua(
    df: pd.DataFrame,
    kolom: str,
    cara: Literal["induk", "tertimbang"],
    penduduk: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Gabung provinsi pemekaran Papua ke induknya (34 provinsi).

    induk: pakai nilai provinsi induk. tertimbang: rata-rata induk+pemekaran,
    ditimbang `penduduk` (kolom provinsi, tahun, penduduk).
    Tahun tanpa nilai untuk provinsi pemekaran tidak diubah.
    """
    anak = df.provinsi.isin(list(INDUK_PAPUA))
    if not (anak & df[kolom].notna()).any():
        return df[~anak] if anak.any() else df
    hasil = df[~anak].copy()
    if cara == "induk":
        return hasil
    if penduduk is None:
        raise ValueError("cara='tertimbang' butuh data penduduk")
    x = df.merge(penduduk, on=["provinsi", "tahun"], how="left").dropna(subset=[kolom])
    x["induk"] = x.provinsi.map(lambda p: INDUK_PAPUA.get(p, p))
    x = x[x.induk.isin(set(INDUK_PAPUA.values()))]
    tahun_pecah = x[x.provinsi.isin(list(INDUK_PAPUA))].tahun.unique()
    x = x[x.tahun.isin(tahun_pecah)]
    if x.penduduk.isna().any():
        raise ValueError(f"penduduk kosong untuk: {x[x.penduduk.isna()][['provinsi', 'tahun']].values.tolist()}")
    rata = (x.assign(bobot=x[kolom] * x.penduduk)
             .groupby(["induk", "tahun"])[["bobot", "penduduk"]].sum())
    rata = (rata.bobot / rata.penduduk).rename(kolom).reset_index().rename(columns={"induk": "provinsi"})
    kunci = hasil.set_index(["provinsi", "tahun"]).index
    pos = kunci.get_indexer(pd.MultiIndex.from_frame(rata[["provinsi", "tahun"]]))
    hasil.iloc[pos[pos >= 0], hasil.columns.get_loc(kolom)] = rata[kolom].to_numpy()[pos >= 0]
    return hasil


def hitung_turunan(panel: pd.DataFrame, ihk: pd.Series) -> pd.DataFrame:
    """Tambah ump_riil (rupiah tahun terakhir IHK) dan ump_rasio_gk."""
    out = panel.copy()
    faktor = ihk[ihk.index.max()] / out.tahun.map(ihk)
    out["ump_riil"] = out.ump * faktor
    out["ump_rasio_gk"] = out.ump / out.garis_kemiskinan
    return out


def _baca_lebar(path: Path, kolom: str) -> pd.DataFrame:
    """Tabel lebar BPS (provinsi × tahun) → long: provinsi (kanonik/pemekaran), tahun, kolom."""
    df = pd.read_csv(path, sep=";", dtype=str)
    long = df.melt(id_vars="provinsi", var_name="tahun", value_name=kolom)
    long["tahun"] = long.tahun.astype(int)
    long[kolom] = baca_angka(long[kolom])
    long["provinsi"] = long.provinsi.map(lambda p: normalisasi_provinsi(p, gabung=False))
    return long.dropna(subset=["provinsi"])


def _ihk(path: Path) -> pd.Series:
    """Inflasi bulanan m-to-m → indeks harga akhir tahun (Des 2012 = 100)."""
    df = pd.read_csv(path, sep=";", dtype=str).set_index("bulan")
    bulanan = df.apply(baca_angka)
    if bulanan.isna().any().any():
        raise ValueError(f"inflasi bulanan kosong: {bulanan.isna().stack()[lambda s: s].index.tolist()}")
    faktor = (1 + bulanan / 100).prod()
    return (100 * faktor.cumprod()).rename(index=int)


def _penduduk_papua(path: Path, tahun: list[int]) -> pd.DataFrame:
    # shortcut: BPS hanya punya penduduk per provinsi pemekaran untuk 2025; komposisi 2025
    # dipakai sebagai bobot tetap semua tahun. Ganti dengan data per tahun kalau BPS merilisnya.
    p = _baca_lebar(path, "penduduk").drop(columns="tahun")
    return p.merge(pd.DataFrame({"tahun": tahun}), how="cross")


def bangun_panel(raw_dir: Path) -> pd.DataFrame:
    ipm = _baca_lebar(raw_dir / "ipm.csv", "ipm")
    miskin = _baca_lebar(raw_dir / "miskin_maret.csv", "miskin_pct")
    gk = _baca_lebar(raw_dir / "garis_kemiskinan.csv", "garis_kemiskinan")
    ump = pd.concat([_baca_lebar(raw_dir / "ump_2013_2020_bps.csv", "ump"),
                     _baca_lebar(raw_dir / "ump_2021_2026_bps_jateng.csv", "ump")])
    ihk = _ihk(raw_dir / "inflasi_bulanan_mtm.csv")

    tahun_semua = sorted(set(ipm.tahun) | set(miskin.tahun) | set(gk.tahun) | set(ump.tahun))
    pend = _penduduk_papua(raw_dir / "penduduk_2025_papua.csv", tahun_semua)
    ipm = gabung_papua(ipm, "ipm", "tertimbang", pend)
    miskin = gabung_papua(miskin, "miskin_pct", "tertimbang", pend)
    gk = gabung_papua(gk, "garis_kemiskinan", "tertimbang", pend)
    ump = gabung_papua(ump, "ump", "induk")

    panel = ipm
    for t in (miskin, ump, gk):
        panel = panel.merge(t, on=["provinsi", "tahun"], how="outer")

    # 10 tahun terakhir yang dicakup kelima sumber (UMP 2017 memang tidak ada di BPS → NaN)
    akhir = min(ipm.tahun.max(), miskin.tahun.max(), gk.tahun.max(), ump.tahun.max(), ihk.index.max())
    panel = panel[panel.tahun.between(akhir - 9, akhir)]
    ihk = ihk[ihk.index <= akhir]

    panel = hitung_turunan(panel, ihk)
    panel.insert(1, "wilayah", panel.provinsi.map(PROVINSI))
    kolom = ["provinsi", "wilayah", "tahun", "ipm", "miskin_pct", "ump",
             "garis_kemiskinan", "ump_riil", "ump_rasio_gk"]
    return panel[kolom].sort_values(["provinsi", "tahun"]).reset_index(drop=True)


if __name__ == "__main__":
    out = ROOT / "data" / "processed" / "panel.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    panel = bangun_panel(ROOT / "data" / "raw")
    panel.to_csv(out, index=False, float_format="%.4f")
    print(f"{out.relative_to(ROOT)}: {len(panel)} baris, tahun {panel.tahun.min()}–{panel.tahun.max()}")
    kosong = panel.drop(columns=["provinsi", "wilayah", "tahun"]).isna().sum()
    print("nilai kosong per kolom:", kosong[kosong > 0].to_dict())
