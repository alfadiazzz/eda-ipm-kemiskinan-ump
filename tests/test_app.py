from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
# AppTest menampilkan opsi yang sudah diformat (format_func)
VARIABEL = ["IPM", "Penduduk miskin (%)", "UMP nominal (Rp)", "UMP riil (Rp 2024)", "UMP ÷ garis kemiskinan"]


def _jalan():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    return at


def test_app_jalan_dan_punya_pilihan():
    at = _jalan()
    tahun = at.selectbox(key="tahun")
    assert 2024 in tahun.options or "2024" in tahun.options
    assert at.selectbox(key="variabel").options == VARIABEL


def test_ganti_tahun_dan_provinsi_tidak_error():
    at = _jalan()
    at.selectbox(key="tahun").select_index(len(at.selectbox(key="tahun").options) - 1).run()
    assert not at.exception
    at.selectbox(key="provinsi").set_value("Papua").run()
    assert not at.exception


def test_tahun_tanpa_ump_tidak_error():
    # UMP 2017 tidak ada di BPS: peta/scatter harus tetap jalan
    at = _jalan()
    at.selectbox(key="tahun").set_value(2017).run()
    at.selectbox(key="variabel").set_value("ump_rasio_gk").run()
    assert not at.exception
