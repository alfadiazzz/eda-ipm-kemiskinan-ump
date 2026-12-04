"""Dashboard: IPM, kemiskinan, dan UMP 34 provinsi. Jalankan: streamlit run app.py"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analisis import muat_geojson

ROOT = Path(__file__).resolve().parent
LABEL = {
    "ipm": "IPM",
    "miskin_pct": "Penduduk miskin (%)",
    "ump": "UMP nominal (Rp)",
    "ump_riil": "UMP riil (Rp 2024)",
    "ump_rasio_gk": "UMP ÷ garis kemiskinan",
}


@st.cache_data
def muat():
    return pd.read_csv(ROOT / "data/processed/panel.csv"), muat_geojson(ROOT / "data/raw/provinsi.geojson")


st.set_page_config(page_title="IPM, Kemiskinan & UMP per Provinsi", layout="wide")
panel, geo = muat()
st.title("IPM, Kemiskinan, dan Upah Minimum: 34 Provinsi Indonesia")
st.caption("Sumber: BPS. UMP ÷ garis kemiskinan = upah minimum relatif terhadap biaya hidup dasar setempat. "
           "Analisis lengkap ada di notebooks/analisis.ipynb.")

kiri, kanan = st.columns(2)
tahun_list = sorted(panel.tahun.unique().tolist(), reverse=True)
tahun = kiri.selectbox("Tahun", tahun_list, key="tahun")
var = kanan.selectbox("Variabel peta & peringkat", list(LABEL), index=4, format_func=LABEL.get, key="variabel")

t = panel[panel.tahun == tahun]
if t[var].isna().all():
    st.warning(f"Data {LABEL[var]} untuk {tahun} tidak tersedia di BPS.")

c1, c2 = st.columns([3, 2])
peta = px.choropleth(t, geojson=geo, locations="provinsi", featureidkey="properties.provinsi", color=var,
                     color_continuous_scale="Blues", hover_data=list(LABEL), labels=LABEL)
peta.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
peta.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=420, paper_bgcolor="rgba(0,0,0,0)",
                   coloraxis_colorbar=dict(title=None, thickness=12))
c1.plotly_chart(peta, width="stretch")

peringkat = t[["provinsi", var]].dropna().sort_values(var, ascending=False).reset_index(drop=True)
peringkat.index += 1
c2.dataframe(peringkat.rename(columns={"provinsi": "Provinsi", **LABEL}), height=420,
             column_config={LABEL[var]: st.column_config.NumberColumn(format="%.2f" if var not in ("ump", "ump_riil") else "%,.0f")})

st.subheader("Hubungan dua variabel")
s1, s2 = st.columns(2)
x = s1.selectbox("Sumbu X", list(LABEL), index=0, format_func=LABEL.get, key="x")
y = s2.selectbox("Sumbu Y", list(LABEL), index=1, format_func=LABEL.get, key="y")
d = t.dropna(subset=[x, y])
if len(d) > 2:
    sebar = px.scatter(d, x=x, y=y, color="wilayah", hover_name="provinsi", labels=LABEL)
    st.plotly_chart(sebar, width="stretch")
    st.caption(f"Korelasi {LABEL[x]} vs {LABEL[y]}, {tahun}: r = {d[x].corr(d[y]):.2f} (n = {len(d)})")
else:
    st.info("Data tidak cukup untuk tahun dan variabel ini.")

st.subheader("Tren per provinsi")
prov = st.selectbox("Provinsi", sorted(panel.provinsi.unique()), key="provinsi")
tren = panel[panel.provinsi == prov].melt(id_vars="tahun", value_vars=["ipm", "miskin_pct", "ump_rasio_gk"])
tren["variable"] = tren.variable.map(LABEL)
fig = px.line(tren, x="tahun", y="value", facet_col="variable", markers=True,
              labels={"value": "", "tahun": "Tahun"})
fig.update_yaxes(matches=None, showticklabels=True)
fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
st.plotly_chart(fig, width="stretch")
