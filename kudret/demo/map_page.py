"""The map page: 81 provinces coloured by their mean, and one province over the year."""

import pandas as pd
import streamlit as st

import backend
import charts

UNIT = "µg/m³"
POLLUTANTS = {"PM2.5": "pm2_5", "PM10": "pm10"}
ALPHABET = "abcçdefgğhıijklmnoöprsştuüvyz"  # Python would put Çorum after Zonguldak


@st.cache_data  # read the files once, not after every click
def load():
    return pd.DataFrame(backend.monthly_means()), backend.outlines()


means, features = load()
monthly = means[means["month"] != "year"]
months = sorted(monthly["month"].unique())

st.title("Hava haritası")
month = st.segmented_control("Dönem", ["year", *months], default="year", required=True,
                             format_func=lambda name: "Yıl" if name == "year" else charts.period(name)[:3])
pollutant = st.segmented_control("Kirletici", list(POLLUTANTS), default="PM2.5", required=True)
column = POLLUTANTS[pollutant]
period = "bir yıllık ortalama" if month == "year" else charts.long_month(month)

values = means[means["month"] == month].set_index("city")[column].sort_values(ascending=False)
with st.container(border=True, key="card-map"):
    st.subheader(f"{pollutant}, {period}")
    st.altair_chart(charts.province_map(features, values.to_dict(), UNIT, monthly[column].max()),
                    alt=f"81 ilin {pollutant} haritası")
    worst, best = st.columns(2)
    worst.metric(f"En kirli: {values.index[0]}", f"{charts.number(values.iloc[0])} {UNIT}")
    best.metric(f"En temiz: {values.index[-1]}", f"{charts.number(values.iloc[-1])} {UNIT}")
    with st.expander("81 ili tablo olarak göster"):
        st.dataframe(pd.DataFrame({"İl": values.index, UNIT: [charts.number(value) for value in values]}),
                     hide_index=True)

with st.container(border=True, key="card-province"):
    st.subheader("Bir ilin yılı")
    cities = sorted(means["city"].unique(), key=lambda name: [ALPHABET.index(letter) for letter in backend.plain(name)])
    city = st.selectbox("İl", cities, index=cities.index("Ankara"))
    rows = [{"label": row.month, "series": city, "value": getattr(row, column)}
            for row in monthly[monthly["city"] == city].itertuples()]
    st.altair_chart(charts.line_chart(rows, UNIT), alt=f"{city}, aylara göre {pollutant}")

st.caption("Model tahmini, istasyon ölçümü değil; her değer il merkezine aittir. Kaynak: [Open-Meteo, CAMS Avrupa "
           "modeli](https://open-meteo.com/en/docs/air-quality-api) (CC BY 4.0; saatlik değerlerden ortalama alındı). "
           "İl sınırları: [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/).")
