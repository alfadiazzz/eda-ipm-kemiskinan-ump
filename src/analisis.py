"""Fungsi analisis yang dipakai notebook dan dashboard."""
import numpy as np
import pandas as pd


def outlier(panel: pd.DataFrame, x: str, y: str, tahun: int, n: int = 5) -> pd.DataFrame:
    """Provinsi paling jauh dari garis tren OLS y ~ x pada satu tahun, urut |residual| menurun."""
    d = panel.loc[panel.tahun == tahun, ["provinsi", x, y]].dropna()
    kemiringan, potong = np.polyfit(d[x], d[y], 1)
    d = d.assign(prediksi=kemiringan * d[x] + potong)
    d["residual"] = d[y] - d.prediksi
    return d.reindex(d.residual.abs().sort_values(ascending=False).index).head(n).reset_index(drop=True)


def muat_geojson(path) -> dict:
    """GeoJSON provinsi dengan properti `provinsi` berisi nama kanonik (kunci peta choropleth)."""
    import json

    from src.clean import normalisasi_provinsi

    geo = json.loads(open(path, encoding="utf-8").read())
    for f in geo["features"]:
        f["properties"]["provinsi"] = normalisasi_provinsi(f["properties"]["Propinsi"])
        g = f["geometry"]
        for poly in [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]:
            # plotly/d3 butuh cincin luar searah jarum jam dan lubang berlawanan; file sumber campur aduk
            for i, cincin in enumerate(poly):
                if (_luas_bertanda(cincin) > 0) == (i == 0):
                    cincin.reverse()
    return geo


def _luas_bertanda(cincin) -> float:
    return sum(x1 * y2 - x2 * y1 for (x1, y1, *_), (x2, y2, *_) in zip(cincin, cincin[1:]))
