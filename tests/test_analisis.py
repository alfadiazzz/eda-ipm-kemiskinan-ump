import numpy as np
import pandas as pd

from src.analisis import outlier


def _panel():
    x = np.arange(1.0, 7.0)
    y = 2 * x
    y[3] += 10  # provinsi D menyimpang ke atas
    return pd.DataFrame({"provinsi": list("ABCDEF"), "tahun": 2024, "ipm": x, "miskin_pct": y})


def test_outlier_menemukan_penyimpang():
    out = outlier(_panel(), "ipm", "miskin_pct", 2024, n=1)
    assert out.provinsi.item() == "D"
    assert out.residual.item() > 0
    assert list(out.columns) == ["provinsi", "ipm", "miskin_pct", "prediksi", "residual"]


def test_outlier_abaikan_nan_dan_tahun_lain():
    p = _panel()
    p.loc[0, "miskin_pct"] = np.nan
    lain = p.assign(tahun=2023, miskin_pct=100.0)
    out = outlier(pd.concat([p, lain]), "ipm", "miskin_pct", 2024, n=10)
    assert len(out) == 5 and "A" not in out.provinsi.tolist()


def test_muat_geojson_34_provinsi_kanonik():
    from pathlib import Path
    from src.analisis import muat_geojson
    from src.clean import PROVINSI
    geo = muat_geojson(Path(__file__).resolve().parents[1] / "data" / "raw" / "provinsi.geojson")
    nama = [f["properties"]["provinsi"] for f in geo["features"]]
    assert sorted(nama) == sorted(PROVINSI)


def _luas_bertanda(cincin):
    return sum(x1 * y2 - x2 * y1 for (x1, y1, *_), (x2, y2, *_) in zip(cincin, cincin[1:]))


def test_muat_geojson_cincin_luar_searah_jarum_jam():
    # plotly (d3) menggambar poligon berlawanan arah jarum jam sebagai "seluruh dunia minus poligon"
    from pathlib import Path
    from src.analisis import muat_geojson
    geo = muat_geojson(Path(__file__).resolve().parents[1] / "data" / "raw" / "provinsi.geojson")
    for f in geo["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            assert _luas_bertanda(poly[0]) < 0, f["properties"]["provinsi"]
