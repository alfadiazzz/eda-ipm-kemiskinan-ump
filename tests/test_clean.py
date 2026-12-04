from pathlib import Path

import pandas as pd
import pytest

from src.clean import (
    PROVINSI,
    bangun_panel,
    baca_angka,
    gabung_papua,
    hitung_turunan,
    normalisasi_provinsi,
)

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def test_baca_angka():
    s = pd.Series(["1.234,56", "72,5", "-", "…", "", None])
    out = baca_angka(s)
    assert out.iloc[0] == 1234.56 and out.iloc[1] == 72.5
    assert out.iloc[2:].isna().all()


def test_baca_angka_ribuan_tanpa_desimal():
    assert baca_angka(pd.Series(["3.165.031"])).iloc[0] == 3165031


@pytest.mark.parametrize("raw,exp", [
    ("DKI JAKARTA", "DKI Jakarta"),
    ("Kep. Bangka Belitung", "Kepulauan Bangka Belitung"),
    ("DI Yogyakarta", "DI Yogyakarta"),
    ("D I YOGYAKARTA", "DI Yogyakarta"),
    ("Prov. Jawa Barat", "Jawa Barat"),
    ("11 Aceh", "Aceh"),
    ("KEP. RIAU", "Kepulauan Riau"),
    ("Papua Selatan", "Papua"),
    ("Papua Barat Daya", "Papua Barat"),
])
def test_normalisasi_provinsi(raw, exp):
    assert normalisasi_provinsi(raw) == exp


def test_normalisasi_tanpa_gabung_menyimpan_pemekaran():
    assert normalisasi_provinsi("PAPUA SELATAN", gabung=False) == "Papua Selatan"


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


def test_gabung_papua_induk():
    df = pd.DataFrame({"provinsi": ["Papua", "Papua Selatan"], "tahun": [2024] * 2, "ump": [4e6, 4.1e6]})
    out = gabung_papua(df, "ump", "induk")
    assert out.provinsi.tolist() == ["Papua"] and out.ump.item() == 4e6


def test_gabung_papua_tertimbang():
    df = pd.DataFrame({"provinsi": ["Papua", "Papua Selatan"], "tahun": [2023] * 2, "miskin_pct": [30.0, 10.0]})
    pend = pd.DataFrame({"provinsi": ["Papua", "Papua Selatan"], "tahun": [2023] * 2, "penduduk": [3, 1]})
    out = gabung_papua(df, "miskin_pct", "tertimbang", pend)
    assert out.loc[out.provinsi == "Papua", "miskin_pct"].item() == 25.0
    assert "Papua Selatan" not in out.provinsi.tolist()


def test_hitung_turunan():
    panel = pd.DataFrame({"tahun": [2015, 2024], "ump": [2e6, 3e6], "garis_kemiskinan": [5e5, 6e5]})
    ihk = pd.Series({2015: 100.0, 2024: 125.0})
    out = hitung_turunan(panel, ihk)
    assert out.ump_rasio_gk.tolist() == [4.0, 5.0]
    assert out.ump_riil.tolist() == [2.5e6, 3e6]


def test_rasio_nan_jika_kosong():
    panel = pd.DataFrame({"tahun": [2024], "ump": [3e6], "garis_kemiskinan": [float("nan")]})
    assert hitung_turunan(panel, pd.Series({2024: 100.0})).ump_rasio_gk.isna().all()


def test_bangun_panel_data_asli():
    panel = bangun_panel(RAW)
    kolom = ["provinsi", "wilayah", "tahun", "ipm", "miskin_pct", "ump",
             "garis_kemiskinan", "ump_riil", "ump_rasio_gk"]
    assert list(panel.columns) == kolom
    assert panel.provinsi.nunique() == 34
    assert panel.tahun.nunique() == 10
    assert not panel.duplicated(["provinsi", "tahun"]).any()
    assert panel.ipm.dropna().between(40, 90).all()
    assert panel.miskin_pct.dropna().between(0, 60).all()
    # nilai kosong tetap NaN, bukan 0 dan bukan baris hilang
    assert (panel[["ipm", "miskin_pct", "ump", "garis_kemiskinan"]] != 0).all().all()


def test_ihk_bulan_kosong_tidak_dianggap_nol(tmp_path):
    from src.clean import _ihk
    f = tmp_path / "inflasi.csv"
    f.write_text("bulan;2023;2024\nJanuari;1,00;-\nFebruari;1,00;2,00\n")
    with pytest.raises(ValueError):
        _ihk(f)
